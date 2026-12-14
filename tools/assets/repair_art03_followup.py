"""Repair the follow-up DF-ART-03 issues in G24/G28/G30/G32."""
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, alpha_bbox, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip


def backup(unit: str) -> Path:
    work = ROOT / "_work" / "unit_actions" / unit
    dest = ROOT / "_work" / "unit_actions" / f"{unit}_backup_art03_followup"
    if not dest.exists():
        dest.mkdir(parents=True)
        for path in list(work.glob("*_sheet.png")) + list(work.glob("*_sheet.json")):
            shutil.copy2(path, dest / path.name)
    return dest


def frames(unit: str, motion: str, source: Path | None = None):
    base = source or (ROOT / "_work" / "unit_actions" / unit)
    return split_motion_sheet(base / f"{motion}_sheet.png", 4)


def write(unit: str, motion: str, images) -> None:
    design, _folder = load_design(unit)
    item = next(m for m in design["motions"] if m["id"] == motion)
    write_unit_motion_strip(unit, item, images, cell_size_for(design))


def scale_bottom(frame: Image.Image, scale: float) -> Image.Image:
    box = alpha_bbox(frame)
    crop = frame.crop(box)
    width = max(1, round((box[2] - box[0]) * scale))
    height = max(1, round((box[3] - box[1]) * scale))
    resized = crop.resize((width, height), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    cx = (box[0] + box[2]) / 2.0
    x = round(cx - width / 2.0)
    y = round(box[3] - height)
    out.alpha_composite(resized, (x, y))
    return out


def scale_bottom_xy(frame: Image.Image, scale_x: float, scale_y: float) -> Image.Image:
    box = alpha_bbox(frame)
    crop = frame.crop(box)
    width = max(1, round((box[2] - box[0]) * scale_x))
    height = max(1, round((box[3] - box[1]) * scale_y))
    resized = crop.resize((width, height), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    cx = (box[0] + box[2]) / 2.0
    x = round(cx - width / 2.0)
    y = round(box[3] - height)
    out.alpha_composite(resized, (x, y))
    return out


def boost_alpha(frame: Image.Image, gamma: float = 0.65) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    alpha = data[:, :, 3].astype(np.float32) / 255.0
    data[:, :, 3] = np.where(alpha > 0, np.power(alpha, gamma) * 255.0, 0).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def remove_small_bottom_fragments(frame: Image.Image, *, y_start: int = 212, max_area: int = 500) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[y_start:, :, 3] = 0
    return Image.fromarray(data, "RGBA")


def soften_lower_sand(base: Image.Image, sand_source: Image.Image) -> Image.Image:
    sand = np.asarray(sand_source.convert("RGBA")).copy()
    alpha = sand[:, :, 3].astype(np.float32)
    alpha[:168, :] = 0
    alpha[168:, :] *= 0.34
    sand[:, :, 3] = alpha.astype(np.uint8)
    out = base.copy()
    out.alpha_composite(Image.fromarray(sand, "RGBA"))
    return out


def main() -> None:
    backup("G24")
    hurt = frames("G24", "hurt", backup("G24"))
    hurt[2] = scale_bottom(hurt[1], 0.96)
    hurt[3] = hurt[0].copy()
    write("G24", "hurt", hurt)
    spawn = frames("G24", "spawn", backup("G24"))
    spawn[2] = soften_lower_sand(spawn[3], spawn[2])
    write("G24", "spawn", spawn)

    backup("G28")
    walk = frames("G28", "walk", backup("G28"))
    walk[1] = scale_bottom_xy(walk[1], 1.10, 1.23)
    walk[2] = scale_bottom_xy(walk[2], 1.15, 1.35)
    walk[3] = walk[0].copy()
    write("G28", "walk", walk)
    attack = frames("G28", "attack_slash", backup("G28"))
    attack[2] = boost_alpha(attack[2], 0.62)
    write("G28", "attack_slash", attack)

    backup("G30")
    for motion, scale in (("land", 0.94), ("death", 0.90), ("spawn", 0.90)):
        write("G30", motion, [scale_bottom(frame, scale) for frame in frames("G30", motion, backup("G30"))])

    backup("G32")
    attack32 = [remove_small_bottom_fragments(frame) for frame in frames("G32", "attack_mace_smash", backup("G32"))]
    write("G32", "attack_mace_smash", attack32)


if __name__ == "__main__":
    main()
