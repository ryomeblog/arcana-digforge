"""ゴンタ以外のモグラの採掘モーション（カットアウト 30f）を作る。

ゴンタ（_work/parts/mole1_v2）で確認済みの骨組み（関節・腕の長さ・握り・振り）をそのまま使い、
絵（体・頭・ツルハシ・上腕・前腕）だけを各モグラのものに差し替える。関節は手で測らず画像から求める。

  python tools/assets/mole_parts.py request 2      … codex に部品を描かせる（_work/parts/mole2/src/）
  python tools/assets/mole_parts.py build 2        … ゴンタの骨組みへ合わせて焼き出す（assets/images/moles/mole2_dig_*）
  python tools/assets/mole_parts.py build all

部品の約束（codex への指示）：
- part_body / part_head / part_pickaxe … 元画像 1024×1024 と同じ位置・大きさ（重ねると元画像になる）
- arm_upper … 上腕を水平に置く（左端＝肩、右端＝肘）。arm_fore … 前腕と手（左端＝肘、右端＝柄を握った手）
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_work/raw"
PARTS = ROOT / "_work/parts"
TEMPLATE = PARTS / "mole1_v2"
MOTION = ROOT / "tools/assets/motions/mole_dig.json"
OUT = ROOT / "assets/images/moles"
CANVAS = 1024

PROMPT = """You are preparing a hand-drawn 2D game character (a mole miner) for CUTOUT animation, like Spine used in commercial mobile games.
The attached image ref.png (1024x1024, transparent background) is the character. Make these 5 PART images with your built-in image_gen tool,
each a 1024x1024 PNG with a TRANSPARENT background, in exactly the same art style, colors and line weight as ref.png:

1. part_body.png    - the torso, legs, feet, tail, belly, clothes, scarf, belt and bag, WITHOUT any arms/paws and WITHOUT the pickaxe.
                      Paint in the areas that the arms and pickaxe were hiding. Same position and scale as in ref.png.
2. part_head.png    - the complete head with helmet, lamp/goggles, face and ears (slightly overlapping the neck). Same position and scale as in ref.png.
3. part_pickaxe.png - the pickaxe alone, complete (paint the handle parts hidden by the paws). Same position, angle and scale as in ref.png.
4. arm_upper.png    - ONE upper arm (with its sleeve if the character wears one) lying HORIZONTALLY in the middle of the canvas:
                      the shoulder end on the LEFT, the elbow end on the RIGHT, both ends rounded. About 40% of the canvas wide.
5. arm_fore.png     - ONE forearm with its paw lying HORIZONTALLY in the middle of the canvas: the elbow end on the LEFT (rounded),
                      the paw on the RIGHT, closed as if gripping a stick, seen from the side. About 45% of the canvas wide.

