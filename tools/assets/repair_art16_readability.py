"""DF-ART-16 residual repair: make E15 readable at battle zoom and soften wing-pose jumps.

The script is deterministic: the pre-repair strips are stored under
tools/assets/references/e15_art16_pre_readability/ on first run, and every later run
starts from those references instead of compounding the edits.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import cv2
import numpy as np
from PIL import Image, ImageEnhance

from repair_surgical_common import load_strip, save_strip

ROOT = Path("_work/unit_actions/E15")
REF_DIR = Path("tools/assets/references/e15_art16_pre_readability")
MOTIONS = ["fly_idle", "fly", "hurt", "death", "roar", "attack_frost_breath", "attack_blizzard"]
FLIGHT_MOTIONS = {"fly_idle", "fly"}


def reference_path(motion: str) -> Path:
	return REF_DIR / f"{motion}_sheet.png"


def strip_path(motion: str) -> Path:
	return ROOT / f"{motion}_sheet.png"


def ensure_reference(motion: str) -> Path:
	"""Keep the first pre-readability strip as the stable input for repeat runs."""
	ref = reference_path(motion)
	src = strip_path(motion)
	if not ref.exists():
		ref.parent.mkdir(parents=True, exist_ok=True)
		shutil.copy2(src, ref)
		meta_src = src.with_suffix(".json")
		if meta_src.exists():
			shutil.copy2(meta_src, ref.with_suffix(".json"))
	return ref


def strengthen_readability(frame: Image.Image) -> Image.Image:
	"""Strengthen the ice-blue contour and lower shading without changing alpha."""
	frame = frame.convert("RGBA")
	arr = np.asarray(frame).copy()
	alpha = arr[:, :, 3]
	rgb = Image.merge("RGB", [frame.getchannel(c) for c in "RGB"])
	rgb = ImageEnhance.Color(rgb).enhance(1.42)
	rgb = ImageEnhance.Contrast(rgb).enhance(1.16)
	out = np.asarray(rgb).copy().astype(np.float32)
	mask = (alpha > 25).astype(np.uint8)

	# Darken the existing contour. Two source pixels are still visible after the
	# large sheet is scaled down to normal battle height.
	eroded = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=2)
	edge = (mask.astype(bool) & ~eroded.astype(bool)).astype(np.float32)
	edge_strength = cv2.GaussianBlur(edge * 0.68, (3, 3), 0)
	edge_target = np.array([24, 64, 96], dtype=np.float32)
	for channel in range(3):
		out[:, :, channel] = out[:, :, channel] * (1.0 - edge_strength) + edge_target[channel] * edge_strength

	ys, _xs = np.where(mask.astype(bool))
	if len(ys):
		y0 = int(ys.min())
		y1 = int(ys.max()) + 1
		yn = (np.arange(alpha.shape[0], dtype=np.float32) - y0) / max(1.0, float(y1 - y0))
		profile = np.clip((yn - 0.36) / 0.55, 0.0, 1.0) ** 1.2 * 0.24
		shade = np.repeat(profile[:, None], alpha.shape[1], axis=1) * (alpha.astype(np.float32) / 255.0)
		shade = cv2.GaussianBlur(shade, (5, 5), 0)
		shade_target = np.array([62, 128, 190], dtype=np.float32)
		for channel in range(3):
			out[:, :, channel] = out[:, :, channel] * (1.0 - shade) + shade_target[channel] * shade

	return Image.fromarray(np.dstack([np.clip(out, 0, 255).astype(np.uint8), alpha]), "RGBA")


def soften_high_wing(frame: Image.Image) -> Image.Image:
	"""Lower the extreme vertical wing in flight frame 4 toward a horizontal sweep."""
	arr = np.asarray(frame.convert("RGBA")).copy()
	height, width = arr.shape[:2]
	poly = np.array([[45, 65], [225, 65], [238, 145], [190, 205], [122, 198], [55, 155]], np.int32)
	mask = np.zeros((height, width), np.uint8)
	cv2.fillPoly(mask, [poly], 255)
	mask[202:, :] = 0
	mask = cv2.GaussianBlur(mask, (7, 7), 0)
	mask_f = (mask.astype(np.float32) / 255.0)[..., None]

	root_y = 184.0
	scale_y = 0.80
	matrix = np.float32([[1, 0, 8], [0, 1.0 / scale_y, root_y - root_y / scale_y]])
	wing = arr.copy().astype(np.float32)
	wing[:, :, 3] *= mask_f[:, :, 0]
	wing = np.clip(wing, 0, 255).astype(np.uint8)
	warped = cv2.warpAffine(wing, matrix, (width, height), flags=cv2.INTER_LINEAR,
		borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

	base = arr.copy()
	reduce = np.clip(mask_f[:, :, 0] * 1.25, 0.0, 1.0)
	base[:, :, 3] = (base[:, :, 3].astype(np.float32) * (1.0 - reduce)).astype(np.uint8)
	result = Image.fromarray(base, "RGBA")
	result.alpha_composite(Image.fromarray(warped, "RGBA"))
	return result


def repair_motion(motion: str) -> None:
	ref = ensure_reference(motion)
	_img, _fw, frames = load_strip(ref)
	repaired = []
	for index, frame in enumerate(frames):
		if motion in FLIGHT_MOTIONS and index == 3:
			frame = soften_high_wing(frame)
		repaired.append(strengthen_readability(frame))
	save_strip(strip_path(motion), repaired)
	print(f"repaired E15 {motion}")


def main() -> int:
	for motion in MOTIONS:
		repair_motion(motion)
	print(f"references {REF_DIR}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
