"""DF-ART-08: G38/G40/G42 の白い下地状の塊・頭部破綻・異物を修復する。

対象（6d86154 レビュー）:
- G38 attack/hurt/rebirth/spawn: 半透明の白〜シアン下地ハロー
- G40 hurt3/4, death3: 白〜淡黄の下地状の塊 / spawn2: 兜の破片化
- G42 attack_eclipse_iai2/3: 黒い塊・白い飛沫 / spawn1: 頭上の太陽状異物、
  spawn2-4: 髪周りの白ノイズ

修復後に combine でシートを再結合する。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comfy_unit_actions import split_motion_sheet, combine, motion_work_path

CELL = 256


def load_strip(unit: str, motion: str) -> list[Image.Image]:
    return [f.convert("RGBA") for f in split_motion_sheet(motion_work_path(unit, motion), 4)]


def save_strip(unit: str, motion: str, frames: list[Image.Image]) -> None:
    path = motion_work_path(unit, motion)
    strip = Image.new("RGBA", (CELL * 4, CELL), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        strip.alpha_composite(frame, (i * CELL, 0))
    strip.save(path)
    print(f"saved {path}", flush=True)


def _stats(d: np.ndarray):
    a = d[:, :, 3]
    rgb = d[:, :, :3].astype(float) / 255.0
    mx = rgb.max(2)
    mn = rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return a, mx, sat


def drop_pale_halo(im: Image.Image, alpha_floor: int = 150) -> Image.Image:
    """緑/シアン寄りの淡色ハローと低アルファノイズを除去する。

    暖色(炎・金・肌)は r>g なので残り、無彩色〜寒色の下地だけ落ちる。
    """
    d = np.asarray(im.convert("RGBA")).copy()
    a, mx, sat = _stats(d)
    r, g, b = [d[:, :, i].astype(int) for i in range(3)]
    greenish = (g >= r - 6) & (mx > 0.45) & (sat < 0.45)
    a[(greenish) & (a > 0)] = 0
    a[a < alpha_floor] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def drop_white_noise(im: Image.Image, alpha_floor: int = 140) -> Image.Image:
    """無彩色に近い纯白のノイズと緑がかった薄色を除去する(G42 spawn 用)。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a, mx, sat = _stats(d)
    r, g, b = [d[:, :, i].astype(int) for i in range(3)]
    whiteish = (a > 0) & (sat < 0.16) & (mx > 0.78)
    greenish = (a > 0) & (g >= r - 4) & (b >= r - 20) & (mx > 0.5) & (sat < 0.5)
    a[whiteish | greenish] = 0
    a[a < alpha_floor] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def keep_main_component(im: Image.Image) -> Image.Image:
    """最大連結成分(キャラ本体)以外を除去する。離れた異物の除去用。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    mask = (a > 40).astype("uint8")
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n > 2:
        main = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        a[(labels != main) & (labels != 0)] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def erase_circle(im: Image.Image, cx: float, cy: float, radius: float) -> Image.Image:
    d = np.asarray(im.convert("RGBA")).copy()
    Y, X = np.ogrid[: im.height, : im.width]
    d[:, :, 3][(X - cx) ** 2 + (Y - cy) ** 2 < radius**2] = 0
    return Image.fromarray(d, "RGBA")


def erase_warm_in_circle(im: Image.Image, cx: float, cy: float, radius: float) -> Image.Image:
    """円内の明るい暖色(金・白)だけを消す。暗い髪は残る(浮遊異物の除去用)。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    r, b = d[:, :, 0].astype(int), d[:, :, 2].astype(int)
    rgb = d[:, :, :3].astype(float) / 255.0
    mx = rgb.max(2)
    Y, X = np.ogrid[: im.height, : im.width]
    circ = (X - cx) ** 2 + (Y - cy) ** 2 < radius**2
    warm = ((r > b + 25) | (mx > 0.75)) & (mx > 0.4)
    a[circ & (a > 0) & warm] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def prune_small_components(im: Image.Image, min_area: int = 24) -> Image.Image:
    """本体から離れた小さな破片・ノイズを除去する。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    mask = (a > 40).astype("uint8")
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n > 2:
        main = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        main_area = int(stats[main, cv2.CC_STAT_AREA])
        for lb in range(1, n):
            if lb != main and int(stats[lb, cv2.CC_STAT_AREA]) < max(min_area, main_area * 0.02):
                a[labels == lb] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def translate(frame: Image.Image, dx: float, dy: float) -> Image.Image:
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def flash_frame(src: Image.Image, white_mix: float = 0.45, alpha_scale: float = 0.88) -> Image.Image:
    """光に包まれて崩れていく遷移フレームをクリーンな素体から合成する。"""
    d = np.asarray(src.convert("RGBA")).copy().astype(float)
    a = d[:, :, 3:4] / 255.0
    gold = np.array([255.0, 236.0, 170.0])
    d[:, :, :3] = d[:, :, :3] * (1 - white_mix * a) + gold * (white_mix * a)
    d[:, :, 3] *= alpha_scale
    return Image.fromarray(d.astype("uint8"), "RGBA")


def fade_frame(src: Image.Image, alpha_scale: float, brighten: float) -> Image.Image:
    """スポーンの实体化途中フレームを合成する。"""
    d = np.asarray(src.convert("RGBA")).copy().astype(float)
    if brighten > 0:
        d[:, :, :3] = d[:, :, :3] * (1 - brighten) + np.array([255.0, 250.0, 235.0]) * brighten
    d[:, :, 3] = np.clip((d[:, :, 3] / 255.0) * alpha_scale * 255, 0, 255)
    return Image.fromarray(d.astype("uint8"), "RGBA")


def extract_orb(src: Image.Image, cx: float, cy: float, radius: float) -> Image.Image:
    d = np.asarray(src.convert("RGBA")).copy()
    Y, X = np.ogrid[:256, :256]
    dist = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    d[:, :, 3] = (d[:, :, 3] * np.clip((radius - 1 - dist) / 3, 0, 1)).astype("uint8")
    d[:, :, 3][dist > radius] = 0
    return Image.fromarray(d, "RGBA")


def clean_g42_attack2(im: Image.Image) -> Image.Image:
    """黒い下地の塊を除去し、日食オーブだけ残す。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    Y, X = np.ogrid[:256, :256]
    orb = (X - 80) ** 2 + (Y - 82) ** 2 < 33**2
    a[(a < 245) & (~orb)] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def shift_orb_frame(base: Image.Image, orb: Image.Image, dx: int, dy: int, cx: float, cy: float, radius: float) -> Image.Image:
    """日食オーブを前景へ移した派生フレームを作る。"""
    frame = erase_circle(base, cx, cy, radius + 2)
    frame = frame.copy()
    frame.alpha_composite(orb, (dx, dy))
    return frame


