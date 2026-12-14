"""Rebuild G27 death/spawn strips from the valid generated keyframes."""
from pathlib import Path

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G27"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G27_backup_pre_fix"


def frames(path: Path) -> list:
    return split_motion_sheet(path, 4)


def write(motion_id: str, images: list) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def main() -> None:
    idle = frames(WORK / "idle_sheet.png")
    hurt = frames(WORK / "hurt_sheet.png")
    death_new = frames(WORK / "death_sheet.png")
    spawn_new = frames(WORK / "spawn_sheet.png")
    death_old = frames(BACKUP / "death_sheet.png")

    write("death", [
        idle[0],
        hurt[0],
        death_new[2],
        death_old[3],
    ])
    write("spawn", [
        death_old[3],
        death_new[2],
        spawn_new[2],
        idle[0],
    ])


if __name__ == "__main__":
    main()
