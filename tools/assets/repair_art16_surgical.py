"""DF-ART-16 外科的修復: E09/E15/E05/E19の分離断片・スケール跳び・death逆転を修復する。"""
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cv2
import numpy as np
from PIL import Image

from repair_surgical_common import load_strip, save_strip, scale_content, shift_content

ROOT = Path("_work/unit_actions")
BACKUP = ROOT / f"backup_art16_{time.strftime('%Y%m%d_%H%M%S')}"


def alpha_bbox(frame):
	arr = np.asarray(frame)
	mask = arr[:, :, 3] > 30
	ys, xs = np.nonzero(mask)
	if len(ys) == 0:
		return None
	return int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)


def resize_content_xy(frame, sx, sy):
	"""セル内コンテンツを水平・垂直別倍率で変形し、下端の余白を維持する。"""
	box = alpha_bbox(frame)
	if box is None:
		return frame
	x0, y0, x1, y1 = box
	content = frame.crop((x0, y0, x1, y1))
	nw = max(1, int(round(content.width * sx)))
	nh = max(1, int(round(content.height * sy)))
	content = content.resize((nw, nh), Image.Resampling.LANCZOS)
	out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
	nx = (frame.width - nw) // 2
	ny = frame.height - nh - (frame.height - y1)
	nx = max(0, min(max(0, frame.width - nw), nx))
	ny = max(0, min(max(0, frame.height - nh), ny))
	out.alpha_composite(content, (nx, ny))
	return out


def remove_vertical_detached(frame, max_area=2500, gap=5):
	"""主本体より上/下に離れた小さな冠・骨などの分離断片だけを除去する。"""
	arr = np.asarray(frame).copy()
	alpha = (arr[:, :, 3] > 30).astype(np.uint8)
	n, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
	if n < 2:
		return frame, 0
	areas = stats[1:, 4]
	main_index = int(areas.argmax()) + 1
	main_x, main_y, main_w, main_h, _main_area = stats[main_index]
	main_top = int(main_y)
	main_bottom = int(main_y + main_h - 1)
	removed = 0
	for i in range(1, n):
		if i == main_index:
			continue
		x, y, w, h, area = [int(v) for v in stats[i]]
		if area > max_area:
			continue
		top = y
		bottom = y + h - 1
		if bottom < main_top - gap or top > main_bottom + gap:
			arr[labels == i] = (0, 0, 0, 0)
			removed += 1
	return Image.fromarray(arr, "RGBA"), removed


def align_bottom(frame, target_bottom):
	box = alpha_bbox(frame)
	if box is None:
		return frame
	return shift_content(frame, 0, int(round(target_bottom - box[3])))


def align_bottoms(frames, target_bottom):
	return [align_bottom(frame, target_bottom) for frame in frames]


def backup_once(unit, motion):
	src = ROOT / unit / f"{motion}_sheet.png"
	dst = BACKUP / unit / f"{motion}_sheet.png"
	if not dst.exists() and src.exists():
		dst.parent.mkdir(parents=True, exist_ok=True)
		shutil.copy2(src, dst)
		meta = src.with_suffix(".json")
		if meta.exists():
			shutil.copy2(meta, dst.with_suffix(".json"))


def edit(unit, motion, fn):
	backup_once(unit, motion)
	path = ROOT / unit / f"{motion}_sheet.png"
	img, fw, frames = load_strip(path)
	frames = fn(frames)
	save_strip(path, frames)
	print(f"edited {unit} {motion}")


def e09_remove_fragments(frames):
	out = []
	total = 0
	for frame in frames:
		fixed, count = remove_vertical_detached(frame)
		total += count
		out.append(fixed)
	print(f"  removed {total} vertical detached fragments")
	return out


def e09_float_move(frames):
	frames = e09_remove_fragments(frames)
	frames[1] = scale_content(frames[1], 1.08)
	return frames


def e09_hurt(frames):
	frames = e09_remove_fragments(frames)
	# 骨の破片を除去すると本体だけがセル上部へ残り、被弾時に上へ跳んで見える。
	# 先にidle/float_moveと同じ基線へ揃えてから拡大し、行間の体格差も抑える。
	frames = align_bottoms(frames, 375)
	factors = [1.05, 1.22, 1.12, 1.18]
	return [scale_content(frame, factor) for frame, factor in zip(frames, factors, strict=True)]


def e09_death(frames):
	# f2で屈んだ後、f3が再び直立して見える逆転を防ぐ。f3を横へわずかに広げ、
	# 縦方向だけ潰して「衣が崩れ落ちる過程」として読める高さへ下げる。
	frames[2] = resize_content_xy(frames[2], 1.04, 0.78)
	return align_bottoms(frames, 375)


def scale_each(factors):
	def apply(frames):
		return [scale_content(frame, factor) for frame, factor in zip(frames, factors, strict=True)]
	return apply


JOBS = [
	("E09", "float_move", e09_float_move),
	("E09", "hurt", e09_hurt),
	("E09", "death", e09_death),
	# E15は翼端を含むbboxがコマごとに跳び、被弾・咆哮・死亡で別個体のように見える。
	# セル幅を超えない範囲で高さを揃え、death f3の氷晶膨張だけを抑える。
	("E15", "fly", scale_each([0.97, 1.0, 1.15, 1.08])),
	("E15", "hurt", scale_each([0.97, 1.0, 0.91, 1.15])),
	("E15", "death", scale_each([1.0, 1.0, 0.815, 1.0])),
	("E15", "roar", scale_each([1.0, 1.0, 0.90, 1.15])),
	# E05/E19はwalk/attack行だけ一回り大きく、hurtは縮んで見える。
	# idle行の本体高を基準に、歩行・攻撃・被弾の切替で体格が変わらない倍率へ揃える。
	("E05", "walk", scale_each([0.89, 0.89, 0.89, 0.89])),
	("E05", "hurt", scale_each([1.10, 1.10, 1.10, 1.05])),
	("E05", "attack_bow_shot", scale_each([0.92, 0.92, 0.92, 0.92])),
	("E19", "walk", scale_each([0.90, 0.90, 0.90, 0.90])),
]


if __name__ == "__main__":
	for unit, motion, fn in JOBS:
		edit(unit, motion, fn)
	print(f"backup {BACKUP}")
