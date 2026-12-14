"""revive シートを raw keyframe から冪等に再構築し、「聖なる光の柱＋羽＋上昇する光の粒」が読み取れるよう仕上げる。

使い方: python tools/assets/refine_revive_fx.py
- common_fx.bake("revive") で生 keyframe からシートを再生成してから加工するため、
  何度実行しても同じ結果になる（加工済み出力には依存しない）。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
import comfy_common_fx as common_fx  # noqa: E402
from build_assets import write_sheet  # noqa: E402
from refine_semantic_fx import detail_carve, finish_overlay, load_frames, recolor, scaled_overlay  # noqa: E402

OUT = ROOT / "assets/images/fx"
QA = ROOT / "_work/qa"
CELL = 256


def feather_patch(length: int, width: int) -> Image.Image:
    """小さな羽根パッチ（横向き・右が先端）を描く。"""
    scale = 4
    w, h = length * scale, width * scale
    patch = Image.new("RGBA", (w + 4 * scale, h + 4 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(patch)
    cx, cy = patch.width // 2, patch.height // 2
    half_l = length * scale // 2
    half_w = width * scale // 2
    # 羽軸に沿った先細りの羽弁（2つの円弧を多角形で近似）
    steps = 24
    upper = []
    lower = []
    for i in range(steps + 1):
        t = i / steps
        x = cx - half_l + t * half_l * 2
        taper = math.sin(math.pi * min(1.0, t * 1.12)) ** 0.75
        yy = half_w * taper
        upper.append((x, cy - yy))
        lower.append((x, cy + yy))
    draw.polygon(upper + lower[::-1], fill=(255, 248, 224, 235))
    # 羽軸
    draw.line([(cx - half_l, cy), (cx + half_l - scale, cy)], fill=(232, 196, 120, 245), width=max(1, scale // 2))
    # 羽枝（少しだけ）
    for i in range(3, steps - 2, 4):
        t = i / steps
        x = cx - half_l + t * half_l * 2
        taper = math.sin(math.pi * min(1.0, t * 1.12)) ** 0.75
        yy = half_w * taper
        draw.line([(x, cy), (x + 2 * scale, cy - yy * 0.85)], fill=(240, 220, 170, 140), width=1)
        draw.line([(x, cy), (x + 2 * scale, cy + yy * 0.85)], fill=(240, 220, 170, 140), width=1)
    return patch.resize((patch.width // scale, patch.height // scale), Image.Resampling.LANCZOS)


FEATHER_LAYOUT = [
    # (x_offset, y_base, size, angle, drift_x, drift_y, angle_step)
    (-66, 92, 22, -30, 3, -9, 6),
    (-30, 150, 18, 20, -2, -12, -5),
    (8, 70, 20, -55, 2, -8, 8),
    (44, 132, 23, 35, -3, -11, -7),
    (72, 88, 16, -15, 2, -10, 5),
    (-12, 196, 15, 50, -2, -7, -6),
]

MOTE_LAYOUT = [
    # (x_offset, y_base, radius, rise)
    (-44, 208, 3, 26),
    (-8, 190, 2, 34),
    (26, 214, 3, 30),
    (56, 178, 2, 38),
    (-26, 150, 2, 30),
    (14, 128, 2, 36),
    (66, 120, 2, 28),
]


def star_glint(draw: ImageDraw.ImageDraw, x: int, y: int, radius: int, alpha: int) -> None:
    color = (255, 250, 225, alpha)
    draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=color)
    arm = radius * 3
    thin = max(1, radius // 2)
    draw.line([(x - arm, y), (x + arm, y)], fill=(255, 252, 235, int(alpha * 0.7)), width=thin)
    draw.line([(x, y - arm), (x, y + arm)], fill=(255, 252, 235, int(alpha * 0.7)), width=thin)


def revive_overlay(frame_index: int) -> Image.Image:
    overlay, draw, scale = scaled_overlay()
    cx = CELL * scale // 2
    pulse = [1.0, 0.9, 1.08, 0.95][frame_index]
    # 1) 半透明の聖なる光柱: 縦グラデーション（上下でフェード）を numpy で合成
    beam = np.zeros((CELL * scale, CELL * scale, 4), dtype=np.float32)
    half_w = 34 * scale * pulse
    xx = np.arange(CELL * scale, dtype=np.float32)
    yy = np.arange(CELL * scale, dtype=np.float32)
    grid_x, grid_y = np.meshgrid(xx, yy)
    horizontal = np.clip(1.0 - np.abs(grid_x - cx) / half_w, 0.0, 1.0) ** 1.6
    top_fade = np.clip((grid_y - 10 * scale) / (46 * scale), 0.0, 1.0)
    bottom_fade = np.clip((232 * scale - grid_y) / (52 * scale), 0.0, 1.0)
    center_y = CELL * scale / 2.0
    vertical_brightness = 1.0 - 0.30 * np.clip((grid_y - center_y) / center_y, -1.0, 1.0) * 0.5
    intensity = horizontal * top_fade * bottom_fade * vertical_brightness
    beam_alpha = intensity * (112.0 + 26.0 * (pulse - 1.0) * 4)
    beam[:, :, 0] = 255.0
    beam[:, :, 1] = 244.0
    beam[:, :, 2] = 208.0
    beam[:, :, 3] = beam_alpha
    beam_img = Image.fromarray(beam.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(1.5 * scale))
    overlay.alpha_composite(beam_img)
    # 2) 柱の中心の細い輝線（ほんのり）
    core_alpha = int(60 + 25 * pulse)
    draw.line([(cx, 30 * scale), (cx, 220 * scale)], fill=(255, 252, 232, core_alpha), width=3 * scale)
    # 3) 基部の円形の光輪
    base_y = 216 * scale
    ring_w = int(96 * scale * pulse)
    ring_h = int(24 * scale * pulse)
    for line_width, color in [(9, (255, 210, 110, 60)), (5, (255, 232, 150, 120)), (2, (255, 250, 210, 215))]:
        box = [cx - ring_w // 2, base_y - ring_h // 2, cx + ring_w // 2, base_y + ring_h // 2]
        draw.ellipse(box, outline=color, width=max(2, line_width * scale // 3))
    # 4) 羽根: フレームごとに位置・角度が変わる
    for index, (xoff, ybase, size, angle, dx, dy, da) in enumerate(FEATHER_LAYOUT):
        length = size
        width = max(6, size // 3)
        patch = feather_patch(length * scale // 2, width * scale // 2)
        rotated = patch.rotate(-(angle + da * frame_index), expand=True, resample=Image.Resampling.BICUBIC)
        px = int(cx + (xoff + dx * frame_index) * scale - rotated.width / 2)
        py = int((ybase + dy * frame_index) * scale - rotated.height / 2)
        overlay.alpha_composite(rotated, (px, py))
    # 5) 上昇する光の粒（星グリント）
    for index, (xoff, ybase, radius, rise) in enumerate(MOTE_LAYOUT):
        yy = int((ybase - rise * frame_index) * scale)
        xx = int((cx + xoff * scale) + math.sin(frame_index * 1.3 + index) * 4 * scale)
        alpha = int(200 - 22 * frame_index)
        star_glint(draw, xx, yy, radius * scale, max(120, alpha))
    return overlay


def clamp_edges(frame: Image.Image, margin: int = 10, feather: int = 8) -> Image.Image:
    """端でのクリップを防ぐため、外縁 margin px の alpha を 0 にフェードする。"""
    rgba = np.asarray(frame).astype(np.float32)
    h, w = rgba.shape[:2]
    window = np.ones((h, w), dtype=np.float32)
    ramp_x = np.clip((np.arange(w, dtype=np.float32) - margin) / feather, 0.0, 1.0)
    ramp_x *= np.clip((w - 1 - margin - np.arange(w, dtype=np.float32)) / feather, 0.0, 1.0)
    ramp_y = np.clip((np.arange(h, dtype=np.float32) - margin) / feather, 0.0, 1.0)
    ramp_y *= np.clip((h - 1 - margin - np.arange(h, dtype=np.float32)) / feather, 0.0, 1.0)
    window = np.minimum.outer(ramp_y, ramp_x)
    rgba[:, :, 3] *= window
    return Image.fromarray(rgba.astype(np.uint8), "RGBA")


def carve_frame(frame: Image.Image) -> Image.Image:
    carved = detail_carve(frame, detail_gain=6.0, base_gain=0.10, alpha_gain=1.0)
    return recolor(carved, red=1.0, green=0.9, blue=0.62)


def alpha_mass(frame: Image.Image) -> float:
    return float(np.asarray(frame.getchannel("A")).astype(np.float32).sum() / 255.0)


def refine_revive_frame(carved: Image.Image, frame_index: int) -> Image.Image:
    overlay, _draw, scale = scaled_overlay()
    overlay.alpha_composite(revive_overlay(frame_index))
    merged = finish_overlay(carved, overlay, scale)
    return clamp_edges(merged)


def rebuild_and_refine() -> Path:
    common_fx.bake("revive")
    frames = load_frames(OUT / "revive_sheet.png")
    carved_frames = [carve_frame(frame) for frame in frames]
    # フレーム間の光量を揃える（最終フレームの raw が薄いため）。消失演出ではなく周期ループなので揃える方が自然。
    masses = [alpha_mass(frame) for frame in carved_frames]
    target = max(masses)
    equalized = []
    for frame, mass in zip(carved_frames, masses):
        factor = min(2.2, target / mass) if mass > 1.0 else 1.0
        if factor > 1.02:
            rgba = np.asarray(frame).astype(np.float32)
            rgba[:, :, 3] = np.clip(rgba[:, :, 3] * factor, 0.0, 255.0)
            frame = Image.fromarray(rgba.astype(np.uint8), "RGBA")
        equalized.append(frame)
    frames = [refine_revive_frame(frame, index) for index, frame in enumerate(equalized)]
    output = OUT / "revive_sheet.png"
    write_sheet(output, (CELL, CELL), {"default": {"frames": frames, "fps": 12}})
    return output


def qa_report(path: Path) -> dict:
    sheet = Image.open(path).convert("RGBA")
    frames = [np.asarray(sheet.crop((i * CELL, 0, (i + 1) * CELL, CELL))) for i in range(sheet.width // CELL)]
    report = {"frames": []}
    previous = None
    deltas = []
    for index, frame in enumerate(frames):
        alpha = frame[:, :, 3].astype(np.float32)
        visible = alpha > 30
        occupancy = float(visible.mean())
        mean_alpha = float(alpha[visible].mean()) if visible.any() else 0.0
        edge = np.zeros(alpha.shape, dtype=bool)
        ew = max(2, CELL // 32)
        edge[:ew, :] = edge[-ew:, :] = edge[:, :ew] = edge[:, -ew:] = True
        edge_occ = float((visible & edge).sum() / edge.sum())
        entry = {"frame": index, "occupancy": round(occupancy, 4), "mean_alpha": round(mean_alpha, 1), "edge_occupancy": round(edge_occ, 4)}
        if previous is not None:
            delta = float(np.abs(previous[:, :, 3].astype(np.float32) - alpha).mean() / 255.0)
            deltas.append(delta)
            entry["alpha_delta_from_prev"] = round(delta, 4)
        report["frames"].append(entry)
        previous = frame
    report["mean_frame_delta"] = round(float(np.mean(deltas)), 4) if deltas else 0.0
    return report


def save_contact_sheet(path: Path) -> Path:
    sheet = Image.open(path).convert("RGBA")
    QA.mkdir(parents=True, exist_ok=True)
    contact = Image.new("RGBA", (sheet.width, CELL), (24, 24, 36, 255))
    contact.alpha_composite(sheet)
    output = QA / "revive_refined_contact.png"
    contact.save(output)
    return output


def main() -> int:
    output = rebuild_and_refine()
    print(f"sheet: {output}", flush=True)
    contact = save_contact_sheet(output)
    print(f"contact: {contact}", flush=True)
    report = qa_report(output)
    for entry in report["frames"]:
        print(entry, flush=True)
    print(f"mean_frame_delta: {report['mean_frame_delta']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
