"""DF-FX-05 targeted surgical repairs for ultimate-scale FX readability.

The generated keyframes already have the right broad staging.  This script keeps that
staging and strengthens the parts that disappear at battle zoom: prism color bands,
the void-breath core, clock gold contrast/final dissolve, meteor heads, and siege
afterglow.  It intentionally edits only the five DF-FX-05 sheets.
"""
from __future__ import annotations

import colorsys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FX = ROOT / "assets" / "images" / "fx"
CELL = 256


def load_frames(path: Path) -> list[Image.Image]:
    sheet = Image.open(path).convert("RGBA")
    return [sheet.crop((index * CELL, 0, (index + 1) * CELL, CELL)) for index in range(sheet.width // CELL)]


def save_frames(path: Path, frames: list[Image.Image]) -> None:
    sheet = Image.new("RGBA", (CELL * len(frames), CELL), (0, 0, 0, 0))
    for index, frame in enumerate(frames):
        sheet.alpha_composite(frame, (index * CELL, 0))
    sheet.save(path)


def rgba(frame: Image.Image) -> np.ndarray:
    return np.asarray(frame.convert("RGBA")).astype(np.float32)


def to_image(data: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(data, 0, 255).astype(np.uint8), "RGBA")


def composite_np(base: np.ndarray, overlay: np.ndarray) -> np.ndarray:
    base_im = to_image(base)
    over_im = to_image(overlay)
    base_im.alpha_composite(over_im)
    return np.asarray(base_im).astype(np.float32)


def boost_alpha(data: np.ndarray, power: float, gain: float) -> np.ndarray:
    out = data.copy()
    alpha = out[:, :, 3] / 255.0
    out[:, :, 3] = np.clip((alpha**power) * gain * 255.0, 0, 255)
    return out


def rainbow_color(t: float) -> np.ndarray:
    colors = np.array([
        [255, 32, 48],
        [255, 126, 0],
        [255, 218, 0],
        [30, 220, 82],
        [0, 132, 255],
        [164, 55, 255],
    ], dtype=np.float32)
    pos = np.clip(t, 0.0, 1.0) * (len(colors) - 1)
    index = min(int(pos), len(colors) - 2)
    frac = pos - index
    return colors[index] * (1.0 - frac) + colors[index + 1] * frac


def repair_prism_frame(frame: Image.Image) -> Image.Image:
    data = rgba(frame)
    alpha = data[:, :, 3]
    ys, xs = np.where(alpha > 12)
    if len(xs) == 0:
        return frame
    cy = float(np.average(ys, weights=np.maximum(alpha[ys, xs], 1.0)))
    yy, _xx = np.indices(alpha.shape, dtype=np.float32)
    # 帯が読める幅を芯周辺に限定し、外側の薄い霧は色相だけ残す。
    rel = (yy - cy) / 27.0
    active = (alpha > 20) & (np.abs(rel) < 1.45)
    rgb = data[:, :, :3]
    luminance = rgb.max(axis=2) / 255.0
    for y in range(CELL):
        row = active[y]
        if not np.any(row):
            continue
        t = (rel[y, row] + 1.0) * 0.5
        cols = np.array([rainbow_color(float(v)) for v in t], dtype=np.float32)
        intensity = 0.48 + 0.68 * luminance[y, row, None]
        band = cols * intensity
        core = np.abs(rel[y, row]) < 0.20
        blend = np.where(core, 0.28, 0.82)[:, None]
        rgb[y, row] = rgb[y, row] * (1.0 - blend) + band * blend
        # 白芯は残しつつ、縁の色帯が潰れないよう僅かに暖色へ寄せる
        rgb[y, row][core] = rgb[y, row][core] * 0.72 + np.array([255.0, 246.0, 214.0]) * 0.28
    data[:, :, :3] = np.clip(rgb, 0, 255)
    data = boost_alpha(data, 0.86, 1.10)
    return to_image(data)


def repair_prism() -> None:
    path = FX / "golems" / "G35_prism_beam_sheet.png"
    save_frames(path, [repair_prism_frame(frame) for frame in load_frames(path)])


def column_centers(alpha: np.ndarray) -> np.ndarray:
    centers = np.full(CELL, 128.0, dtype=np.float32)
    yy = np.arange(CELL, dtype=np.float32)[:, None]
    weights = np.clip(alpha - 20.0, 0.0, 255.0)
    totals = weights.sum(axis=0)
    valid = totals > 100.0
    centers[valid] = (weights * yy).sum(axis=0)[valid] / totals[valid]
    # 欠けた列は近傍の中心線へ滑らかに寄せる
    valid_x = np.where(valid)[0]
    if len(valid_x):
        centers = np.interp(np.arange(CELL), valid_x, centers[valid_x]).astype(np.float32)
    kernel = np.ones(17, dtype=np.float32) / 17.0
    return np.convolve(np.pad(centers, 8, mode="edge"), kernel, mode="valid")


def repair_void_frame(frame: Image.Image, frame_index: int) -> Image.Image:
    data = rgba(frame)
    alpha = data[:, :, 3]
    if alpha.max() <= 0:
        return frame
    yy, xx = np.indices(alpha.shape, dtype=np.float32)
    centers = column_centers(alpha)
    center_at = centers[xx.astype(np.int32)]
    rel = (yy - center_at) / 36.0
    core = np.exp(-((rel * 1.65) ** 2))
    rgb = data[:, :, :3]
    luminance = rgb.max(axis=2) / 255.0
    deep = np.array([10.0, 24.0, 155.0])
    violet = np.array([92.0, 22.0, 230.0])
    hot = np.array([228.0, 72.0, 255.0])
    base = deep[None, None, :] * (1.0 - luminance[:, :, None] * 0.45) + violet[None, None, :] * (0.35 + luminance[:, :, None] * 0.65)
    recolored = base * (1.0 - core[:, :, None] * 0.72) + hot[None, None, :] * (core[:, :, None] * 0.72)
    blend = np.clip(alpha / 190.0, 0.0, 1.0)[:, :, None] * 0.72
    data[:, :, :3] = rgb * (1.0 - blend) + recolored * blend

    # 流れの筋を残し、塊に見える均質さだけを壊す。芯は削らない。
    filament = 0.88 + 0.12 * np.sin(xx * 0.19 + yy * 0.43 + frame_index * 1.9)
    outer = np.clip((np.abs(rel) - 0.42) / 0.7, 0.0, 1.0)
    data[:, :, 3] *= (1.0 - outer * 0.28) + outer * 0.28 * filament
    data = boost_alpha(data, 0.88, 1.13)

    # 既存形状の中に沿った明るい芯線を足し、通常ズームでも流れの方向が読めるようにする。
    alpha = data[:, :, 3]
    centers = column_centers(alpha)
    overlay = np.zeros_like(data)
    for x in range(CELL):
        if alpha[:, x].max() < 30.0:
            continue
        y0 = int(round(centers[x] + np.sin(x * 0.075 + frame_index * 0.8) * 2.6))
        width = 2 if x < 210 else 1
        for dy in range(-width, width + 1):
            y = y0 + dy
            if 0 <= y < CELL and alpha[y, x] > 8.0:
                strength = 1.0 - abs(dy) / (width + 1.0)
                overlay[y, x, :3] = np.array([255.0, 150.0, 255.0]) * strength + np.array([70.0, 230.0, 255.0]) * (1.0 - strength)
                overlay[y, x, 3] = max(overlay[y, x, 3], 170.0 * strength)
    data = composite_np(data, overlay)
    return to_image(data)


def repair_void() -> None:
    path = FX / "enemies" / "E27_void_breath_sheet.png"
    save_frames(path, [repair_void_frame(frame, index) for index, frame in enumerate(load_frames(path))])


def rgb_to_hsv_array(rgb: np.ndarray) -> np.ndarray:
    flat = rgb.reshape(-1, 3) / 255.0
    converted = np.array([colorsys.rgb_to_hsv(*pixel) for pixel in flat], dtype=np.float32)
    return converted.reshape(rgb.shape)


def hsv_to_rgb_array(hsv: np.ndarray) -> np.ndarray:
    flat = hsv.reshape(-1, 3)
    converted = np.array([colorsys.hsv_to_rgb(*pixel) for pixel in flat], dtype=np.float32) * 255.0
    return converted.reshape((*hsv.shape[:2], 3))


def enrich_clock_frame(frame: Image.Image) -> Image.Image:
    data = rgba(frame)
    alpha = data[:, :, 3]
    rgb = data[:, :, :3]
    hsv = rgb_to_hsv_array(rgb)
    visible = alpha > 10
    # 白く潰れた盤面を金色へ戻し、針・縁・背景の分離を強める。
    hsv[:, :, 1] = np.where(visible, np.clip(hsv[:, :, 1] * 1.85 + 0.10, 0.0, 1.0), hsv[:, :, 1])
    high_key = visible & (hsv[:, :, 2] > 0.78) & (hsv[:, :, 1] < 0.45)
    hsv[:, :, 0] = np.where(high_key, 0.105, hsv[:, :, 0])
    hsv[:, :, 1] = np.where(high_key, 0.58, hsv[:, :, 1])
    hsv[:, :, 2] = np.where(high_key, hsv[:, :, 2] * 0.91, hsv[:, :, 2])
    data[:, :, :3] = hsv_to_rgb_array(hsv)
    # 輪郭が背景へ溶けないよう、透明部を残して彩度差を強める。
    mean = data[:, :, :3].mean(axis=2, keepdims=True)
    data[:, :, :3] = np.clip(mean + (data[:, :, :3] - mean) * 1.16, 0, 255)
    return to_image(data)


def repair_clock() -> None:
    path = FX / "golems" / "G44_giant_clock_face_sheet.png"
    frames = [enrich_clock_frame(frame) for frame in load_frames(path)]
    if len(frames) >= 6:
        # f6 がほぼ空なのを、輪郭が薄く残る終端へ直す。f5 の複製ではなく低alphaの残像。
        remnant = rgba(frames[4]).copy()
        remnant[:, :, 3] *= 0.30
        remnant[:, :, :3] = remnant[:, :, :3] * 0.72 + np.array([255.0, 205.0, 105.0]) * 0.28
        current = rgba(frames[5])
        frames[5] = to_image(composite_np(remnant, current))
    save_frames(path, frames)


def draw_meteor_overlay(frame: Image.Image, frame_index: int) -> Image.Image:
    overlay = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    if frame_index == 0:
        streaks = [(129, 30, 128, 112, 6)]
    elif frame_index == 1:
        streaks = [(115, 40, 130, 165, 6), (139, 36, 149, 142, 5), (154, 82, 132, 205, 5)]
    else:
        streaks = []
    for x0, y0, x1, y1, width in streaks:
        draw.line([(x0, y0), (x1, y1)], fill=(20, 255, 120, 95), width=width * 3)
        draw.line([(x0, y0), (x1, y1)], fill=(70, 255, 150, 170), width=width)
        draw.line([(x0 + 1, y0 + 3), (x1 + 1, y1 - 3)], fill=(220, 255, 225, 225), width=max(2, width // 2))
        draw.ellipse((x1 - width, y1 - width, x1 + width, y1 + width), fill=(210, 255, 170, 240))
        draw.ellipse((x1 - width // 2, y1 - width // 2, x1 + width // 2, y1 + width // 2), fill=(255, 255, 235, 250))
    if streaks:
        blurred = overlay.filter(ImageFilter.GaussianBlur(2.2))
        result = frame.copy()
        result.alpha_composite(blurred)
        result.alpha_composite(overlay)
        return result
    return frame


def repair_meteor() -> None:
    path = FX / "enemies" / "E09_soul_meteor_sheet.png"
    frames = []
    for index, frame in enumerate(load_frames(path)):
        data = rgba(frame)
        rgb = data[:, :, :3]
        mask = data[:, :, 3] > 12
        rgb[:, :, 0] = np.where(mask, rgb[:, :, 0] * 0.72 + 20.0, rgb[:, :, 0])
        rgb[:, :, 1] = np.where(mask, np.clip(rgb[:, :, 1] * 1.18 + 22.0, 0, 255), rgb[:, :, 1])
        rgb[:, :, 2] = np.where(mask, np.clip(rgb[:, :, 2] * 1.08 + 16.0, 0, 255), rgb[:, :, 2])
        data[:, :, :3] = rgb
        data = boost_alpha(data, 0.88, 1.10 if index < 4 else 1.35)
        frames.append(draw_meteor_overlay(to_image(data), index))
    save_frames(path, frames)


def lower_remnant(source: Image.Image, alpha_scale: float, blur: float) -> np.ndarray:
    data = rgba(source).copy()
    yy = np.arange(CELL, dtype=np.float32)[:, None]
    lower = np.clip((yy - 82.0) / 50.0, 0.0, 1.0)
    data[:, :, 3] *= lower * alpha_scale
    data[:, :, 0] = np.clip(data[:, :, 0] * 0.82 + 28.0, 0, 255)
    data[:, :, 1] = np.clip(data[:, :, 1] * 0.52 + 12.0, 0, 255)
    data[:, :, 2] = np.clip(data[:, :, 2] * 0.35 + 4.0, 0, 255)
    im = to_image(data).filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(np.float32)


def add_embers(frame: Image.Image, seed_offset: int, count: int, alpha: int) -> Image.Image:
    overlay = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for index in range(count):
        x = int((73 + index * 37 + seed_offset * 19) % 124 + 66)
        y = int((88 + index * 23 + seed_offset * 31) % 92 + 68)
        radius = 1 + (index + seed_offset) % 2
        color = (255, 122 + (index % 3) * 35, 22, alpha)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)
        draw.point((x, y), fill=(255, 238, 160, min(255, alpha + 45)))
    result = frame.copy()
    result.alpha_composite(overlay)
    return result


def repair_siege() -> None:
    path = FX / "golems" / "G47_siege_impact_explosion_sheet.png"
    frames = load_frames(path)
    if len(frames) >= 6:
        for index, alpha_scale, blur in [(4, 0.28, 2.4), (5, 0.17, 3.2)]:
            base = rgba(frames[index])
            remnant = lower_remnant(frames[3], alpha_scale, blur)
            merged = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
            merged.alpha_composite(to_image(remnant))
            merged.alpha_composite(to_image(boost_alpha(base, 0.72, 1.35)))
            frames[index] = add_embers(merged, index, 12 if index == 4 else 8, 150 if index == 4 else 105)
    save_frames(path, frames)


def main() -> None:
    repair_prism()
    repair_void()
    repair_clock()
    repair_meteor()
    repair_siege()
    print("repaired DF-FX-05 sheets")


if __name__ == "__main__":
    main()
