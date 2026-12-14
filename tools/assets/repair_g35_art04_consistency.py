"""Rebuild G35 rows from the canonical portrait for consistent scale, grounding, and costume color."""
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, alpha_bbox, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G35"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G35_backup_art04"
CELL = 256
GROUND_Y = 232


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def canonical_base() -> Image.Image:
    portrait = Image.open(ROOT / "assets/images/golems/G35_portrait.png").convert("RGBA")
    obj = portrait.crop(alpha_bbox(portrait))
    target_h = 206
    scale = target_h / obj.height
    obj = obj.resize((round(obj.width * scale), target_h), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    out.alpha_composite(obj, (CELL // 2 - obj.width // 2, GROUND_Y - obj.height))
    return out


def translate(frame: Image.Image, dx: float = 0.0, dy: float = 0.0) -> Image.Image:
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def rotate(frame: Image.Image, angle: float) -> Image.Image:
    return frame.rotate(angle, resample=Image.Resampling.BICUBIC, center=(CELL / 2, GROUND_Y))


def brightness(frame: Image.Image, factor: float) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[:, :, :3] = np.clip(data[:, :, :3].astype(np.float32) * factor, 0, 255).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def alpha_scaled(frame: Image.Image, factor: float) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[:, :, 3] = np.clip(data[:, :, 3].astype(np.float32) * factor, 0, 255).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def pose(frame: Image.Image, dx: float = 0.0, dy: float = 0.0, angle: float = 0.0, light: float = 1.0,
         sx: float = 1.0, sy: float = 1.0) -> Image.Image:
    # 立ち絵だけの静止感を避けるため、接地を保ったまま僅かな伸縮・傾きを付ける。
    src = brightness(frame, light)
    obj = src.crop(alpha_bbox(src))
    obj = obj.resize((max(1, round(obj.width * sx)), max(1, round(obj.height * sy))), Image.Resampling.LANCZOS)
    if abs(angle) > 0.01:
        obj = obj.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        obj = obj.crop(alpha_bbox(obj))
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    out.alpha_composite(obj, (round(CELL / 2 - obj.width / 2 + dx), round(GROUND_Y - obj.height + dy)))
    return out


def extract_sparkles() -> Image.Image:
    source = split_motion_sheet(WORK / "death_sheet.png", 4)[3].convert("RGBA")
    data = np.asarray(source).copy()
    alpha = data[:, :, 3]
    mask = (alpha > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    keep = np.zeros_like(mask)
    for label in range(1, count):
        if stats[label, cv2.CC_STAT_AREA] < 300:
            keep[labels == label] = 1
    data[:, :, 3] = (alpha * keep).astype(np.uint8)
    sparse = Image.fromarray(data, "RGBA")
    dense = Image.new("RGBA", sparse.size, (0, 0, 0, 0))
    for dx, dy, factor in [(0, 0, 1.5), (5, -4, 0.9), (-5, 5, 0.75)]:
        dense.alpha_composite(alpha_scaled(translate(sparse, dx, dy), factor))
    return dense


def composite_front(back: Image.Image, front: Image.Image) -> Image.Image:
    out = back.copy()
    out.alpha_composite(front)
    return out


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)

    base = canonical_base()
    sparkles = extract_sparkles()

    write("idle", [
        base,
        pose(base, 0, -2, -1.2, 1.0, 0.99, 1.02),
        pose(base, 1, -4, 1.5, 1.03, 1.02, 0.98),
        pose(base, -1, -2, -0.8, 1.0, 0.98, 1.03),
    ])
    write("walk", [
        pose(base, -5, 1, -3.0, 1.0, 1.04, 0.95),
        pose(base, -1, -6, 3.2, 1.0, 0.96, 1.05),
        pose(base, 5, 1, -2.4, 1.0, 1.04, 0.95),
        pose(base, 1, -6, 2.8, 1.0, 0.96, 1.05),
    ])
    write("attack_prism_beam", [
        pose(base, 4, 1, 3.2, 1.0, 1.03, 0.97),
        pose(base, -3, -2, -2.0, 1.0, 0.97, 1.03),
        pose(base, -9, -2, -3.0, 1.1, 0.95, 1.04),
        pose(base, 0, 0, 0.8, 1.0, 1.0, 1.0),
    ])
    write("buff_spotlight", [
        pose(base, 0, 0, 2.2, 1.0, 1.02, 0.98),
        pose(base, 0, -6, -2.0, 1.04, 0.98, 1.04),
        pose(base, 0, -11, -3.0, 1.14, 0.96, 1.07),
        pose(base, 0, -1, 0.8, 1.0, 1.0, 1.0),
    ])
    write("hurt", [
        pose(base, 6, 2, 6.0, 0.94, 1.04, 0.95),
        pose(base, -6, 3, -6.0, 0.9, 1.05, 0.94),
        pose(base, 4, 1, 4.0, 0.96, 1.02, 0.97),
        pose(base, 0, 0, 0.0),
    ])

    death_ghost = composite_front(sparkles, alpha_scaled(pose(base, 0, 2, 6.0, 0.78), 0.42))
    write("death", [
        pose(base, 0, 0, -1.0),
        pose(base, -2, 1, -4.0, 0.94),
        death_ghost,
        sparkles,
    ])

    materialize = composite_front(sparkles, alpha_scaled(base, 0.48))
    write("spawn", [
        alpha_scaled(sparkles, 0.75),
        materialize,
        pose(base, 0, -10, -2.0, 1.08),
        base,
    ])


if __name__ == "__main__":
    main()
