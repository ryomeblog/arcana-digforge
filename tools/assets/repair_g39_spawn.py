"""Repair G39's reversed moonlight-petal spawn sequence."""
from pathlib import Path
import shutil

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G39"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G39_backup_pre_fix"


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)
    death = split_motion_sheet(BACKUP / "death_sheet.png", 4)
    idle = split_motion_sheet(BACKUP / "idle_sheet.png", 4)
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == "spawn")
    write_unit_motion_strip(UNIT, motion, [death[3], death[2], death[1], idle[0]], cell_size_for(design))


if __name__ == "__main__":
    main()
