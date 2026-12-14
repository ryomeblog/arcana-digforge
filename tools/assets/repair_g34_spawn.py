"""Repair G34's spawn row by reversing the bat-dissolve death sequence."""
from pathlib import Path
import shutil

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G34"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G34_backup_pre_fix"


def frames(path: Path):
    return split_motion_sheet(path, 4)


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == "spawn")
    death = frames(BACKUP / "death_sheet.png")
    idle = frames(BACKUP / "idle_sheet.png")
    write_unit_motion_strip(UNIT, motion, [death[3], death[2], death[1], idle[0]], cell_size_for(design))


if __name__ == "__main__":
    main()
