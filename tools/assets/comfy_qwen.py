"""ComfyUI + Qwen-Image 2.1 で資材画像を生成するクライアント。"""
from __future__ import annotations

import argparse
import json
import mimetypes
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "_work"
OUT = WORK / "comfy"
LOGS = WORK / "logs"
BASE = "http://192.168.0.209:8188"
UNET = "qwen_image_2.1_int8_convrot.safetensors"
CLIP = "qwen3vl_8b_int8_convrot.safetensors"
VAE = "qwen_image_2.1_vae_bf16.safetensors"
NEGATIVE = "text, letters, words, numbers, logo, watermark, signature, frame, border, blurry, low quality, extra limbs, cropped subject, opaque background"


def request_json(url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 30) -> dict:
	req = urllib.request.Request(url, data=data, headers=headers or {})
	with urllib.request.urlopen(req, timeout=timeout) as res:
		return json.loads(res.read().decode("utf-8"))


def upload_image(base: str, path: Path) -> str:
	boundary = "----arcana" + uuid.uuid4().hex
	body = b""

	def field(name: str, value: str) -> bytes:
		return f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()

	body += field("type", "input") + field("overwrite", "true")
	mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
	body += f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{path.name}"\r\nContent-Type: {mime}\r\n\r\n'.encode()
	body += path.read_bytes() + b"\r\n" + f"--{boundary}--\r\n".encode()
	res = request_json(base + "/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"}, 60)
	return str(res["name"])


def workflow(prompt: str, negative: str, width: int, height: int, seed: int, steps: int,
             references: list[str], resolution: int, prefix: str, use_lora: bool = True,
             lora_strength: float = 0.7, cfg: float = 1.0) -> dict:
	nodes = {
		"1": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
		"2": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "qwen_image", "device": "default"}},
		"3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
		"6": {"class_type": "QwenImage21Cache", "inputs": {"model": ["10" if use_lora else "1", 0], "device": "auto", "dtype": "default"}},
		"8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
		"9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}},
	}
	if use_lora:
		nodes["10"] = {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0], "lora_name": "fusal-qwen-image-2.1-v3-exact-r80.safetensors", "strength_model": lora_strength, "strength_clip": lora_strength}}
	encode_inputs = {
		"clip": ["10" if use_lora else "2", 1 if use_lora else 0],
		"prompt": prompt,
		"negative_prompt": negative,
		"resolution": resolution,
	}
	if references:
		for i, filename in enumerate(references, 1):
			node_id = str(20 + i)
			nodes[node_id] = {"class_type": "LoadImage", "inputs": {"image": filename, "upload": "image"}}
			encode_inputs[f"images.image_{i}"] = [node_id, 0]
		encode_inputs["vae"] = ["3", 0]
	nodes["4"] = {"class_type": "TextEncodeQwenImage21", "inputs": encode_inputs}
	if references:
		latent = ["4", 2]
	else:
		nodes["5"] = {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}}
		latent = ["5", 0]
	nodes["7"] = {"class_type": "KSampler", "inputs": {
		"model": ["6", 0], "seed": seed, "steps": steps, "cfg": cfg,
		"sampler_name": "euler", "scheduler": "simple",
		"positive": ["4", 0], "negative": ["4", 1], "latent_image": latent, "denoise": 1.0,
	}}
	return nodes


def alpha_stats(path: Path) -> tuple[int, int, float]:
	with Image.open(path) as im:
		if im.mode != "RGBA":
			return 0, 0, 0.0
		a = im.getchannel("A")
		lo, hi = a.getextrema()
		transparent = sum(a.point(lambda v: 255 if v < 16 else 0).histogram()[255:])
		return lo, hi, transparent / (im.width * im.height)


def valid_result(path: Path, need_alpha: bool) -> bool:
	try:
		with Image.open(path) as im:
			if im.format != "PNG":
				return False
			im.load()
		if not need_alpha:
			return True
		lo, hi, transparent = alpha_stats(path)
		return lo == 0 and hi > 0 and 0.01 < transparent < 0.98
	except (OSError, ValueError):
		return False


def download(base: str, info: dict, dst: Path) -> None:
	query = urllib.parse.urlencode({"filename": info["filename"], "subfolder": info.get("subfolder", ""), "type": info.get("type", "output")})
	with urllib.request.urlopen(base + "/view?" + query, timeout=60) as res:
		data = res.read()
	dst.parent.mkdir(parents=True, exist_ok=True)
	tmp = dst.with_suffix(".png.tmp")
	tmp.write_bytes(data)
	tmp.replace(dst)



