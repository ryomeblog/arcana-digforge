"""薄い演出シートをクリーニングしつつ、alpha・輪郭・芯の強度を補強する。

生成済みのキーフレームを再生成せずに直せる範囲を後処理で補強する。
再実行時に強調が重複しないよう、出力は常に現在のシートではなく
`_work/raw` の生成済みキーフレームから作り直す（lightning のみ代表フレームから再構成）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
from build_assets import write_sheet  # noqa: E402
import comfy_enemy_fx as enemy_fx  # noqa: E402

RAW = ROOT / "_work" / "raw"
FX_OUT = ROOT / "assets/images/fx"
ENEMY_OUT = FX_OUT / "enemies"
CELL = 256

# alpha_power は 1 未満ほど低中alphaを強く持ち上げる。floor 以下は backdrop 残りとして消す。
TARGETS: dict[str, dict] = {
	"gacha_radial": {
		"path": FX_OUT / "gacha_radial_sheet.png", "prefix": "fxv2_gacha_radial", "count": 4,
		"alpha_power": 0.50, "alpha_gain": 1.06, "floor": 30.0, "dilate": 1, "halo": 0.68,
		"halo_tint": (80, 190, 255), "tint_mix": 0.70, "saturation": 1.12, "brightness": 1.12,
	},
	"heal": {
		"path": FX_OUT / "heal_sheet.png", "prefix": "fxv2_heal", "count": 4,
		"alpha_power": 0.66, "alpha_gain": 1.05, "floor": 24.0, "dilate": 1, "halo": 0.65,
		"halo_tint": (30, 235, 120), "tint_mix": 0.48, "saturation": 1.32, "brightness": 1.18,
	},
	"gacha_sparkle": {
		"path": FX_OUT / "gacha_sparkle_sheet.png", "prefix": "fxv2_gacha_sparkle", "count": 4,
		"alpha_power": 0.62, "alpha_gain": 1.05, "floor": 24.0, "dilate": 1, "halo": 0.62,
		"halo_tint": (255, 196, 45), "tint_mix": 0.52, "saturation": 1.18, "brightness": 1.15, "core_min": 225.0, "core_threshold": 100.0,
	},
	"gacha_confetti": {
		"path": FX_OUT / "gacha_confetti_sheet.png", "prefix": "fxv2_gacha_confetti", "count": 4,
		"alpha_power": 0.66, "alpha_gain": 1.06, "floor": 24.0, "dilate": 1, "halo": 0.80,
		"halo_tint": None, "tint_mix": 0.0, "saturation": 1.65, "brightness": 1.18, "core_min": 220.0, "core_threshold": 90.0,
	},
	"E27_starfall": {
		"path": ENEMY_OUT / "E27_starfall_sheet.png", "prefix": "enemyv2_E27_fx_starfall", "count": 5,
		"alpha_power": 0.58, "alpha_gain": 1.06, "floor": 24.0, "dilate": 1, "halo": 0.72,
		"halo_tint": (190, 105, 255), "tint_mix": 0.55, "saturation": 1.25, "brightness": 1.18, "core_min": 225.0, "core_threshold": 100.0,
	},
	"E26_flurry_slashes": {
		"path": ENEMY_OUT / "E26_flurry_slashes_sheet.png", "prefix": "enemyv2_E26_fx_flurry_slashes", "count": 4,
		"alpha_power": 0.68, "alpha_gain": 1.04, "floor": 24.0, "dilate": 1, "halo": 0.50,
		"halo_tint": (0, 110, 255), "tint_mix": 0.45, "saturation": 1.25, "brightness": 1.10,
	},
	"E30_end_ray": {
		"path": ENEMY_OUT / "E30_end_ray_sheet.png", "prefix": "enemyv2_E30_fx_end_ray", "count": 4,
		"alpha_power": 0.72, "alpha_gain": 1.04, "floor": 24.0, "dilate": 2, "halo": 1.00, "halo_blur": 1.15,
		"halo_tint": (255, 190, 55), "tint_mix": 0.45, "saturation": 1.20, "brightness": 1.12,
	},
	"E25_star_barrier": {
		"path": ENEMY_OUT / "E25_star_barrier_sheet.png", "prefix": "enemyv2_E25_fx_star_barrier", "count": 5,
		"alpha_power": 0.48, "alpha_gain": 1.02, "floor": 24.0, "dilate": 2, "halo": 0.60,
		"halo_tint": (75, 170, 255), "tint_mix": 0.60, "saturation": 1.25, "brightness": 1.18,
	},
	"E30_god_barrier": {
		"path": ENEMY_OUT / "E30_god_barrier_sheet.png", "prefix": "enemyv2_E30_fx_god_barrier", "count": 5,
		"alpha_power": 0.58, "alpha_gain": 1.03, "floor": 24.0, "dilate": 1, "halo": 0.50,
		"halo_tint": (255, 205, 70), "tint_mix": 0.55, "saturation": 1.24, "brightness": 1.13,
	},
	"lightning": {
		"path": FX_OUT / "lightning_sheet.png", "prefix": "fxv2_lightning", "count": 4,
		"alpha_power": 0.62, "alpha_gain": 1.03, "floor": 24.0, "dilate": 1, "halo": 0.70,
		"halo_tint": (0, 95, 255), "tint_mix": 0.55, "saturation": 1.42, "brightness": 1.18,
	},
}

DESCRIPTIONS = {
	"gacha_radial": "white radial manga speed lines with a cyan outline and transparent center",
	"heal": "soft green healing sparkles rising",
	"gacha_sparkle": "a burst of sharp gold and white star-shaped glints",
	"gacha_confetti": "tiny celebration confetti pieces bursting outward from the center",
	"lightning": "a blue lightning bolt strike",
	"E27_starfall": "Glowing stars falling and exploding.",
	"E26_flurry_slashes": "Three rapid cyan light slashes.",
	"E30_end_ray": "Golden rays of light with violet edges.",
	"E25_star_barrier": "A transparent starry dome barrier.",
	"E30_god_barrier": "Golden rune barrier sphere.",
}


def blur_channel(channel: np.ndarray, radius: float) -> np.ndarray:
	im = Image.fromarray(np.clip(channel, 0, 255).astype(np.uint8), "L")
	if radius > 0.0:
		im = im.filter(ImageFilter.GaussianBlur(radius))
	return np.asarray(im).astype(np.float32)


def dilate_mask(mask: np.ndarray, iterations: int) -> np.ndarray:
	out = mask.copy()
	for _ in range(max(0, iterations)):
		padded = np.pad(out, 1, mode="constant", constant_values=False)
		grown = np.zeros_like(out)
		for dy in range(3):
			for dx in range(3):
				grown |= padded[dy:dy + out.shape[0], dx:dx + out.shape[1]]
		out = grown
	return out


def composite_over(rgb: np.ndarray, alpha: np.ndarray, under_rgb: np.ndarray, under_alpha: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
	top = alpha.astype(np.float32) / 255.0
	bottom = under_alpha.astype(np.float32) / 255.0
	out_a = top + bottom * (1.0 - top)
	den = np.maximum(out_a, 1e-5)
	out_rgb = (rgb * top[:, :, None] + under_rgb * bottom[:, :, None] * (1.0 - top[:, :, None])) / den[:, :, None]
	return np.clip(out_rgb, 0, 255), np.clip(out_a * 255.0, 0, 255)


def adjust_colors(rgb: np.ndarray, saturation: float, brightness: float) -> np.ndarray:
	mean = rgb.mean(axis=2, keepdims=True)
	return np.clip((mean + (rgb - mean) * saturation) * brightness, 0, 255)


def propagated_colors(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
	a = alpha.astype(np.float32) / 255.0
	den = blur_channel(a * 255.0, 1.4) / 255.0
	out = np.zeros_like(rgb, dtype=np.float32)
	for ch in range(3):
		num = blur_channel(rgb[:, :, ch] * a, 1.4)
		out[:, :, ch] = num / np.maximum(den, 1e-4)
	return np.clip(out, 0, 255)


def enhance_frame(im: Image.Image, cfg: dict) -> Image.Image:
	im = im.convert("RGBA")
	data = np.asarray(im).astype(np.float32)
	rgb = data[:, :, :3]
	alpha = data[:, :, 3]
	source_alpha = alpha.copy()
	floor = float(cfg.get("floor", 24.0))
	alpha[alpha <= floor] = 0.0
	# alphaを持ち上げる前に色を調整し、透明部分の不定色は合成へ使わない。
	rgb = adjust_colors(rgb, float(cfg.get("saturation", 1.0)), float(cfg.get("brightness", 1.0)))
	norm = np.clip((alpha - floor) / max(1.0, 255.0 - floor), 0.0, 1.0)
	alpha = np.power(norm, float(cfg.get("alpha_power", 0.65))) * 255.0 * float(cfg.get("alpha_gain", 1.0))
	alpha[norm <= 0.0] = 0.0
	alpha = np.clip(alpha, 0, 255)
	core_min = float(cfg.get("core_min", 0.0))
	if core_min > 0.0:
		strong = source_alpha >= float(cfg.get("core_threshold", 128.0))
		alpha[strong] = np.maximum(alpha[strong], core_min)

	core_mask = alpha > 20.0
	halo_alpha = np.zeros_like(alpha)
	halo_rgb = np.zeros_like(rgb)
	if int(cfg.get("dilate", 0)) > 0 and np.any(core_mask):
		grown = dilate_mask(core_mask, int(cfg.get("dilate", 1)))
		halo_alpha = blur_channel(grown.astype(np.float32) * 255.0, float(cfg.get("halo_blur", 0.9))) * float(cfg.get("halo", 0.4))
		prop = propagated_colors(rgb, alpha)
		tint = cfg.get("halo_tint")
		if tint is not None:
			mix = float(cfg.get("tint_mix", 0.55))
			halo_rgb = prop * (1.0 - mix) + np.asarray(tint, dtype=np.float32) * mix
		else:
			halo_rgb = prop
		rgb, alpha = composite_over(rgb, alpha, halo_rgb, np.clip(halo_alpha, 0, 255))

	out = np.dstack([rgb, alpha]).astype(np.uint8)
	return Image.fromarray(out, "RGBA")


def load_clean_frames(prefix: str, count: int, description: str) -> list[Image.Image]:
	frames: list[Image.Image] = []
	for index in range(1, count + 1):
		path = RAW / f"{prefix}_k{index}.png"
		if not enemy_fx.valid_effect(path):
			raise FileNotFoundError(f"missing/invalid keyframe: {path}")
		effect = {"description_en": description}
		cleaned = enemy_fx.clean_effect_frame(path, effect)
		frames.append(cleaned)
	dx, dy = enemy_fx.sequence_alignment(frames)
	frames = [enemy_fx.shift_image(im, dx, dy) for im in frames]
	frames = enemy_fx.normalize_scale(frames)
	return [ImageOps.contain(im, (CELL, CELL), method=Image.Resampling.LANCZOS) for im in frames]


def crop_alpha(im: Image.Image, margin: int = 12) -> Image.Image:
	a = np.asarray(im.getchannel("A"))
	ys, xs = np.where(a > 24)
	if len(xs) == 0:
		return im
	x0 = max(0, int(xs.min()) - margin)
	y0 = max(0, int(ys.min()) - margin)
	x1 = min(im.width, int(xs.max()) + margin + 1)
	y1 = min(im.height, int(ys.max()) + margin + 1)
	return im.crop((x0, y0, x1, y1))


def paste_center(base_size: int, art: Image.Image) -> Image.Image:
	out = Image.new("RGBA", (base_size, base_size), (0, 0, 0, 0))
	out.alpha_composite(art, ((base_size - art.width) // 2, (base_size - art.height) // 2))
	return out


def rebuild_lightning(cfg: dict) -> list[Image.Image]:
	# 既存シートはフレームごとの落雷形状が別物だったため、最も形状が安定している
	# 生成済み k1 を共通母体にし、発生・極大・消散の強度差だけを付け直す。
	source = RAW / "fxv2_lightning_k1.png"
	if not enemy_fx.valid_effect(source):
		raise FileNotFoundError(f"missing/invalid lightning source: {source}")
	cleaned = enemy_fx.clean_effect_frame(source, {"description_en": "a blue lightning bolt strike"})
	art = crop_alpha(cleaned)
	# 1フレームだけを母体にするため、従来の巨大フレームに引っ張られた正規化をやめ、
	# セルの約7割を使う落雷として再レイアウトする。
	max_dim = max(art.size)
	base_scale = 178.0 / float(max_dim)
	params = [
		(0.76, 0.70, 0.0),
		(0.90, 0.88, 0.0),
		(1.00, 1.00, 0.0),
		(0.93, 0.55, 1.1),
	]
	frames: list[Image.Image] = []
	for scale_part, alpha_part, blur in params:
		sc = base_scale * scale_part
		size = (max(1, int(round(art.width * sc))), max(1, int(round(art.height * sc))))
		frame = art.resize(size, Image.Resampling.LANCZOS)
		if blur > 0.0:
			frame = frame.filter(ImageFilter.GaussianBlur(blur))
		frame = paste_center(CELL, frame)
		frame = enhance_frame(frame, cfg)
		data = np.asarray(frame).copy()
		data[:, :, 3] = np.clip(data[:, :, 3].astype(np.float32) * alpha_part, 0, 255).astype(np.uint8)
		frames.append(Image.fromarray(data, "RGBA"))
	return frames


def metrics(frames: list[Image.Image]) -> tuple[float, float, float]:
	occupancies = []
	alphas = []
	for im in frames:
		a = np.asarray(im.getchannel("A"), dtype=np.float32)
		mask = a > 24
		occupancies.append(float(mask.mean()))
		if np.any(mask):
			alphas.append(float(a[mask].mean()))
	return max(occupancies), float(np.mean(alphas)), float(np.std(occupancies) / max(np.mean(occupancies), 1e-6))


def strengthen(key: str) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
	cfg = TARGETS[key]
	old_meta = json.loads(cfg["path"].with_suffix(".json").read_text(encoding="utf-8"))
	old_sheet = Image.open(cfg["path"]).convert("RGBA")
	cols = int(old_meta.get("columns", 1))
	cw = int(old_meta.get("cell_width", CELL))
	ch = int(old_meta.get("cell_height", CELL))
	count = int(old_meta["animations"]["default"]["frames"])
	old_frames = [old_sheet.crop(((i % cols) * cw, (i // cols) * ch, (i % cols + 1) * cw, (i // cols + 1) * ch)) for i in range(count)]
	before = metrics(old_frames)

	if key == "lightning":
		frames = rebuild_lightning(cfg)
	else:
		frames = [enhance_frame(im, cfg) for im in load_clean_frames(str(cfg["prefix"]), int(cfg["count"]), DESCRIPTIONS.get(key, ""))]
	write_sheet(cfg["path"], (CELL, CELL), {"default": {"frames": frames, "fps": 12}})
	after = metrics(frames)
	return before, after


def main() -> int:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("keys", nargs="*")
	args = parser.parse_args()
	keys = args.keys or sorted(TARGETS)
	unknown = sorted(set(keys) - set(TARGETS))
	if unknown:
		parser.error("unknown keys: " + ", ".join(unknown))
	for key in keys:
		before, after = strengthen(key)
		print(f"{key}: occupancy {before[0]:.4f}->{after[0]:.4f}, alpha {before[1]:.1f}->{after[1]:.1f}, cv {before[2]:.2f}->{after[2]:.2f}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
