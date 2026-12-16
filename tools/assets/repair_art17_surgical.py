"""DF-ART-17 外科的修復: E27の終端縮小とdeath逆転を修復する。"""
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cv2
import numpy as np
from PIL import Image, ImageDraw

from repair_surgical_common import load_strip, save_strip, scale_content, shift_content

ROOT = Path("_work/unit_actions")
BACKUP = ROOT / f"backup_art17_{time.strftime('%Y%m%d_%H%M%S')}"
UNIT = "E27"


def alpha_bbox(frame):
	arr = np.asarray(frame)
	mask = arr[:, :, 3] > 30
	ys, xs = np.nonzero(mask)
	if len(ys) == 0:
		return None
	return int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)


def backup_once(motion):
	src = ROOT / UNIT / f"{motion}_sheet.png"
	dst = BACKUP / UNIT / f"{motion}_sheet.png"
	if not dst.exists() and src.exists():
		dst.parent.mkdir(parents=True, exist_ok=True)
		shutil.copy2(src, dst)
		meta = src.with_suffix(".json")
		if meta.exists():
			shutil.copy2(meta, dst.with_suffix(".json"))


def edit(motion, fn):
	backup_once(motion)
	path = ROOT / UNIT / f"{motion}_sheet.png"
	_img, _fw, frames = load_strip(path)
	frames = fn(frames)
	save_strip(path, frames)
	print(f"edited {UNIT} {motion}")


def scale_terminal_to_reference(frames, height_ratio=0.98):
	heights = []
	for frame in frames[:3]:
		box = alpha_bbox(frame)
		if box is not None:
			heights.append(box[3] - box[1])
	box = alpha_bbox(frames[3])
	if not heights or box is None:
		return frames
	target = float(np.median(heights)) * height_ratio
	current = max(1, box[3] - box[1])
	frames[3] = scale_content(frames[3], target / current)
	return frames


def alpha_scaled(frame, factor):
	data = np.asarray(frame.convert("RGBA")).copy()
	data[:, :, 3] = np.clip(data[:, :, 3].astype(np.float32) * factor, 0, 255).astype(np.uint8)
	return Image.fromarray(data, "RGBA")


def directional_dissolve(frame, seed=27):
	"""右向きE27の頭・胸を残し、尾・翼・後半身ほど星粒子化した中間崩壊を作る。"""
	box = alpha_bbox(frame)
	if box is None:
		return frame
	x0, y0, x1, y1 = box
	data = np.asarray(frame.convert("RGBA")).copy()
	alpha = data[:, :, 3].astype(np.float32) / 255.0
	h, w = alpha.shape
	yy, xx = np.mgrid[0:h, 0:w]
	xn = np.clip((xx - x0) / max(1, x1 - x0), 0.0, 1.0)
	yn = np.clip((yy - y0) / max(1, y1 - y0), 0.0, 1.0)
	rng = np.random.default_rng(seed)
	noise = rng.random((h, w), dtype=np.float32)
	noise = cv2.GaussianBlur(noise, (0, 0), 5.0)
	noise = (noise - noise.min()) / max(0.001, noise.max() - noise.min())
	keep = 0.04 + 0.95 * (xn ** 1.7)
	keep *= 0.78 + 0.44 * noise
	keep *= 1.0 - 0.72 * (yn ** 1.4)
	mask = alpha > 0.04
	data[:, :, 3] = np.clip(data[:, :, 3].astype(np.float32) * np.where(mask, keep, 0.0), 0, 255).astype(np.uint8)
	return Image.fromarray(data, "RGBA")


def stardust_cloud(frame, count=110, seed=27):
	box = alpha_bbox(frame)
	out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
	if box is None:
		return out
	x0, y0, x1, y1 = box
	rng = np.random.default_rng(seed)
	draw = ImageDraw.Draw(out)
	colors = [(122, 240, 255), (200, 160, 255), (255, 255, 255), (108, 120, 255)]
	for _ in range(count):
		x = float(rng.normal((x0 + x1) * 0.48, (x1 - x0) * 0.19))
		y = float(rng.normal((y0 + y1) * 0.55, (y1 - y0) * 0.22))
		if x < x0 - 20 or x > x1 + 12 or y < y0 - 18 or y > y1 + 8:
			continue
		radius = float(rng.uniform(1.0, 2.8))
		color = colors[int(rng.integers(0, len(colors)))]
		alpha = int(rng.integers(105, 220))
		draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(*color, alpha))
		if radius > 1.8:
			draw.line((x - radius * 1.8, y, x + radius * 1.8, y), fill=(*color, alpha // 2), width=1)
			draw.line((x, y - radius * 1.8, x, y + radius * 1.8), fill=(*color, alpha // 2), width=1)
	return out


def repair_death(frames):
	base = scale_content(frames[1], 0.88)
	base = shift_content(base, 0, 8)
	ghost = directional_dissolve(base)
	ghost = alpha_scaled(ghost, 0.82)
	cloud = stardust_cloud(frames[1], count=150)
	out = cloud.copy()
	out.alpha_composite(ghost)
	frames[2] = out
	return frames


JOBS = [
	("roar", scale_terminal_to_reference),
	("attack_void_breath", scale_terminal_to_reference),
	("attack_starfall", scale_terminal_to_reference),
	("death", repair_death),
]


if __name__ == "__main__":
	for motion, fn in JOBS:
		edit(motion, fn)
	reorder = ROOT / UNIT / "reorder.txt"
	if reorder.exists():
		lines = [ln for ln in reorder.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("death ")]
		reorder.write_text("\\n".join(lines) + ("\\n" if lines else ""), encoding="utf-8", newline="\\n")
	print(f"backup {BACKUP}")
