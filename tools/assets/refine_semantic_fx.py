"""DF-FX-03 対象シートを raw keyframe から再構築し、意味が読み取れるよう仕上げる。"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
import comfy_common_fx as common_fx  # noqa: E402
from build_assets import write_sheet  # noqa: E402

OUT = ROOT / "assets/images/fx"
CELL = 256


def load_frames(path: Path) -> list[Image.Image]:
    sheet = Image.open(path).convert("RGBA")
    return [sheet.crop((index * CELL, 0, (index + 1) * CELL, CELL)) for index in range(sheet.width // CELL)]


def save_frames(key: str, frames: list[Image.Image]) -> Path:
    output = OUT / f"{key}_sheet.png"
    write_sheet(output, (CELL, CELL), {"default": {"frames": frames, "fps": 12}})
    return output


def detail_carve(frame: Image.Image, detail_gain: float, base_gain: float, alpha_gain: float = 1.0) -> Image.Image:
    rgba = np.asarray(frame).astype(np.float32) / 255.0
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3]
    value = rgb.max(axis=2)
    blurred = np.asarray(frame.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255.0
    detail = np.abs(value - blurred[:, :, :3].max(axis=2))
    keep = np.clip(detail * detail_gain + value * base_gain, 0.0, 1.0)
    rgba[:, :, 3] = np.clip(alpha * keep * alpha_gain, 0.0, 1.0)
    return Image.fromarray((rgba * 255.0).astype(np.uint8), "RGBA")


def recolor(frame: Image.Image, red: float, green: float, blue: float, detail_blue: float = 0.0) -> Image.Image:
    rgba = np.asarray(frame).astype(np.float32) / 255.0
    rgb = rgba[:, :, :3]
    value = rgb.max(axis=2)
    blurred = np.asarray(frame.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255.0
    detail = np.abs(value - blurred[:, :, :3].max(axis=2))
    rgba[:, :, 0] = np.clip(value * red + detail * detail_blue * 0.25, 0.0, 1.0)
    rgba[:, :, 1] = np.clip(value * green + detail * detail_blue * 0.65, 0.0, 1.0)
    rgba[:, :, 2] = np.clip(value * blue + detail * detail_blue, 0.0, 1.0)
    return Image.fromarray((rgba * 255.0).astype(np.uint8), "RGBA")


def scaled_overlay() -> tuple[Image.Image, ImageDraw.ImageDraw, int]:
    scale = 3
    overlay = Image.new("RGBA", (CELL * scale, CELL * scale), (0, 0, 0, 0))
    return overlay, ImageDraw.Draw(overlay), scale


def finish_overlay(base: Image.Image, overlay: Image.Image, scale: int) -> Image.Image:
    overlay = overlay.filter(ImageFilter.GaussianBlur(0.55 * scale)).resize((CELL, CELL), Image.Resampling.LANCZOS)
    result = base.copy()
    result.alpha_composite(overlay)
    return result


def hourglass_overlay(frame_index: int) -> Image.Image:
    overlay, draw, scale = scaled_overlay()
    cx = CELL * scale // 2
    cy = CELL * scale // 2
    width = 54 * scale
    height = 112 * scale
    x0 = cx - width // 2
    x1 = cx + width // 2
    y0 = cy - height // 2
    y1 = cy + height // 2
    bright = (225, 255, 255, 210)
    glow = (85, 220, 255, 85)
    soft = (105, 235, 255, 145)
    for line_width, color in [(13, glow), (6, soft), (2, bright)]:
        draw.line([(x0 - 8 * scale, y0), (x1 + 8 * scale, y0)], fill=color, width=line_width * scale // 2)
        draw.line([(x0 - 8 * scale, y1), (x1 + 8 * scale, y1)], fill=color, width=line_width * scale // 2)
        draw.line([(x0, y0), (cx, cy - 8 * scale)], fill=color, width=line_width * scale // 2)
        draw.line([(x1, y0), (cx, cy - 8 * scale)], fill=color, width=line_width * scale // 2)
        draw.line([(x0, y1), (cx, cy + 8 * scale)], fill=color, width=line_width * scale // 2)
        draw.line([(x1, y1), (cx, cy + 8 * scale)], fill=color, width=line_width * scale // 2)
    progress = frame_index / 3.0
    upper_half = (18 - 11 * progress) * scale
    lower_height = (9 + 18 * progress) * scale
    sand = (145, 245, 255, 220)
    sand_hi = (240, 255, 255, 230)
    if upper_half > 2 * scale:
        draw.polygon([(cx - upper_half, y0 + 15 * scale), (cx + upper_half, y0 + 15 * scale), (cx, cy - 13 * scale)], fill=sand)
    stream_alpha = int(180 + 50 * (1.0 if frame_index in [1, 2] else 0.4))
    draw.line([(cx, cy - 7 * scale), (cx, cy + 27 * scale)], fill=(230, 255, 255, stream_alpha), width=max(2, 2 * scale))
    draw.polygon([(cx - lower_height, y1 - 7 * scale), (cx + lower_height, y1 - 7 * scale), (cx, y1 - 7 * scale - lower_height)], fill=sand_hi)
    return overlay


def refine_slow_frame(frame: Image.Image, frame_index: int) -> Image.Image:
    carved = detail_carve(frame, detail_gain=6.0, base_gain=0.06, alpha_gain=0.95)
    carved = recolor(carved, red=0.12, green=0.68, blue=1.0, detail_blue=2.0)
    overlay, _draw, scale = scaled_overlay()
    overlay.alpha_composite(hourglass_overlay(frame_index))
    return finish_overlay(carved, overlay, scale)


def soft_beam_overlay(frame_index: int, scale: int) -> Image.Image:
    size = CELL * scale
    yy, xx = np.indices((size, size), dtype=np.float32)
    x = xx / scale
    y = yy / scale
    sway = [-3.0, 2.0, 3.0, -1.0][frame_index]
    center = 128.0 + sway * (y - 70.0) / 130.0
    half_width = 24.0 + 13.0 * clamp01((y - 58.0) / 150.0)
    horizontal = np.exp(-((x - center) / half_width) ** 2 * 2.1)
    vertical = smoothstep(48.0, 78.0, y) * (1.0 - smoothstep(196.0, 224.0, y))
    strength = [0.45, 0.78, 0.62, 0.34][frame_index]
    alpha = np.clip(horizontal * vertical * strength, 0.0, 1.0)
    rgba = np.zeros((size, size, 4), dtype=np.float32)
    core = horizontal ** 1.8
    rgba[:, :, 0] = 1.0
    rgba[:, :, 1] = np.clip(0.55 + 0.42 * core, 0.0, 1.0)
    rgba[:, :, 2] = np.clip(0.16 + 0.62 * core, 0.0, 1.0)
    rgba[:, :, 3] = alpha
    return Image.fromarray((rgba * 255.0).astype(np.uint8), "RGBA")


def clamp01(value: np.ndarray) -> np.ndarray:
    return np.clip(value, 0.0, 1.0)


def smoothstep(edge0: float, edge1: float, value: np.ndarray) -> np.ndarray:
    t = clamp01((value - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def portal_overlay(frame_index: int) -> Image.Image:
    overlay, draw, scale = scaled_overlay()
    overlay.alpha_composite(soft_beam_overlay(frame_index, scale))
    cx = CELL * scale // 2
    base_y = 205 * scale
    pulse = [1.0, 0.88, 1.06, 0.94][frame_index]
    width = int(150 * scale * pulse)
    height = int(38 * scale * pulse)
    for line_width, color in [(8, (255, 120, 20, 55)), (4, (255, 190, 55, 125)), (2, (255, 246, 180, 225))]:
        box = [cx - width // 2, base_y - height // 2, cx + width // 2, base_y + height // 2]
        draw.ellipse(box, outline=color, width=max(2, line_width * scale))
    rng_positions = [(-49, 144, -6), (-21, 105, 5), (18, 126, -4), (48, 92, 7), (5, 74, 3)]
    for index, (xoff, y, drift) in enumerate(rng_positions):
        yy = (y - frame_index * 17 + index * 9) * scale
        xx = (128 + xoff + drift * frame_index) * scale
        radius = (2 + index % 2) * scale
        draw.ellipse([xx - radius, yy - radius, xx + radius, yy + radius], fill=(255, 220, 90, 190))
        draw.ellipse([xx - radius // 2, yy - radius // 2, xx + radius // 2, yy + radius // 2], fill=(255, 255, 220, 230))
    return overlay


def refine_spawn_frame(frame: Image.Image, frame_index: int) -> Image.Image:
    carved = detail_carve(frame, detail_gain=4.5, base_gain=0.30, alpha_gain=0.95)
    overlay, _draw, scale = scaled_overlay()
    overlay.alpha_composite(portal_overlay(frame_index))
    return finish_overlay(carved, overlay, scale)


def tint(frame: Image.Image, red: float, green: float, blue: float) -> Image.Image:
    rgba = np.asarray(frame).astype(np.float32) / 255.0
    rgba[:, :, 0] = np.clip(rgba[:, :, 0] * red, 0.0, 1.0)
    rgba[:, :, 1] = np.clip(rgba[:, :, 1] * green, 0.0, 1.0)
    rgba[:, :, 2] = np.clip(rgba[:, :, 2] * blue, 0.0, 1.0)
    return Image.fromarray((rgba * 255.0).astype(np.uint8), "RGBA")


def ore_chunks_overlay(frame: Image.Image, frame_index: int) -> Image.Image:
    overlay = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    progress = frame_index / 3.0
    specs = [
        ("O01", -112.0, 24.0, -35.0),
        ("O02", -38.0, 20.0, 25.0),
        ("O03", 18.0, 22.0, 70.0),
        ("O04", 78.0, 19.0, -60.0),
        ("O05", 158.0, 21.0, 45.0),
    ]
    fade = [1.0, 1.0, 0.92, 0.58][frame_index]
    for index, (ore_id, angle, size, spin) in enumerate(specs):
        icon = Image.open(ROOT / "assets/images/items/ores" / f"{ore_id}.png").convert("RGBA")
        distance = 18.0 + 48.0 * progress + index * 2.0
        radians = np.deg2rad(angle)
        x = 128.0 + np.cos(radians) * distance
        y = 132.0 + np.sin(radians) * distance * 0.72 - 18.0 * progress
        side = int(size * (0.88 + 0.12 * progress))
        icon = icon.resize((side, side), Image.Resampling.LANCZOS).rotate(spin + progress * 95.0, expand=True, resample=Image.Resampling.BICUBIC)
        alpha = icon.getchannel("A").point(lambda value: int(value * fade))
        icon.putalpha(alpha)
        overlay.alpha_composite(icon, (int(x - icon.width / 2), int(y - icon.height / 2)))
    result = frame.copy()
    result.alpha_composite(overlay)
    return result


def refine_ore_pop_frame(frame: Image.Image, frame_index: int) -> Image.Image:
    carved = detail_carve(frame, detail_gain=3.5, base_gain=0.45, alpha_gain=0.92)
    carved = tint(carved, red=1.0, green=0.82, blue=0.43)
    return ore_chunks_overlay(carved, frame_index)


def rebuild_and_refine(key: str) -> Path:
    common_fx.bake(key)
    frames = load_frames(OUT / f"{key}_sheet.png")
    if key == "slow":
        frames = [refine_slow_frame(frame, index) for index, frame in enumerate(frames)]
    elif key == "spawn":
        frames = [refine_spawn_frame(frame, index) for index, frame in enumerate(frames)]
    elif key == "ore_pop":
        frames = [refine_ore_pop_frame(frame, index) for index, frame in enumerate(frames)]
    else:
        raise KeyError(f"unsupported semantic refinement: {key}")
    return save_frames(key, frames)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("effects", nargs="+")
    args = parser.parse_args()
    for key in args.effects:
        print(rebuild_and_refine(key), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
