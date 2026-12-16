"""DF-ART-11 terminal surgical repair for G46/G47/G48 pose continuity."""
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
BACKUP = ROOT / f"backup_art11_terminal_{time.strftime('%Y%m%d_%H%M%S')}"


def alpha_bbox(frame):
    arr = np.asarray(frame)
    ys, xs = np.nonzero(arr[:, :, 3] > 30)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)


def multiply_alpha(frame, factor):
    arr = np.asarray(frame).copy()
    arr[:, :, 3] = np.clip(arr[:, :, 3].astype(np.float32) * factor, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def resize_content_xy(frame, sx, sy):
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


def remove_dark_small_components(frame, max_area=320, brightness_limit=430):
    arr = np.asarray(frame).copy()
    alpha = (arr[:, :, 3] > 30).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    if count < 2:
        return frame, 0
    areas = stats[1:, 4]
    main = int(areas.argmax()) + 1
    removed = 0
    for index in range(1, count):
        if index == main:
            continue
        x, y, w, h, area = [int(v) for v in stats[index]]
        if area > max_area:
            continue
        pixels = arr[labels == index]
        brightness = float(pixels[:, :3].sum(axis=1).mean()) if len(pixels) else 999.0
        if brightness < brightness_limit:
            arr[labels == index] = (0, 0, 0, 0)
            removed += 1
    return Image.fromarray(arr, "RGBA"), removed


def remove_upper_detached(frame, max_y=45, max_area=1000):
    arr = np.asarray(frame).copy()
    alpha = (arr[:, :, 3] > 30).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    removed = 0
    for index in range(1, count):
        x, y, w, h, area = [int(v) for v in stats[index]]
        if y + h <= max_y and area <= max_area:
            arr[labels == index] = (0, 0, 0, 0)
            removed += 1
    return Image.fromarray(arr, "RGBA"), removed


def composite(back, front):
    out = Image.new("RGBA", back.size, (0, 0, 0, 0))
    out.alpha_composite(back)
    out.alpha_composite(front)
    return out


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
    _img, _fw, frames = load_strip(path)
    save_strip(path, fn(frames))
    print(f"edited {unit} {motion}")


def g46_heal_hymn(frames):
    # f3の左翼は白い翼だが薄く、緑背景では黒い異物に見える。羽の淡色部だけを不透明寄りへ補正する。
    arr = np.asarray(frames[2]).copy()
    yy, xx = np.indices(arr.shape[:2])
    region = (xx >= 45) & (xx <= 118) & (yy >= 20) & (yy <= 160)
    pale = (arr[:, :, 0] > 120) & (arr[:, :, 1] > 105) & (arr[:, :, 2] > 95) & (arr[:, :, 3] > 20)
    mask = region & pale
    arr[:, :, 3] = np.where(mask, np.clip(arr[:, :, 3].astype(np.float32) * 1.30 + 18, 0, 255), arr[:, :, 3]).astype(np.uint8)
    for channel, target in enumerate((250, 244, 226)):
        arr[:, :, channel] = np.where(mask, np.clip(arr[:, :, channel].astype(np.float32) * 0.78 + target * 0.22, 0, 255), arr[:, :, channel]).astype(np.uint8)
    frames[2] = Image.fromarray(arr, "RGBA")
    return frames


def g46_resurrection_aria(frames):
    recovery = scale_content(frames[0], 0.98)
    frames[3] = shift_content(recovery, 0, 4)
    return frames


def g46_death(frames):
    terminal = resize_content_xy(frames[3], 1.12, 0.72)
    frames[3] = multiply_alpha(terminal, 0.72)
    return frames


def g46_spawn(frames):
    _img, _fw, idle = load_strip(ROOT / "G46" / "hover_idle_sheet.png")
    base = idle[0]
    first = shift_content(multiply_alpha(base, 0.52), 0, -8)
    second = shift_content(multiply_alpha(base, 0.72), 0, -4)
    third = shift_content(multiply_alpha(base, 0.90), 0, 0)
    return [first, second, third, base.copy()]

def g47_attack_twilight(frames):
    frames[0] = scale_content(frames[0], 0.95)
    frames[2] = scale_content(frames[2], 0.95)
    return frames


def g47_spawn(frames):
    _img, _fw, idle = load_strip(ROOT / "G47" / "idle_sheet.png")
    base = idle[0]
    return [
        multiply_alpha(base, 0.56),
        multiply_alpha(base, 0.74),
        multiply_alpha(base, 0.90),
        base.copy(),
    ]


def g47_attack_ragnarok(frames):
    frames[3] = scale_content(frames[3], 1.28)
    return frames


def g47_death(frames):
    fixed, count = remove_upper_detached(frames[3])
    print(f"  removed {count} upper detached death fragments")
    frames[3] = fixed
    return frames


def g48_fly(frames):
    loopback = shift_content(frames[0], 0, -8)
    frames[3] = loopback
    return frames


def g48_death(frames):
    frames[0] = scale_content(frames[0], 1.08)
    frames[1] = scale_content(frames[1], 1.04)
    return frames


def g48_spawn(frames):
    swirl = frames[2]
    body_early = frames[0]
    body_late = frames[1]
    final = frames[3]
    first = multiply_alpha(swirl, 0.82)
    second = composite(multiply_alpha(swirl, 0.50), multiply_alpha(body_early, 0.58))
    third = composite(multiply_alpha(swirl, 0.20), multiply_alpha(body_late, 0.90))
    return [first, second, third, final]


JOBS = [
    ("G46", "heal_hymn", g46_heal_hymn),
    ("G46", "resurrection_aria", g46_resurrection_aria),
    ("G46", "death", g46_death),
    ("G46", "spawn", g46_spawn),
    ("G47", "attack_twilight_cleave", g47_attack_twilight),
    ("G47", "spawn", g47_spawn),
    ("G47", "attack_ragnarok_siege", g47_attack_ragnarok),
    ("G47", "death", g47_death),
    ("G48", "fly", g48_fly),
    ("G48", "death", g48_death),
    ("G48", "spawn", g48_spawn),
]


if __name__ == "__main__":
    for unit, motion, fn in JOBS:
        edit(unit, motion, fn)
    print(f"backup {BACKUP}")
