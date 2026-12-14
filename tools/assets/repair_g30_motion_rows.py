"""Repair G30 rows affected by stacked or intruding grid cells."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G30"
WORK = ROOT / "_work" / "unit_actions" / UNIT


def frames(path: Path) -> list[Image.Image]:
    return split_motion_sheet(path, 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def rotate(frame: Image.Image, angle: float) -> Image.Image:
    return frame.rotate(angle, resample=Image.Resampling.BICUBIC, center=(128, 150))


def clear_below(frame: Image.Image, y_cut: int) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[y_cut:, :, 3] = 0
    return Image.fromarray(data, "RGBA")


def keep_largest(frame: Image.Image) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    mask = (data[:, :, 3] > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if count <= 2:
        return frame.copy()
    label = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    keep = cv2.dilate((labels == label).astype("uint8"), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
    data[:, :, 3] = np.where(keep, data[:, :, 3], 0)
    return Image.fromarray(data, "RGBA")


def main() -> None:
    attack = frames(WORK / "attack_crystal_claw_sheet.png")
    write("attack_crystal_claw", [
        attack[0],
        attack[1],
        clear_below(attack[2], 158),
        keep_largest(attack[3]),
    ])

    walk = frames(WORK / "walk_sheet.png")
    write("walk", [
        walk[0],
        walk[1],
        rotate(walk[0], -2.5),
        rotate(walk[1], 2.5),
    ])

    takeoff = frames(WORK / "takeoff_sheet.png")
    write("takeoff", [takeoff[0], takeoff[1], takeoff[2], keep_largest(takeoff[3])])

    death = frames(WORK / "death_sheet.png")
    write("spawn", [death[3], death[2], death[1], death[0]])


if __name__ == "__main__":
    main()
