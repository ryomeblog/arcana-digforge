"""Remove duplicated partial mammoths from G37's non-terminal rows."""
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G37"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G37_backup_pre_fix"
MOTIONS = ["idle", "walk", "attack_tusk_upheave", "frost_retaliation", "hurt"]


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


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)
    design, _folder = load_design(UNIT)
    for motion_id in MOTIONS:
        motion = next(m for m in design["motions"] if m["id"] == motion_id)
        source = split_motion_sheet(BACKUP / f"{motion_id}_sheet.png", 4)
        write_unit_motion_strip(UNIT, motion, [keep_primary(frame) for frame in source], cell_size_for(design))


if __name__ == "__main__":
    main()
