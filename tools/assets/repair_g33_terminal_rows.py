"""Rebuild G33 death/spawn as intact automaton power-down and power-on rows."""
from pathlib import Path
import shutil

import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, alpha_bbox, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G33"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G33_backup_pre_terminal_rows"


def frames(name: str, source: Path | None = None) -> list[Image.Image]:
    return split_motion_sheet((source or WORK) / f"{name}_sheet.png", 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def recolor(frame: Image.Image, brightness: float = 1.0, saturation: float = 1.0) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    rgb = data[:, :, :3].astype(np.float32)
    gray = rgb.mean(axis=2, keepdims=True)
    rgb = (gray + (rgb - gray) * saturation) * brightness
    data[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def rotate_about_foot(frame: Image.Image, angle: float, *, ground_y: int = 230, max_width: int = 232, max_height: int = 224) -> Image.Image:
    # 回転でセル端欠けを作らないよう、広いキャンバスで回してから収め直す。
    pad = 80
    wide = Image.new("RGBA", (frame.width + pad * 2, frame.height + pad * 2), (0, 0, 0, 0))
    wide.alpha_composite(frame, (pad, pad))
    pivot = (105 + pad, 218 + pad)
    rotated = wide.rotate(angle, resample=Image.Resampling.BICUBIC, center=pivot)
    bbox = alpha_bbox(rotated)
    obj = rotated.crop(bbox)
    scale = min(1.0, max_width / obj.width, max_height / obj.height)
    if scale < 1.0:
        obj = obj.resize((round(obj.width * scale), round(obj.height * scale)), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    out.alpha_composite(obj, (frame.width // 2 - obj.width // 2, ground_y - obj.height))
    return out


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)

    idle = frames("idle", BACKUP)
    attack = frames("attack_chain_lightning", BACKUP)

    base = idle[0]
    death_mid = rotate_about_foot(recolor(base, 0.88, 0.9), 10)
    death_late = rotate_about_foot(recolor(base, 0.7, 0.72), 24)
    death_final = rotate_about_foot(recolor(base, 0.48, 0.5), 38, ground_y=232)
    write("death", [idle[1], death_mid, death_late, death_final])

    powered_off = recolor(base, 0.52, 0.45)
    power_on = recolor(base, 1.12, 1.12)
    bow = rotate_about_foot(base, 8, ground_y=228, max_width=220, max_height=220)
    write("spawn", [powered_off, power_on, bow, attack[0]])


if __name__ == "__main__":
    main()
