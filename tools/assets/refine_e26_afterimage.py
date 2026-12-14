"""E26 blink_afterimage を raw keyframe から冪等に再構築し、分離した残光リボンへ仕上げる。"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
from build_assets import write_sheet  # noqa: E402
import comfy_enemy_fx as enemy_fx  # noqa: E402

CELL = 256
OUT = ROOT / "assets/images/fx/enemies/E26_blink_afterimage_sheet.png"
RAW = ROOT / "_work/raw"
PREFIX = "enemyv2_E26_fx_blink_afterimage"
QA = ROOT / "_work/qa"


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def composite(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    sa = src[:, :, 3:4]
    da = dst[:, :, 3:4]
    out_a = sa + da * (1.0 - sa)
    out_rgb = np.zeros_like(dst[:, :, :3])
    np.divide(
        src[:, :, :3] * sa + dst[:, :, :3] * da * (1.0 - sa),
        out_a,
        out=out_rgb,
        where=out_a > 1e-6,
    )
    return np.concatenate([out_rgb, out_a], axis=2)


def mask_to_rgba(mask: np.ndarray, color: tuple[float, float, float], gain: float = 1.0) -> np.ndarray:
    out = np.zeros((*mask.shape, 4), dtype=np.float32)
    out[:, :, 0] = color[0]
    out[:, :, 1] = color[1]
    out[:, :, 2] = color[2]
    out[:, :, 3] = np.clip(mask * gain, 0.0, 1.0)
    return out


def colored_body(mask: np.ndarray, texture: np.ndarray, frame_boost: float) -> np.ndarray:
    """Cyan body with slight horizontal/raw-texture color variation."""
    h, w = mask.shape
    xgrad = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    out = np.zeros((h, w, 4), dtype=np.float32)
    out[:, :, 0] = 0.03 + 0.10 * xgrad + 0.05 * texture
    out[:, :, 1] = 0.62 + 0.28 * texture + 0.08 * xgrad
    out[:, :, 2] = 0.95 + 0.05 * texture
    out[:, :, 3] = np.clip(mask * (0.72 + 0.30 * texture) * frame_boost, 0.0, 1.0)
    return out


def blur_mask(mask: np.ndarray, radius: float) -> np.ndarray:
    im = Image.fromarray((np.clip(mask, 0.0, 1.0) * 255.0).astype(np.uint8), "L")
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im).astype(np.float32) / 255.0


def ribbon_mask(
    yy: np.ndarray,
    xx: np.ndarray,
    *,
    x0: float,
    x1: float,
    cy: float,
    thickness: float,
    phase: float,
    amp: float,
    slope: float,
    left_taper: float,
    right_taper: float,
    segments: list[tuple[float, float]] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    length = max(1.0, x1 - x0)
    t = np.clip((xx - x0) / length, 0.0, 1.0)
    center = cy + amp * np.sin(t * np.pi * 2.15 + phase) + slope * (t - 0.5)
    variable_thickness = thickness * (0.82 + 0.24 * t)
    dist = np.abs(yy - center)
    across = smoothstep(0.0, 1.25, variable_thickness - dist + 1.25)
    longitudinal = smoothstep(0.0, left_taper, xx - x0) * (1.0 - smoothstep(x1 - right_taper, x1, xx))
    inside = ((xx >= x0) & (xx <= x1)).astype(np.float32)
    mask = across * longitudinal * inside
    if segments:
        segment_mask = np.zeros_like(mask)
        for start, end in segments:
            sx0 = x0 + length * start
            sx1 = x0 + length * end
            segment_mask += smoothstep(0.0, 4.0, xx - sx0) * (1.0 - smoothstep(sx1 - 4.0, sx1, xx))
        mask *= np.clip(segment_mask, 0.0, 1.0)
    core_dist = np.abs(yy - center)
    core = smoothstep(0.0, 0.9, variable_thickness * 0.38 - core_dist + 0.9) * longitudinal * inside
    if segments:
        core *= np.clip(segment_mask, 0.0, 1.0)
    return np.clip(mask, 0.0, 1.0), np.clip(core, 0.0, 1.0)


def raw_texture(index: int) -> np.ndarray:
    enemy = enemy_fx.load_design("E26")
    effect = enemy_fx.effect_design(enemy, "blink_afterimage")
    cleaned = enemy_fx.clean_effect_frame(RAW / f"{PREFIX}_k{index}.png", effect)
    cleaned = cleaned.resize((CELL, CELL), Image.Resampling.LANCZOS)
    rgba = np.asarray(cleaned).astype(np.float32) / 255.0
    luminance = rgba[:, :, :3].max(axis=2) * rgba[:, :, 3]
    positive = luminance[luminance > 0.02]
    scale = float(np.percentile(positive, 92)) if positive.size else 1.0
    broad = np.asarray(cleaned.getchannel("A").resize((CELL, CELL)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255.0
    detail = luminance / max(scale, 1e-5) - broad * 0.25
    return np.clip(0.52 + detail * 0.72, 0.20, 1.35)


def frame_spec(index: int) -> list[dict]:
    # Horizontal echoes are staggered so their endpoints never combine into an arrow or creature silhouette.
    common = [
        dict(x0=42, x1=188, cy=99, thickness=5.0, phase=0.2, amp=0.8, slope=-0.7, left_taper=30, right_taper=22),
        dict(x0=24, x1=218, cy=116, thickness=6.2, phase=1.5, amp=0.6, slope=0.4, left_taper=36, right_taper=19),
        dict(x0=58, x1=203, cy=133, thickness=5.6, phase=2.7, amp=0.7, slope=0.6, left_taper=28, right_taper=24),
        dict(x0=31, x1=229, cy=150, thickness=4.8, phase=3.8, amp=0.6, slope=-0.5, left_taper=26, right_taper=19),
    ]
    if index == 1:
        return [
            dict(common[0], x0=74, x1=183, thickness=4.6),
            dict(common[1], x0=57, x1=199, thickness=5.5),
            dict(common[2], x0=84, x1=211, thickness=4.9),
            dict(common[3], x0=68, x1=171, thickness=4.0),
        ]
    if index == 2:
        return [
            dict(common[0], x0=50, x1=197),
            dict(common[1], x0=31, x1=218),
            dict(common[2], x0=64, x1=226),
            dict(common[3], x0=42, x1=188),
        ]
    if index == 3:
        return [
            dict(common[0], x0=32, x1=202, thickness=5.6),
            dict(common[1], x0=18, x1=229, thickness=7.0),
            dict(common[2], x0=48, x1=238, thickness=6.0),
            dict(common[3], x0=26, x1=193, thickness=5.1),
            dict(x0=70, x1=214, cy=82, thickness=4.1, phase=2.0, amp=0.5, slope=0.4, left_taper=24, right_taper=18),
        ]
    return [
        dict(common[0], x0=55, x1=186, thickness=4.4, segments=[(0.0, 0.43), (0.54, 1.0)]),
        dict(common[1], x0=37, x1=213, thickness=5.1, segments=[(0.0, 0.34), (0.48, 0.79), (0.88, 1.0)]),
        dict(common[2], x0=80, x1=222, thickness=4.5, segments=[(0.0, 0.48), (0.63, 1.0)]),
        dict(common[3], x0=51, x1=170, thickness=3.8, segments=[(0.0, 0.58), (0.72, 1.0)]),
    ]


def render_frame(index: int) -> Image.Image:
    yy, xx = np.mgrid[0:CELL, 0:CELL].astype(np.float32)
    texture = raw_texture(index)
    result = np.zeros((CELL, CELL, 4), dtype=np.float32)
    strength = [0.68, 0.88, 1.0, 0.43][index - 1]
    for ribbon_index, spec in enumerate(frame_spec(index)):
        soft, core = ribbon_mask(yy, xx, **spec)
        # The generated keyframe supplies luminance variation; the geometry is carved into separate transparent ribbons.
        local_texture = np.clip(texture + 0.04 * np.sin(xx * 0.11 + ribbon_index * 1.7), 0.15, 1.35)
        glow = blur_mask(soft, 4.3) * local_texture
        halo = blur_mask(soft, 10.0)
        result = composite(result, mask_to_rgba(halo, (0.0, 0.34, 0.72), 0.12 * strength))
        result = composite(result, mask_to_rgba(glow, (0.0, 0.72, 1.0), 0.36 * strength))
        result = composite(result, colored_body(soft, local_texture, strength))
        result = composite(result, mask_to_rgba(core, (0.84, 1.0, 1.0), 0.70 * strength))
    return Image.fromarray((np.clip(result, 0.0, 1.0) * 255.0).astype(np.uint8), "RGBA")


def checker_contact(sheet_path: Path, output: Path) -> None:
    QA.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(sheet_path).convert("RGBA")
    bg = Image.new("RGBA", sheet.size, (0, 0, 0, 255))
    pix = bg.load()
    for y in range(sheet.height):
        for x in range(sheet.width):
            pix[x, y] = (42, 42, 52, 255) if ((x // 16) + (y // 16)) % 2 == 0 else (22, 22, 30, 255)
    bg.alpha_composite(sheet)
    bg.convert("RGB").save(output)


def main() -> None:
    frames = [render_frame(index) for index in range(1, 5)]
    write_sheet(OUT, (CELL, CELL), {"default": {"frames": frames, "fps": 12}})
    checker_contact(OUT, QA / "E26_blink_afterimage_postprocessed_checker.png")
    alpha = np.asarray(Image.open(OUT).convert("RGBA").getchannel("A"), dtype=np.uint8)
    print(OUT)
    print("occupancy", round(float((alpha >= 24).mean()), 5), "mean_alpha", round(float(alpha[alpha > 0].mean()), 2), "bbox", Image.open(OUT).convert("RGBA").getbbox())


if __name__ == "__main__":
    main()
