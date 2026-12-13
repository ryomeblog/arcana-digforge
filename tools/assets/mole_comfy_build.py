"""ComfyUI で作ったモグラ部品を、既存の採掘リグへ合わせて焼き出す。

mole_parts.py は codex 生成時代の mole1_v2 テンプレート実画像を必要とするが、
その作業ファイルは残っていない。こちらは tools/assets/rigs/mole1.json の骨組みと、
基準立ち絵への画像位置合わせだけで同じ出力を作る。
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "_work/parts"
RIG = ROOT / "tools/assets/rigs/mole1.json"
MOTION = ROOT / "tools/assets/motions/mole_dig.json"
OUT = ROOT / "assets/images/moles"
CANVAS = 1024

sys.path.insert(0, str(ROOT / "tools/assets"))
from mole_parts import alpha, bbox, axis_ends, similarity, warp, fit_joints  # noqa: E402

# 既存の mole1 採掘シートの先頭フレームから測った、基準ツルハシの主軸両端。
# 完全な元パーツは残っていないため、枠内の見えているツルハシ形状から求めた近似値。
TEMPLATE_PICK_END = (365.9, 762.8)
TEMPLATE_PICK_HEAD = (788.1, 153.9)

# 既存シート上での腕の描画太さ（1024px キャンバス換算）の近似値。
TARGET_THICKNESS = [
    {"upper": 58.0, "fore": 62.0},
    {"upper": 62.0, "fore": 64.0},
]


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def translation_to_reference(part: Image.Image, reference: Image.Image, name: str) -> tuple[int, int]:
    """生成パーツを基準立ち絵へ重ねる平行移動を、マスク付きテンプレート照合で求める。"""
    pa = np.asarray(part.getchannel("A"))
    ys, xs = np.nonzero(pa > 30)
    if not len(xs):
        raise ValueError(f"{name}: 空の画像です")
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    pad = 10
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(CANVAS, x1 + pad), min(CANVAS, y1 + pad)
    prgb = np.asarray(part)[:, :, :3]
    rrgb = np.asarray(reference)[:, :, :3]
    templ = prgb[y0:y1, x0:x1]
    mask = (pa[y0:y1, x0:x1] > 30).astype(np.uint8) * 255
    result = cv2.matchTemplate(rrgb, templ, cv2.TM_SQDIFF_NORMED, mask=mask)
    # 生成ずれは平行移動のみ・ごく小さいので、別部位へ誤吸着しないよう探索範囲を絞る。
    limits = {
        "body": ((-100, 100), (-50, 180)),
        "head": ((-80, 80), (-80, 80)),
        "pickaxe": ((-150, 150), (-150, 150)),
    }.get(name, ((-120, 120), (-120, 120)))
    masked = np.full(result.shape, np.inf, dtype=np.float32)
    yy, xx = np.indices(result.shape)
    dxs, dys = xx - x0, yy - y0
    ok = ((dxs >= limits[0][0]) & (dxs <= limits[0][1]) & (dys >= limits[1][0]) & (dys <= limits[1][1]))
    masked[ok] = result[ok]
    idx = int(np.argmin(masked))
    ly, lx = np.unravel_index(idx, masked.shape)
    score = float(masked[ly, lx])
    loc = (lx, ly)
    dx, dy = int(loc[0] - x0), int(loc[1] - y0)
    print(f"{name}: registration shift=({dx},{dy}) score={score:.4f}")
    return dx, dy


def translate(im: Image.Image, dx: int, dy: int) -> Image.Image:
    if (dx, dy) == (0, 0):
        return im.copy()
    return im.transform(im.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def estimate_ground(reference: Image.Image) -> tuple[float, float]:
    """足元。下端80pxのシルエット中心を使う（既存モグラの骨組みと同じ基準）。"""
    a = alpha(reference)
    ys, xs = np.nonzero(a)
    bottom = int(ys.max())
    sel = ys >= bottom - 80
    return float(xs[sel].mean()), float(bottom)


def estimate_neck(head: Image.Image) -> tuple[float, float]:
    """頭パーツ下端に残した首の重なりから、首の回転中心を推定する。"""
    a = alpha(head)
    ys, xs = np.nonzero(a)
    bottom = int(ys.max())
    sel = ys >= bottom - 10
    return float(xs[sel].mean()), float(bottom - 10)


def transform_point(p, scale: float, pivot, to) -> tuple[float, float]:
    return (to[0] + (p[0] - pivot[0]) * scale, to[1] + (p[1] - pivot[1]) * scale)


def add_arm_outline(im: Image.Image, width: int = 10) -> Image.Image:
    """孤立生成で輪郭が薄くなりやすい上腕へ、既存パーツと同じ茶色い外枠を足す。"""
    a = (np.asarray(im.getchannel("A")) > 20).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (width * 2 + 1, width * 2 + 1))
    grown = cv2.dilate(a, kernel)
    outline = Image.new("RGBA", im.size, (0, 0, 0, 0))
    color = Image.new("RGBA", im.size, (82, 34, 17, 255))
    outline.paste(color, (0, 0), Image.fromarray(grown))
    outline.alpha_composite(im)
    return outline


def crop_segment(im: Image.Image) -> Image.Image:
    x0, y0, x1, y1 = bbox(alpha(im))
    pad = 8
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def contact_sheet(sheet_path: Path, out: Path) -> None:
    sheet = Image.open(sheet_path).convert("RGBA")
    n = sheet.width // sheet.height
    size = sheet.height
    cols = 10
    rows = math.ceil(n / cols)
    thumb = 128
    contact = Image.new("RGBA", (cols * thumb, rows * thumb), (72, 56, 42, 255))
    for i in range(n):
        frame = sheet.crop((i * size, 0, (i + 1) * size, size)).resize((thumb, thumb), Image.Resampling.LANCZOS)
        contact.alpha_composite(frame, ((i % cols) * thumb, (i // cols) * thumb))
    contact.save(out)


def build(n: int, pickaxe_icon: str | None = None) -> None:
    src = PARTS / f"mole{n}" / "src"
    dst = PARTS / f"mole{n}"
    tpl = json.loads(RIG.read_text(encoding="utf-8"))
    reference = load(src / "ref.png")
    raw_parts = {name: load(src / f"part_{name}.png") for name in ("body", "head")}
    pick_path = src / "part_pickaxe.png"
    if pick_path.exists():
        raw_parts["pickaxe"] = load(pick_path)
    elif not pickaxe_icon:
        raise FileNotFoundError(f"mole{n}: part_pickaxe.png がありません")
    for name, im in raw_parts.items():
        if im.size != (CANVAS, CANVAS):
            raise ValueError(f"mole{n} {name}: {CANVAS}×{CANVAS} が必要です")

    # Qwen Image は多少平行移動することがあるため、基準立ち絵へ重ね直す。
    aligned = {}
    for name, im in raw_parts.items():
        if name == "pickaxe" and pickaxe_icon:
            continue
        dx, dy = translation_to_reference(im, reference, name)
        aligned[name] = translate(im, dx, dy)
    if pickaxe_icon:
        # 立ち絵では柄の大半が手に隠れており、編集生成では柄だけ欠落しやすい。
        # その場合は既存の同画風アイコンをカットアウト用の完全なツルハシ素材として使う。
        icon = load(ROOT / "assets/images/pickaxes" / pickaxe_icon)
        layer = Image.new("RGBA", (CANVAS, CANVAS))
        icon = icon.resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
        layer.alpha_composite(icon)
        aligned["pickaxe"] = layer

    ground_src = estimate_ground(reference)
    neck_src = estimate_neck(aligned["head"])
    ground_dst = tuple(tpl["ground"])
    scale = abs(ground_dst[1] - tpl["neck"][1]) / max(1.0, abs(ground_src[1] - neck_src[1]))
    print(f"mole{n}: ground={ground_src}, neck={neck_src}, scale={scale:.3f}")
    body2 = warp(aligned["body"], scale, 0.0, ground_src, ground_dst)
    head2 = warp(aligned["head"], scale, 0.0, ground_src, ground_dst)
    neck2 = transform_point(neck_src, scale, ground_src, ground_dst)

    # ツルハシは主軸の両端を既存シートの基準位置へ合わせ、構え角度を統一する。
    src_end, src_head = axis_ends(alpha(aligned["pickaxe"]))
    ps, pa, piv, to = similarity(src_end, src_head, TEMPLATE_PICK_END, TEMPLATE_PICK_HEAD)
    pick2 = warp(aligned["pickaxe"], ps, pa, piv, to)
    print(f"mole{n}: pickaxe scale={ps:.3f} angle={pa:.1f}")

    # 腕は水平パーツから関節位置を求め、既存の2腕リグへ入れる。
    segs = [crop_segment(add_arm_outline(load(src / "arm_upper.png"))), crop_segment(load(src / "arm_fore.png"))]
    cw = max(c.size[0] for c in segs)
    ch = max(c.size[1] for c in segs)
    sheet = Image.new("RGBA", (cw * 2, ch * 2))
    arms = []
    for row, spec in enumerate(tpl["arms"]):
        parts = {}
        for col, key in enumerate(("upper", "fore")):
            crop = segs[col]
            j0, j1 = fit_joints(alpha(crop), key, spec["lengths"][col], TARGET_THICKNESS[row][key])
            art = ImageEnhance.Brightness(crop).enhance(0.82) if row == 0 else crop
            sheet.alpha_composite(art, (col * cw, row * ch))
            parts[key] = {"region": [col * cw, row * ch, (col + 1) * cw, (row + 1) * ch],
                          "joints": [[round(j0[0], 1), round(j0[1], 1)], [round(j1[0], 1), round(j1[1], 1)]]}
        arms.append({"grip": spec["grip"], "shoulder": spec["shoulder"], "lengths": spec["lengths"], "bend": spec["bend"], **parts})

    dst.mkdir(parents=True, exist_ok=True)
    body2.save(dst / "part_body.png")
    head2.save(dst / "part_head.png")
    pick2.save(dst / "part_pickaxe.png")
    sheet.save(dst / "arm_segments.png")
    pv = {"neck": [round(neck2[0]), round(neck2[1])], "ground": list(ground_dst), "grips": tpl["grips"], "arms": arms}
    (dst / "pivots.json").write_text(json.dumps(pv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    rig = dst / "rig"
    rig.mkdir(exist_ok=True)
    motion = rig / f"mole{n}_dig.json"
    motion.write_text(MOTION.read_text(encoding="utf-8"), encoding="utf-8")
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/assets/rig_render.py"), str(dst), str(motion), str(rig)], check=True)
    for suffix in ("_sheet.png", ".json"):
        data = (rig / f"mole{n}_dig{suffix}").read_bytes()
        if suffix == ".json":
            data = data.replace(bytes([13, 10]), bytes([10]))
        (OUT / f"mole{n}_dig{suffix}").write_bytes(data)
    contact_sheet(rig / f"mole{n}_dig_sheet.png", dst / "contact.png")
    print(f"mole{n}: {OUT / f'mole{n}_dig_sheet.png'}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mole", type=int)
    parser.add_argument("--pickaxe-icon", help="立ち絵のツルハシの代わりに使う assets/images/pickaxes 内のPNG")
    args = parser.parse_args()
    build(args.mole, args.pickaxe_icon)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
