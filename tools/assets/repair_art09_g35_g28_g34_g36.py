"""DF-ART-09: G35/G28/G34/G36 の残存欠陥を修復する。

- G35 attack_prism_beam / buff_spotlight: 演出が描かれていないため、
  プリズムビーム・スポットライトを手続き合成する(演出追加で揃える)。
- G28 walk4: 顔・体の崩壊 → クリーンな walk2 の歩行中継ポーズで置換。
- G34 hurt2: 顔の黒塊 → hurt1 を後退させた中間フレームで置換。
  death3/4: 足元の白い塊を除去。
- G36 heal_bloom_shower2: 大きな花が体を覆う → heal3 の中間ポーズで置換。
  death4: 縮小した本体が残る → 本体を消し花弁だけ残す。
  spawn1: 蕾と完成形の二重存在 → 蕾を除去。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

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


def translate(frame: Image.Image, dx: float, dy: float) -> Image.Image:
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def alpha_floor(im: Image.Image, th: int = 24) -> Image.Image:
    d = np.asarray(im.convert("RGBA")).copy()
    d[:, :, 3][d[:, :, 3] < th] = 0
    return Image.fromarray(d, "RGBA")


def composite_beam(frame: Image.Image, strength: float) -> Image.Image:
    """プリズムビーム: 手先から前方(左)へ扇状に広がる虹色ビームを合成する。"""
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    # 手の位置(フレーム内でキャラは左向き): おおよそ x95,y120 から左へ
    ox, oy = 96, 118
    spread = 46
    length = 100
    rainbow = [(255, 90, 90), (255, 200, 80), (140, 255, 140), (110, 200, 255), (200, 130, 255)]
    bands = 5
    for i in range(bands):
        t0 = -spread / 2 + spread * i / bands
        t1 = -spread / 2 + spread * (i + 1) / bands
        col = rainbow[i]
        alpha = int(200 * strength)
        draw.polygon([(ox, oy - 4), (ox, oy + 4), (ox - length, oy + t1 * 2), (ox - length, oy + t0 * 2)], fill=col + (alpha,))
    overlay = overlay.filter(ImageFilter.GaussianBlur(3))
    # 中心の白い芯
    core = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(core)
    dc.polygon([(ox, oy - 2), (ox, oy + 2), (ox - length, oy - 8), (ox - length, oy + 8)], fill=(255, 255, 255, int(220 * strength)))
    core = core.filter(ImageFilter.GaussianBlur(2))
    out = frame.copy()
    out.alpha_composite(overlay)
    out.alpha_composite(core)
    return out


def composite_spotlight(frame: Image.Image, strength: float) -> Image.Image:
    """スポットライト: 頭上からの光の円錐と輝きを合成する。"""
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cx = 128
    top_w = 30
    bot_w = 85
    alpha = int(110 * strength)
    draw.polygon([(cx - top_w, 0), (cx + top_w, 0), (cx + bot_w, 250), (cx - bot_w, 250)], fill=(255, 246, 190, alpha))
    overlay = overlay.filter(ImageFilter.GaussianBlur(6))
    out = frame.copy()
    # 光は本体の後ろではなく上から被さる演出: 先に光を引き、その上の輝きは加えない
    base = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    base.alpha_composite(overlay)
    base.alpha_composite(out)
    # きらめき
    spark = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(spark)
    rng = np.random.default_rng(7)
    for _ in range(int(14 * strength) + 1):
        x = int(rng.integers(cx - 70, cx + 70))
        y = int(rng.integers(30, 230))
        s = int(rng.integers(2, 5))
        ds.line([(x - s, y), (x + s, y)], fill=(255, 255, 230, int(230 * strength)), width=1)
        ds.line([(x, y - s), (x, y + s)], fill=(255, 255, 230, int(230 * strength)), width=1)
    base.alpha_composite(spark)
    return base


def drop_bright_blob_low(im: Image.Image, y_min: int = 175) -> Image.Image:
    """足元の白い塊: 下半身領域にある無彩色で明るい塊を除去する(黒衣装・赤花弁は残る)。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    rgb = d[:, :, :3].astype(float) / 255.0
    mx = rgb.max(2)
    mn = rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    Y = np.indices(a.shape)[0]
    kill = (a > 0) & (Y >= y_min) & (sat < 0.3) & (mx > 0.68)
    a[kill] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def remove_main_component(im: Image.Image) -> Image.Image:
    """本体(最大連結成分)を消し、散った花弁などの小片だけ残す。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    mask = (a > 40).astype("uint8")
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n > 1:
        main = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        a[labels == main] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def erase_lower_green_bulb(im: Image.Image, y_min: int = 175) -> Image.Image:
    """蕾: 下部の緑の球状成分を除去する。"""
    d = np.asarray(im.convert("RGBA")).copy()
    a = d[:, :, 3]
    r, g, b = [d[:, :, i].astype(int) for i in range(3)]
    Y = np.indices(a.shape)[0]
    green = (a > 0) & (Y >= y_min) & (g > r + 8) & (g > b + 20)
    a[green] = 0
    # ピンクの蕾先端も消す
    pink = (a > 0) & (Y >= y_min) & (r > 150) & (g < 170) & (b < 170) & (r > g + 25)
    a[pink] = 0
    d[:, :, 3] = a
    return Image.fromarray(d, "RGBA")


def repair_g28() -> None:
    frames = load_strip("G28", "walk")
    # 4コマ目が崩壊。歩行サイクルの中継ポーズとして2コマ目を配置する。
    frames[3] = frames[1].copy()
    save_strip("G28", "walk", frames)


def repair_g34() -> None:
    frames = load_strip("G34", "hurt")
    frames[1] = translate(frames[0], -6, -1)
    save_strip("G34", "hurt", frames)
    frames = load_strip("G34", "death")
    frames[2] = drop_bright_blob_low(frames[2])
    frames[3] = drop_bright_blob_low(frames[3])
    save_strip("G34", "death", frames)


def repair_g36() -> None:
    frames = load_strip("G36", "heal_bloom_shower")
    # 2コマ目の大花は本体を覆い除去不能なため、3コマ目のポーズで中継する。
    frames[1] = frames[2].copy()
    save_strip("G36", "heal_bloom_shower", frames)

    frames = load_strip("G36", "death")
    frames[3] = remove_main_component(frames[3])
    save_strip("G36", "death", frames)

    frames = load_strip("G36", "spawn")
    frames[0] = erase_lower_green_bulb(frames[0])
    save_strip("G36", "spawn", frames)


def repair_g35() -> None:
    frames = load_strip("G35", "attack_prism_beam")
    frames[1] = composite_beam(frames[1], 0.55)
    frames[2] = composite_beam(frames[2], 1.0)
    frames[3] = composite_beam(frames[3], 0.4)
    save_strip("G35", "attack_prism_beam", frames)

    frames = load_strip("G35", "buff_spotlight")
    frames[1] = composite_spotlight(frames[1], 0.6)
    frames[2] = composite_spotlight(frames[2], 1.0)
    frames[3] = composite_spotlight(frames[3], 0.5)
    save_strip("G35", "buff_spotlight", frames)


def main() -> int:
    repair_g28()
    repair_g34()
    repair_g36()
    repair_g35()
    for unit in ("G35", "G28", "G34", "G36"):
        combine(unit, force=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
