"""Repair G35 rows that were generated as time-lapse duplicates."""
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G35"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G35_backup_pre_repair"


def frames(name: str, source: Path | None = None):
    return split_motion_sheet((source or WORK) / f"{name}_sheet.png", 4)


def write(motion_id: str, images) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def keep_primary(frame: Image.Image) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    alpha = data[:, :, 3]
    mask = (alpha > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if count <= 2:
        return frame.copy()
    primary = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    data[:, :, 3] = np.where(labels == primary, alpha, 0).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def rotate(frame: Image.Image, angle: float) -> Image.Image:
    return frame.rotate(angle, resample=Image.Resampling.BICUBIC, center=(128, 196))


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)

    idle_src = frames("idle", BACKUP)
    walk_src = frames("walk", BACKUP)
    attack_src = frames("attack_prism_beam", BACKUP)
    buff_src = frames("buff_spotlight", BACKUP)
    death = frames("death", BACKUP)

    idle = [keep_primary(frame) for frame in idle_src]
    walk = [keep_primary(frame) for frame in walk_src]
    buff = [keep_primary(frame) for frame in buff_src]
    write("idle", idle)
    write("walk", walk)
    write("buff_spotlight", buff)

    base = keep_primary(attack_src[0])
    charge = idle[2]
    peak = rotate(base, -4.0)
    recovery = idle[3]
    write("attack_prism_beam", [base, charge, peak, recovery])

    write("spawn", [death[3], death[2], death[1], idle[0]])


if __name__ == "__main__":
    main()
