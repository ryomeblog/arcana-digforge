"""ComfyUI/Qwen Image 2.1 で敵の不足エフェクトを生成し、シートへ焼き出す。"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
from comfy_qwen import BASE, alpha_stats, generate  # noqa: E402
from build_assets import write_sheet  # noqa: E402

RAW = ROOT / "_work/raw"
OUT = ROOT / "assets/images/fx/enemies"
ASSET_LIST = ROOT / "docs/ASSET_LIST.csv"
COMMON = (
    " Output an RGBA PNG with a real alpha channel and a fully transparent background."
    " The visual effect is isolated: no enemy, no character, no weapon, no ground, no scenery, no text."
    " Center the effect's anchor point at the exact center of the square canvas, with transparent margin around it."
    " Hand-drawn anime game VFX, clean colored outlines only where appropriate, clean cel shading,"
    " polished commercial mobile-game quality, consistent with a fantasy mining game."
)
PHASE_EN = {"charge": "wind-up / charging", "main": "the main body of the move", "impact": "the moment of impact", "linger": "the lingering after-effect"}


def keyframe_count(frames: int) -> int:
    return 4 if frames <= 16 else 5 if frames <= 26 else 6


def stage_label(index: int, count: int) -> str:
    if index == 1:
        return "at its very start, small and just appearing"
    if index == count:
        return "fading and dissipating, much weaker and partly dissolved"
    if index <= count * 0.5:
        return "growing and travelling"
    return "at full strength"


def load_design(enemy_id: str) -> dict:
    designs = json.loads((ROOT / "data/enemy_designs.json").read_text(encoding="utf-8"))
    for enemy in designs:
        if enemy["id"] == enemy_id:
            return enemy
    raise KeyError(f"enemy design not found: {enemy_id}")


def effect_design(enemy: dict, effect_id: str) -> dict:
    for effect in enemy.get("effects", []):
        if effect["id"] == effect_id:
            return effect
    raise KeyError(f"effect not found: {enemy['id']} {effect_id}")


def valid_effect(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        lo, hi, transparent = alpha_stats(path)
    except Exception:
        return False
    # VFXは小さな火花だけのフレームもある。不透明背景だけは厳しく弾き、薄い残滓は焼き出し時に落とす。
    return lo == 0 and hi > 0 and 0.03 < transparent < 0.999


def prompts(enemy: dict, effect: dict, count: int) -> list[str]:
    what = (
        f"{effect['description_en']} (layer: {effect['layer']}, anchored at: {effect['anchor']}, "
        f"phase: {PHASE_EN.get(effect.get('phase', 'main'), 'main')})"
    )
    first = (
        f"Game visual effect for the attack of the enemy '{enemy['name']}' (it faces right), keyframe 1 of {count}: "
        f"{what}, {stage_label(1, count)}."
    )
    result = [first + COMMON]
    for index in range(2, count + 1):
        result.append(
            "Edit <image1>. Create keyframe "
            f"{index} of {count} of the SAME visual effect: {what}. The effect is now {stage_label(index, count)}. "
            "Preserve the exact style, color palette, outline color, line weight, lighting, shape language, anchor point, canvas position and approximate scale of <image1>. "
            "Do not turn it into a different effect." + COMMON
        )
    return result


def clean_alpha(im: Image.Image) -> Image.Image:
    """Qwen が残す alpha 1〜数%の色付きヘイズを落とし、輪郭の半透明は残す。"""
    im = im.convert("RGBA")
    data = np.asarray(im).copy()
    data[:, :, 3] = np.where(data[:, :, 3] < 24, 0, data[:, :, 3])
    return Image.fromarray(data, "RGBA")


def bake(enemy_id: str, effect: dict, count: int) -> Path:
    prefix = f"enemyv2_{enemy_id}_fx_{effect['id']}"
    images = []
    for index in range(1, count + 1):
        path = RAW / f"{prefix}_k{index}.png"
        if not valid_effect(path):
            raise FileNotFoundError(f"invalid or missing keyframe: {path}")
        cleaned = clean_alpha(Image.open(path))
        if int((np.asarray(cleaned.getchannel("A")) > 24).sum()) < 20:
            raise ValueError(f"keyframe is empty after alpha cleanup: {path}")
        images.append(cleaned)
    size = images[0].size
    if any(im.size != size for im in images):
        raise ValueError("related effect frames must use the same source canvas")
    frames = [ImageOps.contain(im, (256, 256), method=Image.Resampling.LANCZOS) for im in images]
    output = OUT / f"{enemy_id}_{effect['id']}_sheet.png"
    write_sheet(output, (256, 256), {"default": {"frames": frames, "fps": 12}})
    return output


def update_asset_list(asset_id: str) -> None:
    with ASSET_LIST.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
        fields = rows[0].keys()
    for row in rows:
        if row["asset_id"] == asset_id:
            row["status"] = "作成済み"
            row["tool"] = "ComfyUI/Qwen Image 2.1"
            if "ComfyUI/Qwen Image 2.1" not in row.get("notes", ""):
                row["notes"] = (row.get("notes", "") + "; ComfyUI/Qwen Image 2.1").strip("; ")
    with ASSET_LIST.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def generate_effect(enemy_id: str, effect_id: str, *, base: str = BASE, force: bool = False, seed: int = 7300, size: int = 1024) -> Path:
    enemy = load_design(enemy_id)
    effect = effect_design(enemy, effect_id)
    count = keyframe_count(int(effect["frames"]))
    prefix = f"enemyv2_{enemy_id}_fx_{effect_id}"
    texts = prompts(enemy, effect, count)
    for index, prompt in enumerate(texts, 1):
        dst = RAW / f"{prefix}_k{index}.png"
        if valid_effect(dst) and not force:
            print(f"skip {dst}", flush=True)
            continue
        refs = [] if index == 1 else [RAW / f"{prefix}_k1.png"]
        print(f"[{time.strftime('%H:%M:%S')}] {enemy_id} {effect_id} k{index}/{count}", flush=True)
        generate(base, prompt, dst, seed=seed, steps=8,
                 reference_paths=refs, resolution=size, force=True,
                 use_lora=True, lora_strength=0.7, cfg=1.0, timeout=1800,
                 need_alpha=False, width=size, height=size)
        if not valid_effect(dst):
            raise RuntimeError(f"transparent VFX validation failed: {dst}")
    output = bake(enemy_id, effect, count)
    update_asset_list(f"enemy_{enemy_id}_fx_{effect_id}")
    print(f"sheet {output}", flush=True)
    return output


def missing_effects() -> list[tuple[str, str]]:
    designs = json.loads((ROOT / "data/enemy_designs.json").read_text(encoding="utf-8"))
    result = []
    for enemy in designs:
        for effect in enemy.get("effects", []):
            if not (OUT / f"{enemy['id']}_{effect['id']}_sheet.png").exists():
                result.append((enemy["id"], effect["id"]))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("enemy", nargs="?", help="E01 など。--next の場合は省略可")
    parser.add_argument("effect", nargs="?", help="effect id")
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=7300)
    parser.add_argument("--size", type=int, default=1024, help="生成キャンバスの一辺（最終セルは256px）")
    parser.add_argument("--next", action="store_true", help="未作成の先頭を生成")
    parser.add_argument("--list-missing", action="store_true")
    args = parser.parse_args()
    if args.list_missing:
        for enemy_id, effect_id in missing_effects():
            print(enemy_id, effect_id)
        return 0
    enemy_id, effect_id = args.enemy, args.effect
    if args.next:
        missing = missing_effects()
        if not missing:
            print("missing enemy effects: none")
            return 0
        enemy_id, effect_id = missing[0]
    if not enemy_id or not effect_id:
        parser.error("enemy と effect id が必要です")
    generate_effect(enemy_id, effect_id, base=args.base, force=args.force, seed=args.seed, size=args.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
