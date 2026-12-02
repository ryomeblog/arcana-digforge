"""パーツ分割したキャラをキーフレームで動かし、指定フレーム数のスプライトシートに焼き出す（カットアウトアニメ）。

入力: <parts_dir>/part_*.png（同一キャンバス・元位置）と pivots.json
モーション: tools/assets/motions/<name>.json
  {"frames": 30, "fps": 30, "size": 256,
   "keys": [{"t": 0, "grip_x": 0, "grip_y": 0, "tool": 0, "spacing": 1, ...}],
   "ease": "inout"}   # キー間の補間（各キーに "ease" で個別指定可: linear / in / out / inout）
  grip_x/y: 構えの握り位置からの移動量（元画像のピクセル）
  tool  : ツルハシを握り位置まわりに回す角度（度、反時計回り＋）
  spacing: 振り下ろし時に軸に沿って握りを詰める割合（構え=1）
  head  : 頭を首まわりに傾ける角度
  lean  : 体全体を足元まわりに傾ける角度
  squash: 体の縦つぶれ（0.04 = 4%縮んで横に広がる）
出力: <out>/<name>_sheet.png（横並び）、<name>.gif（確認用）、<name>.json（フレーム情報）

実行: python tools/assets/rig_render.py <parts_dir> <motion.json> <out_dir>
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image

CANVAS = 1024
PADDING = 256
PADDED_CANVAS = CANVAS + PADDING * 2


def ease(k: float, mode: str) -> float:
    if mode == "linear":
        return k
    if mode == "in":
        return k * k * k
    if mode == "out":
        return 1 - (1 - k) ** 3
    return 4 * k ** 3 if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2


def sample(keys: list, t: float, prop: str, default_ease: str) -> float:
    pts = [k for k in keys if prop in k]
    if not pts:
        return 0.0
    if t <= pts[0]["t"]:
        return pts[0][prop]
    for a, b in zip(pts, pts[1:]):
        if a["t"] <= t <= b["t"]:
            k = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
            return a[prop] + (b[prop] - a[prop]) * ease(k, b.get("ease", default_ease))
    return pts[-1][prop]


def rot_point(p, c, deg):
    a = math.radians(-deg)  # 画像座標（y下向き）で反時計回り＋
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def place(layer: Image.Image, deg: float, pivot, to=None, sx=1.0, sy=1.0, *, size=PADDED_CANVAS) -> Image.Image:
    """pivot を中心に回転・拡縮し、pivot を to へ移す。"""
    to = to or pivot
    a = math.radians(deg)
    cos, sin = math.cos(a), math.sin(a)
    # 出力座標 (x,y) → 入力座標 の逆変換
    ia = cos / sx
    ib = -sin / sx
    id_ = sin / sy
    ie = cos / sy
    dx, dy = -to[0], -to[1]
    c = ia * dx + ib * dy + pivot[0]
    f = id_ * dx + ie * dy + pivot[1]
    return layer.transform((size, size), Image.Transform.AFFINE, (ia, ib, c, id_, ie, f), resample=Image.Resampling.BICUBIC)


def direction(origin, target) -> float:
    return math.degrees(math.atan2(origin[1] - target[1], target[0] - origin[0]))


def elbow_at(shoulder, wrist, upper_length: float, fore_length: float, bend: int):
    """二つの円の交点から肘を決める。bend で曲がる側を固定する。"""
    dx, dy = wrist[0] - shoulder[0], wrist[1] - shoulder[1]
    distance = math.hypot(dx, dy)
    if not abs(upper_length - fore_length) < distance < upper_length + fore_length:
        raise ValueError(f"握り位置に届きません ({distance:.1f}px, 上腕 {upper_length:.1f}px, 前腕 {fore_length:.1f}px)")
    along = (upper_length ** 2 - fore_length ** 2 + distance ** 2) / (2 * distance)
    height = bend * math.sqrt(max(0, upper_length ** 2 - along ** 2))
    return (shoulder[0] + (along * dx - height * dy) / distance,
            shoulder[1] + (along * dy + height * dx) / distance)


def read_arms(parts_dir: Path, pivots: dict) -> list[dict]:
    with Image.open(parts_dir / "arm_segments.png") as image:
        sheet = image.convert("RGBA")
    arms = []
    for spec in pivots["arms"]:
        segments = []
        for part in ("upper", "fore"):
            region = spec[part]["region"]
            art = sheet.crop(region)
            first, second = [tuple(point) for point in spec[part]["joints"]]
            segments.append((art, first, second))
        arms.append({**spec, "segments": segments})
    return arms


def draw_segment(canvas: Image.Image, segment, first, second) -> None:
    art, source_first, source_second = segment
    scale = math.dist(first, second) / math.dist(source_first, source_second)
    angle = direction(first, second) - direction(source_first, source_second)
    canvas.alpha_composite(place(art, angle, source_first, first, scale, scale))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", type=Path)
    parser.add_argument("motion", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--pivots", type=Path, help="各関節の座標。既定は <parts>/pivots.json")
    args = parser.parse_args()
    parts_dir, motion_path, out = args.parts, args.motion, args.out
    out.mkdir(parents=True, exist_ok=True)
    pv = json.loads((args.pivots or parts_dir / "pivots.json").read_text(encoding="utf-8"))
    mo = json.loads(motion_path.read_text(encoding="utf-8"))
    layers = {}
    for part in ("body", "head", "pickaxe"):
        with Image.open(parts_dir / f"part_{part}.png") as image:
            if image.size != (CANVAS, CANVAS):
                raise ValueError(f"{part} のサイズは {CANVAS}×{CANVAS} が必要です")
            layers[part] = image.convert("RGBA")
    neck, ground = tuple(pv["neck"]), tuple(pv["ground"])
    padded_ground = (ground[0] + PADDING, ground[1] + PADDING)
    grip = tuple(pv["grips"]["lower"])
    upper_grip = tuple(pv["grips"]["upper"])
    arms = read_arms(parts_dir, pv)
    n, size = mo["frames"], mo.get("size", 256)
    fps = mo.get("fps", 30)
    de = mo.get("ease", "inout")
    frames = []
    for i in range(n):
        v = {p: sample(mo["keys"], i, p, de) for p in ("grip_x", "grip_y", "tool", "spacing", "head", "lean", "squash")}
        sq = v["squash"]
        sx, sy = 1 + sq * 0.6, 1 - sq
        # 体（足元を基準に傾き・つぶれ）
        def body_pt(p):
            q = (ground[0] + (p[0] - ground[0]) * sx, ground[1] + (p[1] - ground[1]) * sy)
            x, y = rot_point(q, ground, v["lean"])
            return x + PADDING, y + PADDING

        canvas = Image.new("RGBA", (PADDED_CANVAS, PADDED_CANVAS))
        canvas.alpha_composite(place(layers["body"], v["lean"], ground, padded_ground, sx, sy))
        canvas.alpha_composite(place(layers["head"], v["lean"] + v["head"], neck, body_pt(neck)))
        lower = body_pt((grip[0] + v["grip_x"], grip[1] + v["grip_y"]))
        tool_angle = v["lean"] + v["tool"]
        upper = tuple(lower[axis] + (upper_grip[axis] - grip[axis]) * v["spacing"] for axis in range(2))
        wrists = {"lower": lower, "upper": rot_point(upper, lower, tool_angle)}
        canvas.alpha_composite(place(layers["pickaxe"], tool_angle, grip, lower))
        for arm in arms:
            shoulder = body_pt(arm["shoulder"])
            wrist = wrists[arm["grip"]]
            try:
                elbow = elbow_at(shoulder, wrist, *arm["lengths"], arm["bend"])
            except ValueError as error:
                raise ValueError(f"frame {i}, {arm['grip']}: {error}") from error
            draw_segment(canvas, arm["segments"][0], shoulder, elbow)
            draw_segment(canvas, arm["segments"][1], elbow, wrist)

        bounds = canvas.getchannel("A").point(lambda value: 255 if value > 24 else 0).getbbox()
        if bounds and any(edge in (0, PADDED_CANVAS) for edge in bounds):
            raise ValueError(f"frame {i}: 描画がキャンバス端に達しました")
        frames.append(canvas.resize((size, size), Image.Resampling.LANCZOS))
    name = motion_path.stem
    sheet = Image.new("RGBA", (size * n, size))
    for i, f in enumerate(frames):
        sheet.alpha_composite(f, (i * size, 0))
    sheet.save(out / f"{name}_sheet.png")
    bg = [Image.alpha_composite(Image.new("RGBA", (size, size), (70, 55, 40, 255)), f).convert("P", palette=Image.ADAPTIVE) for f in frames]
    ticks = [round(index * 100 / fps) for index in range(n + 1)]
    durations = [(end - start) * 10 for start, end in zip(ticks, ticks[1:])]
    bg[0].save(out / f"{name}.gif", save_all=True, append_images=bg[1:], duration=durations, loop=0, disposal=2)
    metadata = {"frames": n, "fps": fps, "size": size,
                "ground": [round(value * size / PADDED_CANVAS, 2) for value in padded_ground]}
    if "impact_frame" in mo:
        metadata["impact_frame"] = mo["impact_frame"]
    (out / f"{name}.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"{name}: {n} frames -> {out}")


if __name__ == "__main__":
    main()
