"""Clean G29's translucent backing rectangles and rebuild spawn in formation order."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G29"
WORK = ROOT / "_work" / "unit_actions" / UNIT


def frames(path: Path) -> list[Image.Image]:
    return split_motion_sheet(path, 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def clean_backing(frame: Image.Image) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    alpha = data[:, :, 3]
    alpha[alpha < 100] = 0
    alpha[:2, :] = 0
    alpha[-2:, :] = 0
    alpha[:, :2] = 0
    alpha[:, -2:] = 0
    data[:, :, 3] = alpha
    mask = (alpha > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for label in range(1, count):
        x, _y, w, h, _area = [int(v) for v in stats[label]]
        if (x >= 232 and w <= 16 and h >= 24) or (x >= 240 and w <= 4):
            data[labels == label, 3] = 0
    return Image.fromarray(data, "RGBA")


def raw_row(row: int) -> list[Image.Image]:
    return [Image.open(ROOT / "_work" / "raw" / f"unit_G29_multi2_partial_grid_r{row}_k{col}.png").convert("RGBA") for col in range(1, 5)]


def main() -> None:
    spawn_row = [clean_backing(frame) for frame in raw_row(1)]
    death = [clean_backing(frame) for frame in raw_row(2)]
    write("death", death)
    write("spawn", [death[3], death[2], spawn_row[1], spawn_row[0]])


if __name__ == "__main__":
    main()
