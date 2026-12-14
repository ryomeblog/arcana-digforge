"""Repair G33's spawn row, which was generated as a disassembly sequence."""
from pathlib import Path
import shutil

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G33"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G33_backup_pre_fix"


def frames(path: Path):
    return split_motion_sheet(path, 4)


def write(motion_id: str, images) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in WORK.glob("*_sheet.png"):
            shutil.copy2(path, BACKUP / path.name)
        for path in WORK.glob("*_sheet.json"):
            shutil.copy2(path, BACKUP / path.name)
    death = frames(WORK / "death_sheet.png")
    idle = frames(WORK / "idle_sheet.png")
    # The generated spawn row ran assembled -> broken apart. Rebuild it from the
    # destruction poses in reverse and finish on the powered-on neutral pose.
    write("spawn", [death[3], death[2], death[0], idle[0]])


if __name__ == "__main__":
    main()
