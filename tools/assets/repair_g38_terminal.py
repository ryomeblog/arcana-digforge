"""Repair G38's phoenix death, rebirth, and final-vanish terminal rows."""
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image, ImageEnhance

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G38"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G38_backup_pre_terminal_fix"


def frames(name: str, source: Path | None = None) -> list[Image.Image]:
    return split_motion_sheet((source or WORK) / f"{name}_sheet.png", 4)


def write(motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(UNIT)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(UNIT, motion, images, cell_size_for(design))


def ash_frame(source: Image.Image) -> Image.Image:
    data = np.asarray(source.convert("RGBA")).copy()
    height, width = data.shape[:2]
    y_coords, x_coords = np.mgrid[0:height, 0:width]
    polygon = np.array([
        (25, 244), (30, 216), (58, 198), (100, 188), (132, 168), (151, 125),
        (168, 92), (190, 105), (203, 150), (223, 190), (246, 226), (248, 244),
    ], np.int32)
    mask = np.zeros((height, width), np.uint8)
    cv2.fillPoly(mask, [polygon], 255)
    right_debris = (x_coords > 172) & (y_coords > 105) & (y_coords < 215) & (data[:, :, 3] > 0)
    mask[right_debris] = 255
    hsv = cv2.cvtColor(data[:, :, :3], cv2.COLOR_RGB2HSV)
    bright_feathers = (x_coords < 155) & (y_coords < 190) & (hsv[:, :, 1] > 135) & (hsv[:, :, 2] > 145)
    mask[bright_feathers] = 0
    alpha = (data[:, :, 3].astype(np.float32) * (mask.astype(np.float32) / 255.0)).astype(np.uint8)
    data[:, :, 3] = alpha
    obj = Image.fromarray(data, "RGBA")
    bbox = obj.getbbox()
    if bbox is None:
        raise ValueError("empty ash extraction")
    obj = obj.crop(bbox)
    scale = min(170 / obj.width, 120 / obj.height)
    obj = obj.resize((round(obj.width * scale), round(obj.height * scale)), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", source.size, (0, 0, 0, 0))
    out.alpha_composite(obj, (source.width // 2 - obj.width // 2, 240 - obj.height))
    return out


def remove_primary(frame: Image.Image, *, min_area: int = 8) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    alpha = data[:, :, 3]
    mask = (alpha > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if count <= 2:
        return frame.copy()
    primary = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    keep = np.zeros_like(mask)
    for label in range(1, count):
        if label != primary and stats[label, cv2.CC_STAT_AREA] >= min_area:
            keep[labels == label] = 1
    data[:, :, 3] = (alpha * keep).astype(np.uint8)
    obj = Image.fromarray(data, "RGBA")
    arr = np.asarray(obj)
    ys, xs = np.where(arr[:, :, 3] > 0)
    if len(xs) == 0:
        raise ValueError("empty feather extraction")
    dx = frame.width / 2 - float(xs.mean())
    dy = 110 - float(ys.mean())
    return obj.transform(obj.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def crossfade_frames(a: Image.Image, b: Image.Image, alpha: float) -> Image.Image:
    return Image.blend(a.convert("RGBA"), b.convert("RGBA"), alpha)


def brighten(frame: Image.Image, factor: float) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    rgb = data[:, :, :3].astype(np.float32) * factor
    data[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def main() -> None:
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
            shutil.copy2(path, BACKUP / path.name)

    idle = frames("idle_hover", BACKUP)
    death_src = frames("death_to_ashes", BACKUP)
    rebirth_src = frames("rebirth", BACKUP)
    final_src = frames("death_final", BACKUP)

    ash = ash_frame(death_src[1])
    ash_pulse = brighten(ash, 1.22)
    transition = crossfade_frames(death_src[1], ash, 0.58)
    write("death_to_ashes", [death_src[0], death_src[1], transition, ash])

    write("rebirth", [ash_pulse, rebirth_src[2], rebirth_src[3], idle[0]])

    feathers = remove_primary(final_src[3])
    write("death_final", [final_src[0], final_src[2], final_src[3], feathers])


if __name__ == "__main__":
    main()
