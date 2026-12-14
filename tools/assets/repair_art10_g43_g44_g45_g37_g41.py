"""DF-ART-10: G43/G44/G45/G37/G41 の残存欠陥を修復する。

- G43 death1-3 二重像 → idle素体から縮小+消散シーケンスを合成。f4は元の破片。
  spawn暗転→急拡大 → 完成形から实体化フェードを合成。giant_barrier_deploy の
  暗さをidleへ色合わせ。hurt足元の青い破片を除去。
- G44 spawnの縮尺跳変・時計盤の読めなさ → 实体化フェードで統一。
  buff_time_accel2の時計上端切れ → 下降シフト。attack3爪状異物 → 中継置換。
- G45 翼の白い穴 → inpaintで翼色へ充填。attack_abyss_gateに門がない → 門を合成。
  hurtの上端切れ → 下降シフト。
- G37 walk3の正面氷飛沫 → walk2で中継。deathの上端接触 → 下降シフト。
  spawn4がidleへつながらない → idle素体で置換。
- G41 spawn1の低alphaノイズ → ノイズフロア除去。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comfy_unit_actions import split_motion_sheet, combine, motion_work_path


def load_strip(unit: str, motion: str) -> list[Image.Image]:
    return [f.convert("RGBA") for f in split_motion_sheet(motion_work_path(unit, motion), 4)]


def save_strip(unit: str, motion: str, frames: list[Image.Image]) -> None:
    path = motion_work_path(unit, motion)
    cell = frames[0].height
    strip = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        strip.alpha_composite(frame, (i * cell, 0))
    strip.save(path)
    print(f"saved {path}", flush=True)


def translate(frame: Image.Image, dx: float, dy: float) -> Image.Image:
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def fade_frame(src: Image.Image, alpha_scale: float, brighten: float) -> Image.Image:
    d = np.asarray(src.convert("RGBA")).copy().astype(float)
    if brighten > 0:
        d[:, :, :3] = d[:, :, :3] * (1 - brighten) + np.array([255.0, 250.0, 235.0]) * brighten
    d[:, :, 3] = np.clip((d[:, :, 3] / 255.0) * alpha_scale * 255, 0, 255)
    return Image.fromarray(d.astype("uint8"), "RGBA")


def squash_fade(src: Image.Image, y_scale: float, alpha_scale: float) -> Image.Image:
    """縦潰れ+減衰で崩壊途中を合成する(下端アンカー)。"""
    im = src.convert("RGBA")
    w, h = im.size
    nh = max(1, int(h * y_scale))
    squashed = im.resize((w, nh), Image.Resampling.BICUBIC)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(squashed, (0, h - nh))
    d = np.asarray(out).copy().astype(float)
    d[:, :, 3] *= alpha_scale
    return Image.fromarray(d.astype("uint8"), "RGBA")


def alpha_floor(im: Image.Image, th: int) -> Image.Image:
    d = np.asarray(im.convert("RGBA")).copy()
    d[:, :, 3][d[:, :, 3] < th] = 0
    return Image.fromarray(d, "RGBA")


def match_brightness(src: Image.Image, ref: Image.Image) -> Image.Image:
    """不透明部の平均輝度を参照フレームへ合わせる。"""
    def lum(im: Image.Image) -> float:
        d = np.asarray(im.convert("RGBA")).astype(float)
        m = d[:, :, 3] > 200
        if m.sum() < 10:
            return 0.5
        return float((d[:, :, :3].mean(axis=2) / 255.0)[m].mean())
    s, r = lum(src), lum(ref)
    if s <= 0 or r <= 0:
        return src
    ratio = min(2.2, max(0.6, r / s))
    d = np.asarray(src.convert("RGBA")).copy().astype(float)
    d[:, :, :3] = np.clip(d[:, :, :3] * ratio, 0, 255)
    return Image.fromarray(d.astype("uint8"), "RGBA")


def inpaint_white_holes(im: Image.Image, min_area: int = 15) -> Image.Image:
    """翼などの白い穴状の塊を周囲色で充填する(小さな眼・爪は面積で除外)。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    rgb = d[:, :, :3].astype(float) / 255.0
    mx = rgb.max(2)
    mn = rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    white = (a > 150) & (sat < 0.3) & (mx > 0.6)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(white.astype("uint8"), 8)
    mask = np.zeros_like(white)
    for lb in range(1, n):
        if stats[lb, cv2.CC_STAT_AREA] >= min_area:
            mask[labels == lb] = 1
    mask = cv2.dilate(mask.astype("uint8"), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
    fill = mask & (sat < 0.45)
    if fill.sum() == 0:
        return im
    bgr = cv2.cvtColor(d[:, :, :3], cv2.COLOR_RGB2BGR)
    inpainted = cv2.inpaint(bgr, (fill * 255).astype("uint8"), 5, cv2.INPAINT_TELEA)
    out = cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)
    d[:, :, :3] = np.where(fill[..., None], out, d[:, :, :3])
    return Image.fromarray(d, "RGBA")


