"""DF-ART-16 residual surgical fixes: E09 staff continuity and E05 hurt width."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw

from repair_art16_surgical import remove_vertical_detached, resize_content_xy
from repair_surgical_common import load_strip, save_strip

ROOT = Path("_work/unit_actions")
BASE_BACKUP = ROOT / "backup_art16_residues_base"
TARGETS = [("E09", "roar"), ("E09", "float_move"), ("E05", "hurt")]


def restore_from_base(unit, motion):
	src = ROOT / unit / f"{motion}_sheet.png"
	dst = BASE_BACKUP / unit / f"{motion}_sheet.png"
	if not dst.exists():
		dst.parent.mkdir(parents=True, exist_ok=True)
		shutil.copy2(src, dst)
		meta = src.with_suffix(".json")
		if meta.exists():
			shutil.copy2(meta, dst.with_suffix(".json"))
	shutil.copy2(dst, src)
	if dst.with_suffix(".json").exists():
		shutil.copy2(dst.with_suffix(".json"), src.with_suffix(".json"))


def edit(unit, motion, fn):
	restore_from_base(unit, motion)
	path = ROOT / unit / f"{motion}_sheet.png"
	_img, _fw, frames = load_strip(path)
	save_strip(path, fn(frames))
	print(f"edited {unit} {motion}")


def polygon_extract(frame, polygon, mask_adjust=None):
	mask = Image.new("L", frame.size, 0)
	ImageDraw.Draw(mask).polygon(polygon, fill=255)
	mask_arr = np.array(mask)
	if mask_adjust is not None:
		mask_arr = mask_adjust(mask_arr)
	out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
	out.paste(frame, (0, 0), Image.fromarray(mask_arr, "L"))
	return out


def overlay(frame, patch, dx, dy):
	layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
	layer.alpha_composite(patch, (int(dx), int(dy)))
	out = frame.copy()
	out.alpha_composite(layer)
	return out


def roar_staff_mask(mask_arr):
	y, x = np.indices(mask_arr.shape)
	mask_arr[(y > 95) & (x < 214)] = 0
	mask_arr[(y < 95) & (x < 210)] = 0
	mask_arr[y > 296] = 0
	return mask_arr


def float_staff_mask(mask_arr):
	_y, x = np.indices(mask_arr.shape)
	mask_arr[x < 204] = 0
	return mask_arr


def e09_roar(frames):
	staff = polygon_extract(
		frames[0],
		[(198, 0), (300, 0), (300, 135), (262, 145), (238, 335), (198, 335), (218, 145), (190, 135)],
		roar_staff_mask,
	)
	frames[1] = overlay(frames[1], staff, 3, -2)
	frames[2] = overlay(frames[2], staff, -8, 0)
	return frames


def crop_visible(frame, box):
	patch = frame.crop(box)
	arr = np.asarray(patch)
	ys, xs = np.nonzero(arr[:, :, 3] > 30)
	if len(xs) == 0:
		return patch
	return patch.crop((int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)))


def overlay_scaled_center(frame, patch, scale, cx, cy):
	resized = patch.resize((max(1, int(round(patch.width * scale))), max(1, int(round(patch.height * scale)))), Image.Resampling.LANCZOS)
	out = frame.copy()
	out.alpha_composite(resized, (int(round(cx - resized.width / 2)), int(round(cy - resized.height / 2))))
	return out


def e09_float_move(frames):
	staff = polygon_extract(frames[2], [(192, 90), (270, 90), (270, 384), (190, 384)], float_staff_mask)
	frames[0] = overlay(frames[0], staff, 8, -6)
	frames[1] = overlay(frames[1], staff, 53, 62)
	flame = crop_visible(frames[2], (198, 88, 250, 180))
	frames[3] = overlay_scaled_center(frames[3], flame, 0.8, 213, 238)
	return frames


def bow_mask(mask_arr):
	y, x = np.indices(mask_arr.shape)
	mask_arr[(y < 132) & (x < 155)] = 0
	return mask_arr


def e05_hurt(frames):
	frames[3], removed = remove_vertical_detached(frames[3])
	if removed:
		print(f"  removed {removed} detached fragments from E05 hurt frame 4")
	bow = polygon_extract(frames[2], [(142, 95), (190, 100), (198, 205), (145, 205)], bow_mask)
	frames[3] = overlay(frames[3], bow, 7, 12)
	frames[3] = resize_content_xy(frames[3], 1.08, 1.10)
	return frames


def main():
	for unit, motion in TARGETS:
		restore_from_base(unit, motion)
	edit("E09", "roar", e09_roar)
	edit("E09", "float_move", e09_float_move)
	edit("E05", "hurt", e05_hurt)
	print(f"base backup {BASE_BACKUP}")


if __name__ == "__main__":
	main()