def force_edge_background_alpha(path: Path) -> bool:
	## まれに透明化指示を無視して不透明背景が返る。端から連結した単色背景だけを透過へ救済する。
	try:
		import cv2
		import numpy as np
		from PIL import Image
		im = Image.open(path).convert("RGBA")
		data = np.asarray(im).copy()
		rgb = data[:, :, :3].astype(np.int16)
		alpha = data[:, :, 3]
		if int(alpha.min()) < 8:
			return False
		h, w = alpha.shape
		edge = np.concatenate([rgb[0, :, :], rgb[-1, :, :], rgb[:, 0, :], rgb[:, -1, :]], axis=0)
		bg = np.median(edge, axis=0)
		dist = np.sqrt(((rgb - bg) ** 2).sum(axis=2))
		near = ((dist < 42.0) & (alpha > 180)).astype("uint8")
		count, labels = cv2.connectedComponents(near, connectivity=4)
		border_labels = set(np.unique(np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]])).tolist())
		border_labels.discard(0)
		if not border_labels:
			return False
		bg_mask = np.isin(labels, list(border_labels))
		if bg_mask.mean() < 0.03 or bg_mask.mean() > 0.96:
			return False
		data[:, :, 3] = np.where(bg_mask, 0, alpha)
		Image.fromarray(data, "RGBA").save(path)
		return True
	except Exception:
		return False

def generate(base: str, prompt: str, dst: Path, *, negative: str = NEGATIVE, width: int = 1024, height: int = 1024,
             seed: int = 0, steps: int = 25, reference_paths: list[Path] | None = None, resolution: int = 1024,
             need_alpha: bool = True, timeout: int = 1800, force: bool = False, use_lora: bool = True,
             lora_strength: float = 0.7, cfg: float = 1.0) -> bool:
	if valid_result(dst, need_alpha) and not force:
		print(f"skip {dst}")
		return True
	references = [upload_image(base, p) for p in reference_paths or []]
	prefix = "arcana/" + dst.stem + "_" + uuid.uuid4().hex[:8]
	graph = workflow(prompt, negative, width, height, seed, steps, references, resolution, prefix, use_lora, lora_strength, cfg)
	client = str(uuid.uuid4())
	payload = json.dumps({"prompt": graph, "client_id": client}).encode()
	try:
		res = request_json(base + "/prompt", payload, {"Content-Type": "application/json"}, 60)
	except urllib.error.HTTPError as e:
		raise RuntimeError(e.read().decode("utf-8", "replace")) from e
	if res.get("node_errors"):
		raise RuntimeError(json.dumps(res["node_errors"], ensure_ascii=False))
	pid = res["prompt_id"]
	LOGS.mkdir(parents=True, exist_ok=True)
	(LOGS / "comfy_last.json").write_text(json.dumps({"prompt_id": pid, "graph": graph}, ensure_ascii=False, indent=2), encoding="utf-8")
	deadline = time.time() + timeout
	print(f"queued {pid} -> {dst}", flush=True)
	while time.time() < deadline:
		history = request_json(base + "/history/" + pid, timeout=20)
		item = history.get(pid)
		if item:
			status = item.get("status", {})
			if status.get("status_str") == "error" or status.get("completed") is False and status.get("status_str") != "success":
				raise RuntimeError(json.dumps(status, ensure_ascii=False))
			images = []
			for node in item.get("outputs", {}).values():
				images.extend(node.get("images", []))
			if not images:
				raise RuntimeError("ComfyUI completed without output images")
			download(base, images[0], dst)
			if need_alpha and not valid_result(dst, True):
				if force_edge_background_alpha(dst) and valid_result(dst, True):
					print(f"ok {dst} (edge background removed)", flush=True)
					return True
				lo, hi, transparent = alpha_stats(dst)
				raise RuntimeError(f"transparent PNG validation failed: alpha={lo}..{hi}, transparent={transparent:.1%}")
			print(f"ok {dst}", flush=True)
			return True
		time.sleep(5)
	raise TimeoutError(f"ComfyUI timed out: {pid}")


def transparent_prompt(subject: str) -> str:
	return ("This is an RGBA format image with transparency. " + subject +
	        " The image has a real alpha channel and a fully transparent background. "
	        "Hand-drawn 2D game art, thick warm brown outlines, cel shading, cute readable silhouette, consistent with a fantasy mining game.")


def main() -> int:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--base", default=BASE)
	parser.add_argument("--prompt", default="")
	parser.add_argument("--out", type=Path, default=OUT / "test.png")
	parser.add_argument("--ref", type=Path, action="append", default=[])
	parser.add_argument("--seed", type=int, default=0)
	parser.add_argument("--steps", type=int, default=25)
	parser.add_argument("--width", type=int, default=1024)
	parser.add_argument("--height", type=int, default=1024)
	parser.add_argument("--resolution", type=int, default=1024)
	parser.add_argument("--negative", default=NEGATIVE)
	parser.add_argument("--opaque", action="store_true")
	parser.add_argument("--force", action="store_true")
	parser.add_argument("--no-lora", action="store_true")
	parser.add_argument("--lora-strength", type=float, default=0.7)
	parser.add_argument("--cfg", type=float, default=1.0)
	args = parser.parse_args()
	prompt = args.prompt or transparent_prompt("A small chunky gold coin game icon, centered.")
	ok = generate(args.base, prompt, args.out, negative=args.negative, width=args.width, height=args.height,
	              seed=args.seed, steps=args.steps, reference_paths=args.ref, resolution=args.resolution,
	              need_alpha=not args.opaque, force=args.force, use_lora=not args.no_lora,
	              lora_strength=args.lora_strength, cfg=args.cfg)
	return 0 if ok else 1


if __name__ == "__main__":
	raise SystemExit(main())
