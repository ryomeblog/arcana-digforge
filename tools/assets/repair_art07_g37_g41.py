"""Repair the remaining G37/G41 motion rows flagged in DF-ART-07."""
from pathlib import Path
import shutil

import numpy as np
from PIL import Image

from comfy_unit_actions import (
    ROOT,
    alpha_bbox,
    cell_size_for,
    clean_character_alpha,
    load_design,
    split_motion_sheet,
    write_unit_motion_strip,
)

WORK = ROOT / "_work" / "unit_actions"
RAW = ROOT / "_work" / "raw"


def backup(unit: str, name: str) -> Path:
    target = WORK / f"{unit}_backup_{name}"
    if not target.exists():
        target.mkdir(parents=True)
        for path in list((WORK / unit).glob("*_sheet.png")) + list((WORK / unit).glob("*_sheet.json")):
            shutil.copy2(path, target / path.name)
    return target


def motion(design: dict, motion_id: str) -> dict:
    return next(item for item in design["motions"] if item["id"] == motion_id)


def grid_frames(path: Path) -> list[Image.Image]:
    grid = Image.open(path).convert("RGBA")
    half_w = grid.width // 2
    half_h = grid.height // 2
    frames = []
    for index in range(4):
        x = (index % 2) * half_w
        y = (index // 2) * half_h
        frames.append(clean_character_alpha(grid.crop((x, y, x + half_w, y + half_h))))
    return frames


def erase_below(frame: Image.Image, cutoff_y: int) -> Image.Image:
    data = np.array(frame.convert("RGBA")).copy()
    data[cutoff_y:, :, 3] = 0
    return Image.fromarray(data, "RGBA")


def scale_to_reference(frame: Image.Image, *, reference_height: float, target_bottom: float) -> Image.Image:
    frame = frame.convert("RGBA")
    box = alpha_bbox(frame)
    width = box[2] - box[0]
    height = box[3] - box[1]
    if width <= 0 or height <= 0:
        return frame.copy()
    scale = min(1.0, reference_height / float(height))
    scaled_width = max(1, round(width * scale))
    scaled_height = max(1, round(height * scale))
    content = frame.crop(box).resize((scaled_width, scaled_height), Image.Resampling.LANCZOS)
    center_x = (box[0] + box[2]) * 0.5
    output = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    x = round(center_x - scaled_width * 0.5)
    y = round(target_bottom - scaled_height)
    output.alpha_composite(content, (x, y))
    return output


def align_bottom(frame: Image.Image, target_bottom: float) -> Image.Image:
    box = alpha_bbox(frame)
    dy = int(round(target_bottom - box[3]))
    if dy == 0:
        return frame.copy()
    output = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    output.alpha_composite(frame, (0, dy))
    return output


def main() -> None:
    # G37: the multi-row sheet clipped the mammoth at the top of the attack row.
    # The successful single-motion grid has the full head and tusks in all four poses.
    unit = "G37"
    backup(unit, "pre_art07")
    design, _folder = load_design(unit)
    frames = grid_frames(RAW / "unit_G37_attack_tusk_upheave_grid.png")
    write_unit_motion_strip(unit, motion(design, "attack_tusk_upheave"), frames, cell_size_for(design))

    # G41: keep the semantically strong original death/spawn keyframes, but remove
    # the vertically wrapped staff fragments and scale the oversized spawn poses
    # back to the idle silhouette instead of using the regenerated neutral poses.
    unit = "G41"
    backup(unit, "pre_art07")
    source = WORK / "G41_backup_pre_spawn_fix"
    design, _folder = load_design(unit)
    cell = cell_size_for(design)

    idle = split_motion_sheet(source / "idle_sheet.png", 4)
    idle_boxes = [alpha_bbox(frame) for frame in idle]
    reference_height = float(np.median([box[3] - box[1] for box in idle_boxes]))
    target_bottom = float(np.median([box[3] for box in idle_boxes]))

    death = split_motion_sheet(source / "death_sheet.png", 4)
    death = [erase_below(frame, cutoff) for frame, cutoff in zip(death, (205, 205, 205, 224), strict=True)]
    death = [align_bottom(frame, target_bottom) for frame in death]
    write_unit_motion_strip(unit, motion(design, "death"), death, cell)

    spawn = split_motion_sheet(source / "spawn_sheet.png", 4)
    spawn = [scale_to_reference(frame, reference_height=reference_height, target_bottom=target_bottom) for frame in spawn]
    write_unit_motion_strip(unit, motion(design, "spawn"), [spawn[3], spawn[2], spawn[1], spawn[0]], cell)


if __name__ == "__main__":
    main()
