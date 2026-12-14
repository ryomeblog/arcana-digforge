"""Repair G28 walk overlap and restore death/spawn semantics from generated rows."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G28"
WORK = ROOT / "_work" / "unit_actions" / UNIT
CELL = 256


def frames(path: Path) -> list[Image.Image]:
    return split_motion_sheet(path, 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def component_frame(frame: Image.Image, component_index: int, *, scale: float = 1.32) -> Image.Image:
    data = np.asarray(frame.convert("RGBA"))
    mask = (data[:, :, 3] > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    areas = [(int(stats[label, cv2.CC_STAT_AREA]), label) for label in range(1, count)]
    areas.sort(reverse=True)
    if len(areas) <= component_index:
        raise ValueError("component missing")
    label = areas[component_index][1]
    x, y, w, h, _area = [int(v) for v in stats[label]]
    keep = cv2.dilate((labels == label).astype("uint8"), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
    isolated = data.copy()
    isolated[:, :, 3] = np.where(keep, isolated[:, :, 3], 0)
    pad = 4
    x0 = max(0, x - pad)
    y0 = max(0, y - pad)
    x1 = min(frame.width, x + w + pad)
    y1 = min(frame.height, y + h + pad)
    part = Image.fromarray(isolated, "RGBA").crop((x0, y0, x1, y1))
    part = part.resize((round(part.width * scale), round(part.height * scale)), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    out.alpha_composite(part, (round((CELL - part.width) / 2), 240 - part.height))
    return out


def main() -> None:
    walk = frames(WORK / "walk_sheet.png")
    upper_step = component_frame(walk[1], 0)
    lower_step = component_frame(walk[1], 1)
    write("walk", [walk[0], upper_step, lower_step, walk[3]])

    death_row = frames(WORK / "spawn_sheet.png")
    terminal = frames(WORK / "death_sheet.png")
    write("death", [death_row[0], death_row[1], death_row[2], terminal[3]])
    write("spawn", [death_row[3], death_row[2], death_row[1], death_row[0]])


if __name__ == "__main__":
    main()
