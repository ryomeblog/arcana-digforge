"""Repair G32's living-armor rows using the solid armor poses and terminal pile."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G32"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G32_backup_pre_fix"


def frames(path: Path) -> list[Image.Image]:
    return split_motion_sheet(path, 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def rotate(frame: Image.Image, angle: float) -> Image.Image:
    return frame.rotate(angle, resample=Image.Resampling.BICUBIC, center=(128, 150))


def remove_bottom_intrusion(frame: Image.Image) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    mask = (data[:, :, 3] > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for label in range(1, count):
        _x, y, _w, _h, area = [int(v) for v in stats[label]]
        if y >= 228 and area < 2000:
            data[labels == label, 3] = 0
    return Image.fromarray(data, "RGBA")


def main() -> None:
    idle = frames(BACKUP / "idle_sheet.png")
    attack = frames(BACKUP / "attack_mace_smash_sheet.png")
    stance = frames(BACKUP / "fortify_stance_sheet.png")
    death_source = frames(BACKUP / "death_sheet.png")

    write("attack_mace_smash", [attack[0], attack[1], remove_bottom_intrusion(attack[2]), remove_bottom_intrusion(attack[3])])
    write("fortify_idle", [stance[3], rotate(stance[3], -1.2), rotate(stance[3], 1.2), stance[3]])
    write("hurt", [idle[0], rotate(idle[0], -3.0), rotate(idle[0], 2.2), idle[0]])

    death = [idle[0], death_source[0], death_source[2], death_source[3]]
    write("death", death)
    write("spawn", [death[3], death[2], death[1], death[0]])


if __name__ == "__main__":
    main()
