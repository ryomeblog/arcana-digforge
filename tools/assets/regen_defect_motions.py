"""DF-ART-11/12/13: 構造的欠陥(二重化・反射・破断)を持つモーションの再生成ドライバー。
単一モーション2x2生成を、二重化検出を追加した検証付きでリトライする。
使い方: python tools/assets/regen_defect_motions.py G49 walk attack_eternal_stomp ...
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image

import comfy_unit_actions as cua


def doubling_error(path: Path) -> str | None:
    """セル内に大型ブロブが上下2つ以上ある場合は二重化/反射とみなす。"""
    try:
        im = cua.clean_character_alpha(Image.open(path).convert("RGBA"))
        data = np.asarray(im)
        alpha = (data[:, :, 3] > 40).astype(np.uint8)
    except Exception:
        return None
    try:
        import cv2
        n, labels, stats, centroids = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    except Exception:
        return None
    if n < 2:
        return None
    areas = stats[1:, 4]
    big = [(areas[i], centroids[i + 1], stats[i + 1]) for i in range(len(areas)) if areas[i] > alpha.size * 0.02]
    if len(big) < 2:
        return None
    big.sort(key=lambda b: -b[0])
    largest = big[0][0]
    main = big[0]
    for area, cent, st in big[1:]:
        if area < largest * 0.35:
            continue
        dy = abs(cent[1] - main[1][1])
        dx = abs(cent[0] - main[1][0])
        # 垂直方向に大きく離れ、水平は近い→上下二重化/反射の典型
        if dy > im.height * 0.18 and dx < im.width * 0.30:
            return f"doubled vertically stacked blobs (areas {largest}/{area}, dy {dy:.0f})"
    return None


_orig_valid = cua.valid_motion_cell


def strict_valid(path: Path, motion_id: str, index: int, *, check_edges: bool = True) -> bool:
    if not _orig_valid(path, motion_id, index, check_edges=check_edges):
        return False
    err = doubling_error(path)
    if err and not (motion_id in ("death", "spawn") or "evade" in motion_id):
        print(f"reject doubled cell: {err}", flush=True)
        return False
    return True


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 2:
        print("usage: regen_defect_motions.py UNIT motion...")
        return 1
    unit = args[0]
    cua.valid_motion_cell = strict_valid
    ok = []
    ng = []
    for motion in args[1:]:
        try:
            cua.make_motion(unit, motion, force=True, attempts=3, seed=16000 + int(time.time()) % 997)
            ok.append(motion)
        except Exception as exc:
            print(f"FAILED {unit} {motion}: {exc}", flush=True)
            ng.append(motion)
    print(f"done {unit}: ok={ok} ng={ng}", flush=True)
    return 0 if not ng else 1


if __name__ == "__main__":
    sys.exit(main())
