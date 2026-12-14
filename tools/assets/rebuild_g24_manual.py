"""G24 の重複・行またぎした生成グリッドから、使える部位だけを手動抽出して7モーションを作り直す。"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))

import comfy_unit_actions as unit  # noqa: E402

RAW = ROOT / "_work" / "raw"
CELL = 256
BASELINE = 224
CENTER_X = 128

CUSTOM_GRID = RAW / "unit_G24_multi1_custom_grid.png"
PARTIAL_GRID = RAW / "unit_G24_multi1_partial_grid.png"


def grid_cell(col: int, row: int) -> tuple[int, int, int, int]:
    return (col * CELL, row * CELL, (col + 1) * CELL, (row + 1) * CELL)


def isolate_largest(im: Image.Image) -> Image.Image:
    data = np.asarray(im.convert("RGBA")).copy()
    mask = (data[:, :, 3] > 30).astype("uint8")
    count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if count <= 2:
        return im
    best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    data[:, :, 3] = np.where(labels == best, data[:, :, 3], 0)
    return Image.fromarray(data, "RGBA")


def extract(grid: Image.Image, box: tuple[int, int, int, int], *, cut_top: int = 0, largest: bool = False, scale: float = 1.0) -> Image.Image:
    crop = grid.crop(box).convert("RGBA")
    if cut_top > 0:
        data = np.asarray(crop).copy()
        data[:cut_top, :, 3] = 0
        crop = Image.fromarray(data, "RGBA")
    if largest:
        crop = isolate_largest(crop)
    crop = unit.clean_character_alpha(crop)
    bbox = unit.alpha_bbox(crop)
    obj = crop.crop(bbox)
    if abs(scale - 1.0) > 0.001:
        obj = obj.resize((max(1, round(obj.width * scale)), max(1, round(obj.height * scale))), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    x = CENTER_X - obj.width // 2
    y = BASELINE - obj.height
    out.alpha_composite(obj, (x, y))
    return out


def rotated(frame: Image.Image, angle: float) -> Image.Image:
    return frame.rotate(angle, resample=Image.Resampling.BICUBIC, center=(CENTER_X, 178))


def erase_mouth_drips(frame: Image.Image) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[181:225, :58, 3] = 0
    return Image.fromarray(data, "RGBA")


def frames_for_motion(motion_id: str, custom: Image.Image, partial: Image.Image) -> list[Image.Image]:
    if motion_id == "idle":
        return [extract(custom, grid_cell(col, 0)) for col in range(4)]
    if motion_id == "walk":
        # 生成グリッドの歩行行は上下2段へ潰れているため、無傷な待機ポーズへ小さな横揺れを付けて歩行キーへ使う。
        base = [extract(custom, grid_cell(col, 0)) for col in range(4)]
        return [rotated(frame, angle) for frame, angle in zip(base, (-4.0, 3.5, -3.0, 4.0))]
    if motion_id == "attack_tail_slam":
        return [
            extract(custom, (0, 250, 256, 360), largest=True, scale=1.16),
            extract(custom, (768, 250, 1024, 360), largest=True, scale=1.16),
            extract(custom, (532, 356, 742, 486), cut_top=10, scale=1.16),
            extract(custom, (256, 350, 512, 480), cut_top=12, largest=True, scale=1.16),
        ]
    if motion_id == "hurt":
        return [extract(custom, grid_cell(col, 3)) for col in range(4)]
    if motion_id == "evade_sandshift":
        return [
            extract(custom, grid_cell(0, 0)),
            extract(partial, grid_cell(1, 0)),
            extract(partial, grid_cell(1, 1)),
            extract(custom, grid_cell(3, 0)),
        ]
    if motion_id == "spawn":
        return [
            extract(partial, grid_cell(3, 1)),
            extract(partial, grid_cell(1, 1)),
            extract(partial, grid_cell(2, 1)),
            extract(custom, grid_cell(3, 0)),
        ]
    if motion_id == "death":
        return [
            extract(custom, grid_cell(0, 0)),
            extract(partial, grid_cell(1, 3)),
            extract(partial, grid_cell(2, 3)),
            extract(partial, grid_cell(3, 1)),
        ]
    raise KeyError(motion_id)


def rebuild() -> list[Path]:
    design, _folder = unit.load_design("G24")
    custom = Image.open(CUSTOM_GRID).convert("RGBA")
    partial = Image.open(PARTIAL_GRID).convert("RGBA")
    outputs = []
    for motion in design.get("motions", []):
        frames = frames_for_motion(motion["id"], custom, partial)
        if motion["id"] in {"idle", "walk", "hurt"}:
            frames = [erase_mouth_drips(frame) for frame in frames]
        elif motion["id"] == "death":
            frames[0] = erase_mouth_drips(frames[0])
        elif motion["id"] == "spawn":
            frames[3] = erase_mouth_drips(frames[3])
        elif motion["id"] == "evade_sandshift":
            frames[0] = erase_mouth_drips(frames[0])
            frames[3] = erase_mouth_drips(frames[3])
        outputs.append(unit.write_unit_motion_strip("G24", motion, frames, CELL))
    return outputs


def main() -> int:
    outputs = rebuild()
    unit.combine("G24", force=True)
    print("rebuilt", len(outputs), "motions", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