def composite_abyss_gate(frame: Image.Image, strength: float) -> Image.Image:
    """深淵の門: 背後に開く暗紫の縦長ポータルを本体の後ろへ合成する。"""
    w, h = frame.size
    portal = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(portal)
    cx, cy = int(w * 0.52), int(h * 0.52)
    rw, rh = int(w * 0.30), int(h * 0.42)
    a_outer = int(200 * strength)
    a_inner = int(230 * strength)
    draw.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=(60, 0, 90, a_outer))
    draw.ellipse([cx - rw + 8, cy - rh + 8, cx + rw - 8, cy + rh - 8], fill=(20, 0, 35, a_inner))
    draw.ellipse([cx - rw // 2, cy - rh // 2, cx + rw // 2, cy + rh // 2], fill=(110, 20, 160, int(120 * strength)))
    portal = portal.filter(ImageFilter.GaussianBlur(4))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(portal)
    out.alpha_composite(frame)
    return out


def remove_small_blue_shards(im: Image.Image, y_frac: float = 0.72) -> Image.Image:
    """足元の青い破片: 下半身の明るい青系小片を除去する。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    h = im.height
    r, g, b = [d[:, :, i].astype(int) for i in range(3)]
    Y = np.indices(a.shape)[0]
    blueish = (a > 0) & (Y > h * y_frac) & (b > r + 25) & (b > 90)
    a[blueish] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def touches_top(im: Image.Image) -> bool:
    a = np.asarray(im.convert("RGBA"))[:, :, 3]
    return bool((a[0:2, :] > 40).any())


def repair_g43() -> None:
    # death: 二重像フレームを縮小+消散シーケンスで置き換える。最終は元の破片。
    idle = load_strip("G43", "idle")[0]
    death = load_strip("G43", "death")
    out = [idle.copy(), squash_fade(idle, 0.86, 0.78), squash_fade(idle, 0.7, 0.5), death[3]]
    save_strip("G43", "death", out)

    # spawn: 暗転からの急変を、完成形(f4)からの实体化フェードへ統一。
    spawn = load_strip("G43", "spawn")
    base = spawn[3]
    out = [fade_frame(base, 0.3, 0.4), fade_frame(base, 0.55, 0.25), fade_frame(base, 0.8, 0.1), base]
    save_strip("G43", "spawn", out)

    # barrier: 暗いフレームをidleの輝度へ合わせる。
    idle_f = load_strip("G43", "idle")[0]
    frames = load_strip("G43", "giant_barrier_deploy")
    save_strip("G43", "giant_barrier_deploy", [match_brightness(f, idle_f) for f in frames])

    # hurt: 足元の青い破片を除去。
    frames = load_strip("G43", "hurt")
    save_strip("G43", "hurt", [remove_small_blue_shards(f) for f in frames])


def repair_g44() -> None:
    # spawn: 縮尺跳変と時計盤の読めなさを实体化フェードで統一。
    spawn = load_strip("G44", "spawn")
    base = spawn[3]
    out = [fade_frame(base, 0.3, 0.4), fade_frame(base, 0.55, 0.25), fade_frame(base, 0.8, 0.1), base]
    save_strip("G44", "spawn", out)

    # buff2: 時計が上端で切れるため下降シフト。
    frames = load_strip("G44", "buff_time_accel")
    if touches_top(frames[1]):
        frames[1] = translate(frames[1], 0, 10)
    save_strip("G44", "buff_time_accel", frames)

    # attack3: 爪状異物を含むため2コマ目の中継で置換。
    frames = load_strip("G44", "attack_clockhand_throw")
    frames[2] = translate(frames[1], -4, -2)
    save_strip("G44", "attack_clockhand_throw", frames)


def repair_g45() -> None:
    for motion in ("idle", "walk", "attack_abyss_gate", "hurt", "death", "spawn"):
        frames = [inpaint_white_holes(f) for f in load_strip("G45", motion)]
        if motion == "attack_abyss_gate":
            frames[1] = composite_abyss_gate(frames[1], 0.55)
            frames[2] = composite_abyss_gate(frames[2], 1.0)
            frames[3] = composite_abyss_gate(frames[3], 0.45)
        if motion == "hurt":
            frames = [translate(f, 0, 8) if touches_top(f) else f for f in frames]
        save_strip("G45", motion, frames)


def repair_g37() -> None:
    frames = load_strip("G37", "walk")
    frames[2] = frames[1].copy()
    save_strip("G37", "walk", frames)

    frames = load_strip("G37", "death")
    frames = [translate(f, 0, 8) if touches_top(f) else f for f in frames]
    save_strip("G37", "death", frames)

    frames = load_strip("G37", "spawn")
    idle = load_strip("G37", "idle")[0]
    frames[3] = idle.copy()
    save_strip("G37", "spawn", frames)


def repair_g41() -> None:
    frames = load_strip("G41", "spawn")
    save_strip("G41", "spawn", [alpha_floor(f, 32) for f in frames])


def main() -> int:
    repair_g43()
    repair_g44()
    repair_g45()
    repair_g37()
    repair_g41()
    for unit in ("G43", "G44", "G45", "G37", "G41"):
        combine(unit, force=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
