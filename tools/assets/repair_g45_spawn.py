"""Repair G45's abyssal spawn by replacing the duplicated emerging pose."""
from pathlib import Path
import shutil

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G45"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G45_backup_pre_spawn_fix"


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)
    idle = split_motion_sheet(BACKUP / "idle_sheet.png", 4)
    death = split_motion_sheet(BACKUP / "death_sheet.png", 4)
    spawn = split_motion_sheet(BACKUP / "spawn_sheet.png", 4)
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == "spawn")
    # The generated middle keyframe contains two overlapping heads. Build the
    # entrance from the terminal abyssal residue, the clean portal pose, the
    # glowing materialized pose, and finally the normal idle silhouette.
    frames = [death[3], spawn[1], spawn[3], idle[0]]
    write_unit_motion_strip(UNIT, motion, frames, cell_size_for(design))


if __name__ == "__main__":
    main()
