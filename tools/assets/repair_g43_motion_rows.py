"""Repair G43 spawn ordering and detached barrier artifacts after regenerating walk/attack."""
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

UNIT = "G43"
WORK = ROOT / "_work" / "unit_actions" / UNIT
BACKUP = ROOT / "_work" / "unit_actions" / "G43_backup_pre_motion_fix"


def backup() -> None:
    if BACKUP.exists():
        return
    BACKUP.mkdir(parents=True)
    for path in list(WORK.glob("*_sheet.png")) + list(WORK.glob("*_sheet.json")):
        shutil.copy2(path, BACKUP / path.name)


def remove_top_detached(frame: Image.Image) -> Image.Image:
    data = np.array(frame.convert("RGBA"))
    mask = (data[:, :, 3] >= 30).astype(np.uint8)
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, 8)
    if count <= 1:
        return frame.copy()
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    remove = np.zeros_like(mask, dtype=bool)
    for index in range(1, count):
        x, y, w, h, area = stats[index]
        if index != largest and y + h <= 46 and area >= 60:
            remove |= labels == index
    if not remove.any():
        return frame.copy()
    data[:, :, 3][remove] = 0
    data[:, :, :3][remove] = 0
    return Image.fromarray(data, "RGBA")


def match_idle_palette(frame: Image.Image, reference: Image.Image, strength: float = 0.7) -> Image.Image:
    data = np.array(frame.convert("RGBA")).copy()
    ref = np.array(reference.convert("RGBA"))
    target_mask = data[:, :, 3] > 128
    ref_mask = ref[:, :, 3] > 128
    if not target_mask.any() or not ref_mask.any():
        return frame.copy()
    for channel in range(3):
        source_values = data[:, :, channel][target_mask].astype(np.float32)
        ref_values = ref[:, :, channel][ref_mask].astype(np.float32)
        transferred = (source_values - source_values.mean()) * (ref_values.std() / max(float(source_values.std()), 1.0)) + ref_values.mean()
        data[:, :, channel][target_mask] = np.clip(source_values * (1.0 - strength) + transferred * strength, 0, 255).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def cool_silver_armor(frame: Image.Image) -> Image.Image:
    data = np.array(frame.convert("RGBA")).copy().astype(np.float32)
    rgb = data[:, :, :3]
    high = rgb.max(axis=2)
    low = rgb.min(axis=2)
    saturation = high - low
    mask = (data[:, :, 3] > 128) & (saturation < 75) & (high > 75) & (high < 235)
    if not mask.any():
        return frame.copy()
    blue = np.array([65.0, 115.0, 185.0], dtype=np.float32)
    strength = np.clip((75.0 - saturation) / 75.0, 0.0, 1.0) * 0.38
    strength *= np.clip((235.0 - high) / 120.0, 0.25, 1.0)
    for channel in range(3):
        rgb[:, :, channel][mask] = rgb[:, :, channel][mask] * (1.0 - strength[mask]) + blue[channel] * strength[mask]
    data[:, :, :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(data.astype(np.uint8), "RGBA")


def main() -> None:
    backup()
    design, _folder = load_design(UNIT)
    cell = cell_size_for(design)

    barrier_motion = next(m for m in design["motions"] if m["id"] == "giant_barrier_deploy")
    barrier = split_motion_sheet(BACKUP / "giant_barrier_deploy_sheet.png", 4)
    write_unit_motion_strip(UNIT, barrier_motion, [remove_top_detached(frame) for frame in barrier], cell)

    idle = split_motion_sheet(BACKUP / "idle_sheet.png", 4)
    for motion_id in ("walk", "attack_titan_slam"):
        motion = next(m for m in design["motions"] if m["id"] == motion_id)
        frames = split_motion_sheet(BACKUP / f"{motion_id}_sheet.png", 4)
        write_unit_motion_strip(UNIT, motion, [cool_silver_armor(match_idle_palette(frame, idle[0])) for frame in frames], cell)

    spawn = split_motion_sheet(BACKUP / "spawn_sheet.png", 4)
    spawn_motion = next(m for m in design["motions"] if m["id"] == "spawn")
    # Reassemble the titan from separated armor fragments and finish on the
    # clean idle silhouette rather than ending in a partially dismantled pose.
    write_unit_motion_strip(UNIT, spawn_motion, [spawn[3], spawn[2], spawn[0], idle[0]], cell)


if __name__ == "__main__":
    main()
