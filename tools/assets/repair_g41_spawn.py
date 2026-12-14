"""Repair G41's reversed constellation-spawn sequence."""
from pathlib import Path
import shutil

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G41"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G41_backup_pre_spawn_fix"


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)
    spawn = split_motion_sheet(BACKUP / "spawn_sheet.png", 4)
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == "spawn")
    write_unit_motion_strip(UNIT, motion, [spawn[3], spawn[2], spawn[1], spawn[0]], cell_size_for(design))


if __name__ == "__main__":
    main()