def repair_g38() -> None:
    for motion in ("attack_flame_dive", "hurt", "rebirth", "spawn"):
        frames = [drop_pale_halo(f) for f in load_strip("G38", motion)]
        save_strip("G38", motion, frames)


def repair_g40() -> None:
    # hurt: 3コマ目の下地状の塊は除去困難なため、クリーンな2コマ目を
    # さらに後退させた中間フレームで置き換える。4コマ目はハロー除去。
    frames = load_strip("G40", "hurt")
    out = [drop_pale_halo(frames[0]), drop_pale_halo(frames[1]), translate(drop_pale_halo(frames[1]), -7, -2), drop_pale_halo(frames[3])]
    save_strip("G40", "hurt", out)

    # death: 3コマ目は白〜淡黄の塊で本体が読めないため、2コマ目から
    # 光に包まれる遷移フレームを合成する。
    frames = load_strip("G40", "death")
    out = [drop_pale_halo(frames[0]), drop_pale_halo(frames[1]), flash_frame(drop_pale_halo(frames[1])), drop_pale_halo(frames[3])]
    save_strip("G40", "death", out)

    # spawn: 2コマ目の兜破片化は修復不能なため、1コマ目のクリーンな素体から
    # 实体化シーケンス(半透明→濃く)を合成する。4コマ目は元の完成形。
    frames = load_strip("G40", "spawn")
    base = drop_pale_halo(frames[0])
    out = [fade_frame(base, 0.3, 0.5), fade_frame(base, 0.55, 0.3), fade_frame(base, 0.8, 0.12), drop_pale_halo(frames[3])]
    save_strip("G40", "spawn", out)


def repair_g42() -> None:
    # attack_eclipse_iai: 2コマ目は黒い塊を除去。3コマ目は白い飛沫が本体へ
    # 食い込んでいて分離できないため、修復済み2コマ目からオーブを前方へ
    # 移したフレームで置き換える。
    frames = load_strip("G42", "attack_eclipse_iai")
    f2 = clean_g42_attack2(frames[1])
    orb = extract_orb(f2, 80, 82, 30)
    f3 = shift_orb_frame(f2, orb, -16, 10, 80, 82, 30)
    out = [frames[0], f2, f3, frames[3]]
    save_strip("G42", "attack_eclipse_iai", out)

    # spawn: 1コマ目は頭上の太陽状異物を連結成分除去で消し、
    # 全コマの白ノイズを除去する。
    frames = load_strip("G42", "spawn")
    f1 = erase_warm_in_circle(drop_white_noise(frames[0]), 128, 33, 36)
    f1 = prune_small_components(f1)
    out = [f1] + [prune_small_components(drop_white_noise(f)) for f in frames[1:]]
    save_strip("G42", "spawn", out)


def main() -> int:
    repair_g38()
    repair_g40()
    repair_g42()
    for unit in ("G38", "G40", "G42"):
        combine(unit, force=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