For 1-3, after generating, align each part to ref.png with Python + Pillow so that stacking body, pickaxe, head reproduces the pose of ref.png
(match the outline position and scale; do not leave them centered differently). For 4-5 just save the generated image.
Do NOT read SKILL.md or other docs, do NOT list directories. Save exactly these 5 files in the current directory and reply with their names only."""


# ---------------- codex ----------------

def request(n: int) -> None:
    sys.path.insert(0, str(ROOT / "tools/assets"))
    from run_codex import find_codex  # noqa: E402
    src = PARTS / f"mole{n}" / "src"
    src.mkdir(parents=True, exist_ok=True)
    ref = src / "ref.png"
    Image.open(RAW / f"mole{n}_base.png").convert("RGBA").save(ref)
    codex = find_codex()
    if not codex:
        sys.exit("Codex CLI が見つかりません")
    with (src / "codex.log").open("ab") as log:
        subprocess.run([codex, "exec", "--skip-git-repo-check", "-s", "workspace-write", "-i", str(ref), "-"],
                       input=PROMPT.encode("utf-8"), cwd=src, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
    missing = [f for f in ("part_body", "part_head", "part_pickaxe", "arm_upper", "arm_fore") if not (src / f"{f}.png").exists()]
    print(f"mole{n}: " + ("揃いました" if not missing else f"足りない部品 {missing}"))


# ---------------- 画像からの計測 ----------------

def alpha(im: Image.Image) -> np.ndarray:
    return np.asarray(im.getchannel("A")) > 40


def bbox(a: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(a)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def rel(p, box) -> tuple[float, float]:
    return ((p[0] - box[0]) / (box[2] - box[0]), (p[1] - box[1]) / (box[3] - box[1]))


def at(r, box) -> tuple[float, float]:
    return (box[0] + r[0] * (box[2] - box[0]), box[1] + r[1] * (box[3] - box[1]))


def axis_ends(a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """細長い形の主軸の両端（端の 3% を除いた位置）を (柄尻, 頭) の順で返す。頭＝主軸に直交する広がりが大きい側。"""
    ys, xs = np.nonzero(a)
    pts = np.stack([xs, ys], 1).astype(float)
    c = pts.mean(0)
    u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
    d = vt[0]
    t = (pts - c) @ d
    w = (pts - c) @ vt[1]
    lo, hi = np.percentile(t, 3), np.percentile(t, 97)
    spread_lo = np.ptp(w[t < lo + (hi - lo) * 0.25])
    spread_hi = np.ptp(w[t > hi - (hi - lo) * 0.25])
    e_lo, e_hi = c + d * lo, c + d * hi
    return (e_lo, e_hi) if spread_hi > spread_lo else (e_hi, e_lo)


def similarity(src_a, src_b, dst_a, dst_b):
    """src の2点を dst の2点へ移す相似変換 (scale, angle_deg[画像座標で反時計回り＋], 平行移動) を返す。"""
    sa, sb, da, db = map(np.asarray, (src_a, src_b, dst_a, dst_b))
    vs, vd = sb - sa, db - da
    scale = np.linalg.norm(vd) / np.linalg.norm(vs)
    ang = math.degrees(math.atan2(-(vd[1]), vd[0]) - math.atan2(-(vs[1]), vs[0]))
    return float(scale), float(ang), tuple(sa), tuple(da)


def warp(im: Image.Image, scale: float, ang: float, pivot, to) -> Image.Image:
    """pivot を中心に ang 度（反時計回り）回して scale 倍し、pivot を to に置く（CANVAS の大きさ）。"""
    a = math.radians(ang)
    cos, sin = math.cos(a), math.sin(a)
    # 出力 (x,y) → 入力：to を引き、-ang 回転、1/scale、pivot を足す（y 下向き座標で反時計回り＝ -a の回転行列）
    ia, ib = cos / scale, -sin / scale
    id_, ie = sin / scale, cos / scale
    dx, dy = -to[0], -to[1]
    c = ia * dx + ib * dy + pivot[0]
    f = id_ * dx + ie * dy + pivot[1]
    return im.transform((CANVAS, CANVAS), Image.Transform.AFFINE, (ia, ib, c, id_, ie, f), resample=Image.Resampling.BICUBIC)


def segment_joints(a: np.ndarray, inset: float = 0.42) -> tuple[tuple[float, float], tuple[float, float]]:
    """水平に置いた腕の部品の関節（左端・右端から太さ×inset 内側、その列の太さの中央）。"""
    x0, y0, x1, y1 = bbox(a)
    th = y1 - y0
    pts = []
    for x in (x0 + th * inset, x1 - th * inset):
        col = np.nonzero(a[:, int(round(x))])[0]
        pts.append((float(x), float((col.min() + col.max()) / 2) if col.size else float((y0 + y1) / 2)))
    return pts[0], pts[1]


def thickness(a: np.ndarray, j0, j1) -> float:
    """関節を結ぶ線に直角な方向の、部品の厚み（px）。"""
    v = np.subtract(j1, j0, dtype=float)
    v /= np.linalg.norm(v)
    ys, xs = np.nonzero(a)
    t = (np.stack([xs, ys], 1) - np.asarray(j0)) @ np.array([-v[1], v[0]])
    return float(t.max() - t.min())


def column_mid(a: np.ndarray, x: float) -> tuple[float, float]:
    col = np.nonzero(a[:, int(round(x))])[0]
    if col.size:
        return float(x), float((col.min() + col.max()) / 2)
    _, y0, _, y1 = bbox(a)
    return float(x), float((y0 + y1) / 2)


def fit_joints(a: np.ndarray, key: str, length: float, target: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """描き上がりの太さがゴンタと同じ（target px）になるよう関節の間隔を決める。
    上腕は肩側、前腕は手側（手のひらの中心＝握る点）を固定して、もう一方の関節を内側へ寄せる。"""
    j0, j1 = segment_joints(a)
    src = thickness(a, j0, j1)
    span = j1[0] - j0[0]
    jd = min(span, max(span * 0.45, length * src / max(1.0, target)))
    if key == "upper":
        return j0, column_mid(a, j0[0] + jd)
    x0, y0, x1, y1 = bbox(a)
    hand = column_mid(a, x1 - (y1 - y0) * 0.5)
    return column_mid(a, hand[0] - jd), hand


def template_thickness(tpl: dict) -> list[dict]:
    """ゴンタの腕が描き上がりで何 px の太さか（腕ごと・部位ごと）。"""
    sheet = Image.open(TEMPLATE / "arm_segments.png").convert("RGBA")
    out = []
    for spec in tpl["arms"]:
        d = {}
        for i, key in enumerate(("upper", "fore")):
            a = alpha(sheet.crop(spec[key]["region"]))
            j0, j1 = spec[key]["joints"]
            d[key] = thickness(a, j0, j1) * spec["lengths"][i] / math.dist(j0, j1)
        out.append(d)
    return out


# ---------------- 焼き出し ----------------

def build(n: int) -> None:
    src = PARTS / f"mole{n}" / "src"
    dst = PARTS / f"mole{n}"
    tpl = json.loads((TEMPLATE / "pivots.json").read_text(encoding="utf-8"))
    load = lambda p: Image.open(p).convert("RGBA")  # noqa: E731
    g_body, g_head, g_pick = load(TEMPLATE / "part_body.png"), load(TEMPLATE / "part_head.png"), load(TEMPLATE / "part_pickaxe.png")
    body, head, pick = load(src / "part_body.png"), load(src / "part_head.png"), load(src / "part_pickaxe.png")
    for im in (body, head, pick):
        if im.size != (CANVAS, CANVAS):
            raise ValueError(f"mole{n}: 部品は {CANVAS}×{CANVAS} が必要です")

    # 体と頭：足元と首を、ゴンタの足元と首へ合わせる（体と頭の相対位置は codex の位置合わせを信じる）
    gb, gh = bbox(alpha(g_body)), bbox(alpha(g_head))
    mb, mh = bbox(alpha(body)), bbox(alpha(head))
    g_ground, g_neck = tuple(tpl["ground"]), tuple(tpl["neck"])
    m_ground = at(rel(g_ground, gb), mb)
    m_neck = at(rel(g_neck, gh), mh)
    s = abs(g_ground[1] - g_neck[1]) / max(1.0, abs(m_ground[1] - m_neck[1]))
    body2 = warp(body, s, 0.0, m_ground, g_ground)
    head2 = warp(head, s, 0.0, m_ground, g_ground)
    neck2 = (g_ground[0] + (m_neck[0] - m_ground[0]) * s, g_ground[1] + (m_neck[1] - m_ground[1]) * s)

    # ツルハシ：柄尻と頭を、ゴンタのツルハシの柄尻と頭へ合わせる（握り位置はゴンタと同じになる）
    ge, gt = axis_ends(alpha(g_pick))
    me, mt = axis_ends(alpha(pick))
    ps, pa, piv, to = similarity(me, mt, ge, gt)
    pick2 = warp(pick, ps, pa, piv, to)

    # 腕：上腕・前腕を2組（奥の腕は少し暗く）。関節は水平に置いた部品の両端から求める
    up, fo = load(src / "arm_upper.png"), load(src / "arm_fore.png")
    segs = []
    for im in (up, fo):
        x0, y0, x1, y1 = bbox(alpha(im))
        pad = 8
        crop = im.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
        segs.append(crop)
    cw = max(c.size[0] for c in segs)
    ch = max(c.size[1] for c in segs)
    target = template_thickness(tpl)
    sheet = Image.new("RGBA", (cw * 2, ch * 2))
    dark = lambda im: ImageEnhance.Brightness(im).enhance(0.82)  # noqa: E731
    arms = []
    for row, spec in enumerate(tpl["arms"]):  # 0: 奥（上の握り）1: 手前（下の握り）
        parts = {}
        for col, key in enumerate(("upper", "fore")):
            crop = segs[col]
            j0, j1 = fit_joints(alpha(crop), key, spec["lengths"][col], target[row][key])
            art = dark(crop) if row == 0 else crop
            sheet.alpha_composite(art, (col * cw, row * ch))
            parts[key] = {"region": [col * cw, row * ch, (col + 1) * cw, (row + 1) * ch],
                          "joints": [[round(j0[0], 1), round(j0[1], 1)], [round(j1[0], 1), round(j1[1], 1)]]}
        arms.append({"grip": spec["grip"], "shoulder": spec["shoulder"], "lengths": spec["lengths"], "bend": spec["bend"], **parts})

    dst.mkdir(parents=True, exist_ok=True)
    body2.save(dst / "part_body.png")
    head2.save(dst / "part_head.png")
    pick2.save(dst / "part_pickaxe.png")
    sheet.save(dst / "arm_segments.png")
    pv = {"neck": [round(neck2[0]), round(neck2[1])], "ground": list(g_ground), "grips": tpl["grips"], "arms": arms}
    (dst / "pivots.json").write_text(json.dumps(pv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 焼き出し（rig_render）→ assets/images/moles/moleN_dig_sheet.png / .json
    rig = dst / "rig"
    motion = rig / f"mole{n}_dig.json"
    rig.mkdir(exist_ok=True)
    motion.write_text(MOTION.read_text(encoding="utf-8"), encoding="utf-8")
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/assets/rig_render.py"), str(dst), str(motion), str(rig)], check=True)
    for suffix in ("_sheet.png", ".json"):
        (OUT / f"mole{n}_dig{suffix}").write_bytes((rig / f"mole{n}_dig{suffix}").read_bytes())
    _contact(n, rig / f"mole{n}_dig_sheet.png", dst / "contact.png")
    print(f"mole{n}: {OUT / f'mole{n}_dig_sheet.png'}")


def _contact(n: int, sheet_path: Path, out: Path) -> None:
    sheet = Image.open(sheet_path).convert("RGBA")
    size = sheet.size[1]
    picks = [0, 4, 7, 10, 14, 17, 20, 25]
    im = Image.new("RGBA", (size * len(picks), size), (70, 55, 40, 255))
    for i, f in enumerate(picks):
        im.alpha_composite(sheet.crop((f * size, 0, (f + 1) * size, size)), (i * size, 0))
    im.save(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["request", "build"])
    ap.add_argument("mole", help="2〜8 または all")
    a = ap.parse_args()
    ids = range(2, 9) if a.mole == "all" else [int(a.mole)]
    for n in ids:
        if a.cmd == "request":
            request(n)
        elif (PARTS / f"mole{n}" / "src" / "arm_fore.png").exists():
            build(n)
        else:
            print(f"mole{n}: 部品がまだありません（request を先に）")


if __name__ == "__main__":
    main()
