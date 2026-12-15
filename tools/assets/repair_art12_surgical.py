"""DF-ART-12 外科的修復: G35ビーム縁フェード・スポットライト縁柔軟化、G38白い下地除去。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageFilter

from repair_surgical_common import load_strip, save_strip

ROOT = Path("_work/unit_actions")


def feather_left_edge(frame, width_ratio=0.18):
    """セル左端で硬く切断された演出(ビーム等)を水平ランプでフェードさせる。"""
    arr = np.asarray(frame).astype(np.float32)
    w = frame.width
    ramp = np.clip(np.arange(w) / (w * width_ratio), 0.0, 1.0)
    arr[:, :, 3] *= ramp[None, :]
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def soften_spotlight(frame):
    """低彩度・高明度の半透明領域(スポットライト)のアルファ縁だけをぼかす。"""
    arr = np.asarray(frame).astype(np.float32)
    rgb = arr[:, :, :3] / 255.0
    alpha = arr[:, :, 3]
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    mask = (sat < 0.35) & (mx > 0.45) & (alpha > 15) & (alpha < 230)
    blurred = np.asarray(frame.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[:, :, 3]
    out_alpha = np.where(mask, np.minimum(alpha, blurred * 1.15), alpha)
    arr[:, :, 3] = out_alpha
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def remove_pale_blobs(frame, sat_thresh=0.22, val_thresh=0.75, max_area_ratio=0.08):
    """低彩度・高明度で本体と分離した白い下地状コンポーネントを除去する。"""
    import cv2
    arr = np.asarray(frame).copy()
    rgb = arr[:, :, :3].astype(np.float32) / 255.0
    alpha = arr[:, :, 3]
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    pale = ((sat < sat_thresh) & (mx > val_thresh) & (alpha > 20)).astype(np.uint8)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(pale, connectivity=8)
    cell_area = frame.width * frame.height
    removed = 0
    for i in range(1, n):
        area = stats[i, 4]
        if area < 12 or area > cell_area * max_area_ratio:
            continue
        # 白領域の外周に本体(高彩度)が隣接しない場合=浮遊する白塊とみなす
        comp = (labels == i).astype(np.uint8)
        dil = cv2.dilate(comp, np.ones((7, 7), np.uint8)) - comp
        ring_alpha = alpha[dil > 0]
        if len(ring_alpha) == 0:
            continue
        ring_rgb_sat = sat[dil > 0]
        colorful_ratio = float((ring_rgb_sat > 0.4).mean())
        if colorful_ratio < 0.25:
            arr[labels == i] = (0, 0, 0, 0)
            removed += 1
    return Image.fromarray(arr, "RGBA"), removed


def edit(unit, motion, fn):
    path = ROOT / unit / f"{motion}_sheet.png"
    img, fw, frames = load_strip(path)
    frames = fn(frames)
    save_strip(path, frames)
    print(f"edited {unit} {motion}")


def g35_attack(frames):
    return [frames[0]] + [feather_left_edge(f) for f in frames[1:]]


def g35_buff(frames):
    return [frames[0]] + [soften_spotlight(f) for f in frames[1:]]


def g38_idle(frames):
    out = []
    total = 0
    for f in frames:
        r, n = remove_pale_blobs(f)
        total += n
        out.append(r)
    print(f"  removed {total} pale blobs")
    return out


JOBS = [
    ("G35", "attack_prism_beam", g35_attack),
    ("G35", "buff_spotlight", g35_buff),
    ("G38", "idle_hover", g38_idle),
]

if __name__ == "__main__":
    for unit, motion, fn in JOBS:
        edit(unit, motion, fn)
