"""Clean G31's faint backing noise and make the terminal order read correctly."""
from pathlib import Path

import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G31"
BACKUP = ROOT / "_work" / "unit_actions" / "G31_backup_pre_fix"


def frames(path: Path) -> list[Image.Image]:
    return split_motion_sheet(path, 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def clean(frame: Image.Image) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[:, :, 3] = np.where(data[:, :, 3] < 100, 0, data[:, :, 3])
    return Image.fromarray(data, "RGBA")


def main() -> None:
    hurt = [clean(frame) for frame in frames(BACKUP / "hurt_sheet.png")]
    source = [clean(frame) for frame in frames(BACKUP / "death_sheet.png")]
    write("hurt", hurt)
    death = [source[0], source[1], source[3], source[2]]
    write("death", death)
    write("spawn", [death[3], death[2], death[1], death[0]])


if __name__ == "__main__":
    main()
