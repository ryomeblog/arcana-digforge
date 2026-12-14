"""Repair the remaining semantic visibility issues in common boss/spawn/heal FX."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FX = ROOT / "assets" / "images" / "fx"
CELL = 256
FRAMES = 4


def load_horizontal(path: Path) -> list[Image.Image]:
    sheet = Image.open(path).convert("RGBA")
    return [sheet.crop((index * CELL, 0, (index + 1) * CELL, CELL)) for index in range(FRAMES)]


def save_horizontal(frames: list[Image.Image], path: Path) -> None:
    sheet = Image.new("RGBA", (CELL * FRAMES, CELL), (0, 0, 0, 0))
    for index, frame in enumerate(frames):
        sheet.alpha_composite(frame, (index * CELL, 0))
    sheet.save(path)


def blur_glow(alpha: np.ndarray, radius: int, color: tuple[int, int, int], strength: float) -> np.ndarray:
    blurred = cv2.GaussianBlur(alpha.astype(np.float32) / 255.0, (0, 0), radius)
    out = np.zeros((*alpha.shape, 4), dtype=np.uint8)
    out[:, :, 0] = color[0]
    out[:, :, 1] = color[1]
    out[:, :, 2] = color[2]
    out[:, :, 3] = np.clip(blurred * 255.0 * strength, 0, 255).astype(np.uint8)
    return out


def composite_np(base: np.ndarray, overlay: np.ndarray) -> np.ndarray:
    base_im = Image.fromarray(base, "RGBA")
    over_im = Image.fromarray(overlay, "RGBA")
    base_im.alpha_composite(over_im)
    return np.asarray(base_im)


def brighten_boss_aura() -> None:
    frames = []
    for frame in load_horizontal(FX / "boss_aura_sheet.png"):
        data = np.asarray(frame.convert("RGBA")).astype(np.float32)
        red = data[:, :, 0]
        alpha = data[:, :, 3]
        data[:, :, 0] = np.clip(92.0 + red * 1.25, 0, 255)
        data[:, :, 1] = np.clip(8.0 + red * 0.22, 0, 255)
        data[:, :, 2] = np.clip(28.0 + red * 0.52, 0, 255)
        data[:, :, 3] = np.clip(alpha * 1.16, 0, 255)
        core = data.astype(np.uint8)
        glow = blur_glow(core[:, :, 3], 5, (255, 32, 105), 0.42)
        wide = blur_glow(core[:, :, 3], 13, (150, 20, 190), 0.18)
        merged = Image.fromarray(wide, "RGBA")
        merged.alpha_composite(Image.fromarray(glow, "RGBA"))
        merged.alpha_composite(Image.fromarray(core, "RGBA"))
        frames.append(merged)
    save_horizontal(frames, FX / "boss_aura_sheet.png")


def recolor_revive_to_spawn() -> None:
    frames = []
    for frame in load_horizontal(FX / "revive_sheet.png"):
        data = np.asarray(frame.convert("RGBA"))
        alpha = data[:, :, 3]
        hsv = cv2.cvtColor(data[:, :, :3], cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[:, :, 0] = (hsv[:, :, 0] + 72.0) % 180.0
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.45 + 18.0, 0, 255)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.05, 0, 255)
        rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        out = np.dstack([rgb, np.clip(alpha.astype(np.float32) * 1.22, 0, 255).astype(np.uint8)])
        glow = blur_glow(out[:, :, 3], 7, (70, 220, 255), 0.24)
        merged = Image.fromarray(glow, "RGBA")
        merged.alpha_composite(Image.fromarray(out.astype(np.uint8), "RGBA"))
        frames.append(merged)
    save_horizontal(frames, FX / "spawn_sheet.png")


def repair_heal_terminal() -> None:
    frames = load_horizontal(FX / "heal_sheet.png")
    data = np.asarray(frames[-1].convert("RGBA")).copy()
    hsv = cv2.cvtColor(data[:, :, :3], cv2.COLOR_RGB2HSV)
    blue = (data[:, :, 3] > 0) & (hsv[:, :, 0] >= 82)
    hsv[blue, 0] = 64
    hsv[blue, 1] = np.clip(hsv[blue, 1].astype(np.int16) + 35, 0, 255).astype(np.uint8)
    data[:, :, :3] = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    frames[-1] = Image.fromarray(data, "RGBA")
    save_horizontal(frames, FX / "heal_sheet.png")


def main() -> None:
    brighten_boss_aura()
    recolor_revive_to_spawn()
    repair_heal_terminal()


if __name__ == "__main__":
    main()
