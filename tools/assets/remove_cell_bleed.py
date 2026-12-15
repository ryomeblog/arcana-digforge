"""セル跨ぎ断片の除去。

生成グリッドの行分割で、隣接行のキャラクターの断片がセル下端/上端に
混入することがある。断片は主対象と接続していない小さなアルファ成分で、
セル端に接しているという特徴を持つ。主成分に接続していない小成分のうち
セル上下端に接するものを除去する。

使い方:
    python tools/assets/remove_cell_bleed.py <unit> <motion> [<motion>...]
"""
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import numpy as np
from PIL import Image

try:
    from scipy import ndimage
except ImportError:  # フォールバック: 簡易ラベリングは重いので scipy 必須とする
    print("scipy が必要です: pip install scipy")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent.parent
WORK = ROOT / "_work" / "unit_actions"

# セル端からこの幅以内に接する断片を対象とする
EDGE_BAND = 24
# 主成分に対する面積比がこの値以下の断片のみ除去(武器やオーブ等の正当な
# 離れ部品を消さないため)
MAX_FRAGMENT_RATIO = 0.15


def clean_cell(cell: Image.Image) -> tuple[Image.Image, int]:
    arr = np.array(cell)
    alpha = arr[:, :, 3]
    mask = alpha > 40
    if not mask.any():
        return cell, 0
    labels, count = ndimage.label(mask, structure=np.ones((3, 3)))
    if count <= 1:
        return cell, 0
    sizes = ndimage.sum(mask, labels, range(1, count + 1))
    main = int(np.argmax(sizes)) + 1
    main_size = float(sizes[main - 1])
    h, w = mask.shape
    remove = np.zeros_like(mask)
    removed = 0
    for label in range(1, count + 1):
        if label == main:
            continue
        if sizes[label - 1] > main_size * MAX_FRAGMENT_RATIO:
            continue
        comp = labels == label
        ys, xs = np.nonzero(comp)
        touches_top = ys.min() < EDGE_BAND
        touches_bottom = ys.max() >= h - EDGE_BAND
        # セル跨ぎ断片は水平切断されるため横長帯状。オーブ等の正当な
        # 離れ部品を消さないよう幅対高さ比2以上を条件とする
        bw = xs.max() - xs.min() + 1
        bh = ys.max() - ys.min() + 1
        # 下端に接する断片は行切断由来の可能性が高いため比条件を緩める
        ratio_need = 1.5 if touches_bottom else 2.0
        wide_slice = bw >= bh * ratio_need and bw >= 24
        if (touches_top or touches_bottom) and wide_slice:
            remove |= comp
            removed += 1
    if not remove.any():
        return cell, 0
    arr[:, :, 3] = np.where(remove, 0, arr[:, :, 3])
    return Image.fromarray(arr), removed


def clean_strip(unit: str, motion: str) -> int:
    path = WORK / unit / f"{motion}_sheet.png"
    if not path.exists():
        print(f"missing {path}")
        return 0
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    cw = w // 4
    total = 0
    cells = []
    for c in range(4):
        cell = img.crop((c * cw, 0, (c + 1) * cw, h))
        cleaned, n = clean_cell(cell)
        cells.append(cleaned)
        total += n
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for c, cell in enumerate(cells):
        out.paste(cell, (c * cw, 0), cell)
    # バックアップを残して上書き
    bak = path.with_suffix(".png.bleedbak")
    if not bak.exists():
        bak.write_bytes(path.read_bytes())
    out.save(path)
    print(f"{unit}/{motion}: removed {total} fragments")
    return total


if __name__ == "__main__":
    unit = sys.argv[1]
    for motion in sys.argv[2:]:
        clean_strip(unit, motion)
