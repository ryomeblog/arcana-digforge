"""DF-ART-20: G45 hurt の白抜け・反動連続性と G44 death 終端の質感を外科修復する。"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repair_surgical_common import load_strip, save_strip, shift_content

ROOT = Path(__file__).resolve().parents[2]
UNIT_ACTIONS = ROOT / "_work" / "unit_actions"


def inpaint_large_white_areas(frame: Image.Image, min_area: int = 80) -> Image.Image:
	"""翼根部・翼膜の大きな白色塊だけを周囲色へ充填する。

	小さな目・宝玉・装飾ハイライトは残し、面積の大きい未彩色穴だけを対象にする。
	"""
	data = np.asarray(frame.convert("RGBA")).copy()
	alpha = data[:, :, 3]
	rgb = data[:, :, :3].astype(float) / 255.0
	maxc = rgb.max(axis=2)
	minc = rgb.min(axis=2)
	sat = np.where(maxc > 0, (maxc - minc) / np.maximum(maxc, 1e-6), 0)
	white = (alpha > 120) & (sat < 0.34) & (maxc > 0.55)
	count, labels, stats, centroids = cv2.connectedComponentsWithStats(white.astype("uint8"), 8)
	mask = np.zeros_like(white)
	for label in range(1, count):
		x, y, w, h, area = [int(v) for v in stats[label]]
		cx, cy = centroids[label]
		# 翼根部/翼膜は上半身の右側。脚元の光や左側の白い装飾は対象外。
		if area < min_area or cx < 80 or cy > 180:
			continue
		mask[labels == label] = 1
	if not mask.any():
		return frame.copy()
	mask = cv2.dilate(mask.astype("uint8"), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
	bgr = cv2.cvtColor(data[:, :, :3], cv2.COLOR_RGB2BGR)
	inpainted = cv2.inpaint(bgr, (mask * 255).astype("uint8"), 7, cv2.INPAINT_TELEA)
	filled = cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)
	data[:, :, :3] = np.where(mask[..., None], filled, data[:, :, :3])
	return Image.fromarray(data, "RGBA")


def inpaint_wing_white_spots(frame: Image.Image) -> Image.Image:
	"""翼膜・翼根部に残る小さな未彩色白斑を周囲色へ充填する。

	顔・牙・宝玉側は避け、翼が占める右側上半身と翼根部だけを対象にする。
	大きな三日月状の穴は inpaint_large_white_areas が処理し、ここでは
	10〜40px級の小さな白色塊まで拾う。
	"""
	data = np.asarray(frame.convert("RGBA")).copy()
	alpha = data[:, :, 3]
	rgb = data[:, :, :3].astype(float) / 255.0
	maxc = rgb.max(axis=2)
	minc = rgb.min(axis=2)
	sat = np.where(maxc > 0, (maxc - minc) / np.maximum(maxc, 1e-6), 0)
	white = (alpha > 120) & (sat < 0.34) & (maxc > 0.55)
	count, labels, stats, centroids = cv2.connectedComponentsWithStats(white.astype("uint8"), 8)
	mask = np.zeros_like(white)
	for label in range(1, count):
		_x, _y, _w, _h, area = [int(v) for v in stats[label]]
		cx, cy = centroids[label]
		if area < 3 or cx < 125 or cy < 55 or cy > 185 or (cx < 140 and cy < 90):
			continue
		mask[labels == label] = 1
	if not mask.any():
		return frame.copy()
	mask = cv2.dilate(mask.astype("uint8"), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
	bgr = cv2.cvtColor(data[:, :, :3], cv2.COLOR_RGB2BGR)
	inpainted = cv2.inpaint(bgr, (mask * 255).astype("uint8"), 5, cv2.INPAINT_TELEA)
	filled = cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)
	data[:, :, :3] = np.where(mask[..., None], filled, data[:, :, :3])
	return Image.fromarray(data, "RGBA")


def shear_backward(frame: Image.Image, amount: float, baseline: float = 228.0) -> Image.Image:
	"""足元を残して上半身を右へ倒す水平せん断。左向きキャラの被弾後退に使う。"""
	if amount <= 0:
		return frame.copy()
	return frame.transform(
		frame.size,
		Image.Transform.AFFINE,
		(1, amount, -amount * baseline, 0, 1, 0),
		resample=Image.Resampling.BICUBIC,
	)


def scale_about_point(frame: Image.Image, scale: float, pivot: tuple[float, float] = (128.0, 244.0)) -> Image.Image:
	"""足元付近を固定したままセル全体を縮小し、結合時の右端余白を確保する。"""
	px, py = pivot
	return frame.transform(
		frame.size,
		Image.Transform.AFFINE,
		(1.0 / scale, 0, px - px / scale, 0, 1.0 / scale, py - py / scale),
		resample=Image.Resampling.BICUBIC,
	)


def repair_g45_hurt() -> None:
	path = UNIT_ACTIONS / "G45" / "hurt_sheet.png"
	_img, _fw, frames = load_strip(path)
	repaired: list[Image.Image] = []
	# 再生成で翼根部へ再発する白い三日月状の塊を先に充填し、
	# 全体を少し左へ寄せて右端余白を確保する。その後、frame2→3→4で
	# 後退→最大後退→復帰途中の連続した重心移動になるよう弱いせん断を掛ける。
	base_shift = -7
	shears = [0.0, 0.055, 0.115, 0.018]
	extra_shifts = [0, -7, -13, -2]
	for index, frame in enumerate(frames):
		fixed = inpaint_large_white_areas(frame)
		fixed = inpaint_wing_white_spots(fixed)
		fixed = shift_content(fixed, base_shift, 0)
		fixed = shear_backward(fixed, shears[index])
		if extra_shifts[index]:
			fixed = shift_content(fixed, extra_shifts[index], 0)
		fixed = scale_about_point(fixed, 0.95)
		repaired.append(fixed)
	save_strip(path, repaired)
	print(f"repaired {path}", flush=True)


def enhance_g44_death_terminal() -> None:
	"""G44 death はレビュー済みの段階崩壊 f1〜f3 を保ち、新しい立体感のある f4 だけを使う。

	再生成では f1〜f3 が崩壊途中として後退することがあるため、直前の結合シートに
	残っている単調減少の f1〜f3を保持する。f4 は新規生成の立体的な歯車瓦礫を使い、
	コントラストを弱めに上げるだけに留める（全面発光の halo は付けない）。
	"""
	import json

	path = UNIT_ACTIONS / "G44" / "death_sheet.png"
	_img, _fw, generated = load_strip(path)
	sheet_path = ROOT / "assets" / "images" / "golems" / "G44_sheet.png"
	meta = json.loads(sheet_path.with_suffix(".json").read_text(encoding="utf-8"))
	sheet = Image.open(sheet_path).convert("RGBA")
	cell_w = int(meta.get("cell_width", 256))
	cell_h = int(meta.get("cell_height", cell_w))
	columns = int(meta.get("columns", 4))
	start = int(meta["animations"]["death"]["start"])
	base_frames: list[Image.Image] = []
	for index in range(3):
		frame_index = start + index
		x = (frame_index % columns) * cell_w
		y = (frame_index // columns) * cell_h
		base_frames.append(sheet.crop((x, y, x + cell_w, y + cell_h)).resize((256, 256), Image.Resampling.LANCZOS))

	terminal = generated[3].convert("RGBA")
	arr = np.asarray(terminal).copy()
	alpha = arr[:, :, 3]
	visible = alpha > 25
	if not visible.any():
		return
	# 金属部のコントラストを少しだけ上げ、平たい染みではなく重なった歯車として読めるようにする。
	rgb = arr[:, :, :3].astype(np.float32)
	luma = rgb.mean(axis=2, keepdims=True)
	contrast = np.clip((rgb - luma) * 1.08 + luma * 0.985, 0, 255)
	arr[:, :, :3] = np.where(visible[..., None], contrast.astype(np.uint8), arr[:, :, :3])
	terminal = Image.fromarray(arr, "RGBA")
	save_strip(path, base_frames + [terminal])
	strip_meta_path = path.with_suffix(".json")
	strip_meta = json.loads(strip_meta_path.read_text(encoding="utf-8"))
	strip_meta["times"] = [0, 13, 24, 32]
	strip_meta_path.write_text(json.dumps(strip_meta, indent=2) + "\n", encoding="utf-8")
	print(f"enhanced {path} terminal", flush=True)


def main() -> int:
	repair_g45_hurt()
	enhance_g44_death_terminal()
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
