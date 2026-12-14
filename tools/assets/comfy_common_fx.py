"""ComfyUI/Qwen Image 2.1 で共通エフェクトの不足シートを生成する。"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
import asset_plan  # noqa: E402
import comfy_enemy_fx as enemy_fx  # noqa: E402
from build_assets import write_sheet  # noqa: E402
from comfy_qwen import BASE, generate  # noqa: E402

RAW = ROOT / "_work/raw"
OUT = ROOT / "assets/images/fx"
FX = dict(asset_plan.FX)
COUNT = 4


def clarity_for(description: str) -> str:
    s = description.lower()
    if "dark red menacing aura flame" in s:
        return "The aura is a hollow ring of dark red and black flame around an empty transparent center, with clearly separated flame tongues and visible negative space inside. It must never become a filled circular red blob or solid object. "
    if "sticky swirl" in s:
        return "The slow effect is a thick violet spiral vortex with three distinct spiral ribbons, transparent gaps between the ribbons, and a few heavy dripping goo strands. It must not merge into one filled circular mass. "
    if "forge-fire flash" in s:
        return "The spawn effect is a vertical magical forge-summoning flash: a bright upward doorway of orange light with a thin circular summoning ring at its base and small embers rising. It is not an explosion, fireball, spreading fire or burning object; keep the center open and luminous. "
    if "column of holy light" in s:
        return "The revive effect is a wide translucent vertical beam of warm white-gold light with many separate small feathers drifting around it. The feathers are sparse, distinct and clearly feather-shaped; the light column is soft and hollow, never a dense white plant, spine, rope or solid pillar. "
    if "rising golden ring" in s:
        return "The level-up effect is a thin golden circular ring seen at a slight upward angle, with three clear upward chevron arrow shapes above it and small sparkles. It is not a donut, solid disc, halo over a face, text or number. "
    if "sparkling pop of glitter" in s:
        return "The ore pickup effect is a compact golden-white starburst with several distinct tiny ore or crystal chunks and star sparkles flying outward. Keep it small and crisp; do not create a large opaque white flash that covers a character. "
    if any(word in s for word in ["flame", "fire", "burning", "ember"]):
        return "The flames are self-contained magical fire, continuous bright flame throughout the center, with no hole, no solid object and no source object. "
    if any(word in s for word in ["barrier", "shield", "bubble"]):
        return "The barrier is a hollow transparent bubble with empty space inside, made of thin glowing magical surfaces, with no solid mass and no creature inside. "
    if "speed lines" in s or "radial" in s:
        return "The lines radiate outward from an empty transparent center; do not draw any object at the center. "
    if "confetti" in s:
        return "The confetti pieces themselves are the effect; keep them small, separate and brightly colored. "
    if "glitter" in s or "small stars" in s or "star-shaped glints" in s:
        return "Use a small number of smooth clean star-shaped sparkles with crisp edges; do not use dense glitter noise, grainy speckles or pixel-like dust. "
    return ""


def grid_prompt(key: str, description: str) -> str:
    cols, rows = enemy_fx.grid_layout(COUNT)
    positions = ["top-left", "top-right", "bottom-left", "bottom-right"]
    cells = []
    for index in range(1, COUNT + 1):
        cells.append(f"{positions[index - 1]} cell: keyframe {index}, {enemy_fx.stage_label(index, COUNT)}")
    return (
        "This is an RGBA format image with transparency. "
        f"Create one RGBA sprite-sheet image containing {COUNT} keyframes of the SAME game visual effect "
        f"for a fantasy mining game: {description}. "
        + clarity_for(description)
        + f"Arrange the keyframes in a strict {cols} by {rows} grid of equal rectangular cells, in reading order. "
        + "; ".join(cells) + ". "
        "Every cell must show the same effect identity with exactly consistent colors, outline style, lighting, alignment and canvas position. "
        + "Place the effect's invisible alignment center at the exact center of each cell. Do not draw any marker, dot, object or hole at the center unless the effect itself is made from small pieces there. Do not draw grid lines, cell borders, frames, numbers or labels. "
        + "Do not let the effect cross into neighboring cells. "
        + enemy_fx.element_guard(description)
        + "Every pixel outside the effect itself must have alpha 0. Do not paint any background color, ground plane, floor, fog fill, haze, vignette, rectangular panel or backdrop, even faintly. "
        + "The image has an alpha channel and a transparent background." + enemy_fx.STYLE_COMMON
    )


def bake(key: str) -> Path:
    prefix = f"fxv2_{key}"
    effect = {"id": key, "description_en": FX[key]}
    images = []
    for index in range(1, COUNT + 1):
        path = RAW / f"{prefix}_k{index}.png"
        if not enemy_fx.valid_effect(path):
            raise FileNotFoundError(f"invalid or missing keyframe: {path}")
        cleaned = enemy_fx.clean_effect_frame(path, effect)
        if int((np.asarray(cleaned.getchannel("A")) > 24).sum()) < 20 and index == COUNT and index > 1:
            previous = RAW / f"{prefix}_k{index - 1}.png"
            if enemy_fx.valid_effect(previous):
                enemy_fx.synthesize_final_frame(previous, path)
                cleaned = enemy_fx.clean_effect_frame(path, effect)
        if int((np.asarray(cleaned.getchannel("A")) > 24).sum()) < 20:
            raise ValueError(f"keyframe is empty after alpha cleanup: {path}")
        images.append(cleaned)
    dx, dy = enemy_fx.sequence_alignment(images)
    images = [enemy_fx.shift_image(im, dx, dy) for im in images]
    images = enemy_fx.normalize_scale(images)
    frames = [ImageOps.contain(im, (256, 256), method=Image.Resampling.LANCZOS) for im in images]
    output = OUT / f"{key}_sheet.png"
    write_sheet(output, (256, 256), {"default": {"frames": frames, "fps": 12}})
    return output


def generate_fx(key: str, *, base: str = BASE, force: bool = False, seed: int = 8300, cell_size: int = 512, update_csv: bool = True, attempts: int = 2) -> Path:
    if key not in FX:
        raise KeyError(f"unknown common effect: {key}")
    prefix = f"fxv2_{key}"
    grid_path = RAW / f"{prefix}_grid.png"
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            if force or attempt > 1 or not enemy_fx.valid_effect(grid_path):
                print(f"[{time.strftime('%H:%M:%S')}] fx {key} grid {COUNT}f attempt {attempt}", flush=True)
                generate(base, grid_prompt(key, FX[key]), grid_path, negative=enemy_fx.FX_NEGATIVE, seed=seed + attempt - 1, steps=8,
                         resolution=cell_size, force=True, use_lora=True, lora_strength=0.7, cfg=1.0,
                         timeout=1800, need_alpha=False, width=cell_size * 2, height=cell_size * 2)
            if not enemy_fx.valid_effect(grid_path):
                raise RuntimeError(f"transparent VFX grid validation failed: {grid_path}")
            grid = Image.open(grid_path).convert("RGBA")
            if grid.size != (cell_size * 2, cell_size * 2):
                raise ValueError(f"unexpected grid size: {grid.size}")
            for index in range(COUNT):
                x = (index % 2) * cell_size
                y = (index // 2) * cell_size
                cell_path = RAW / f"{prefix}_k{index + 1}.png"
                inset = max(3, cell_size // 96)
                cell = grid.crop((x + inset, y + inset, x + cell_size - inset, y + cell_size - inset))
                cell = cell.resize((cell_size, cell_size), Image.Resampling.LANCZOS)
                cell.save(cell_path)
                if not enemy_fx.valid_effect(cell_path) and index == COUNT - 1:
                    previous = RAW / f"{prefix}_k{index}.png"
                    if enemy_fx.valid_effect(previous):
                        print(f"synthesize faint final frame {index + 1}", flush=True)
                        enemy_fx.synthesize_final_frame(previous, cell_path)
                if not enemy_fx.valid_effect(cell_path):
                    raise RuntimeError(f"transparent VFX validation failed: grid cell {index + 1}")
            output = bake(key)
            if update_csv:
                enemy_fx.update_asset_list(f"fx_{key}")
            print(f"sheet {output}", flush=True)
            return output
        except Exception as exc:
            last_error = exc
            if attempt >= attempts:
                raise
            print(f"retry {key}: {exc}", flush=True)
    raise RuntimeError(str(last_error))


def missing_effects() -> list[str]:
    return [key for key in FX if not (OUT / f"{key}_sheet.png").exists()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("effect", nargs="?", help="hit など。--next の場合は省略可")
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=8300)
    parser.add_argument("--size", type=int, default=384)
    parser.add_argument("--next", action="store_true")
    parser.add_argument("--no-csv", action="store_true")
    parser.add_argument("--list-missing", action="store_true")
    parser.add_argument("--attempts", type=int, default=2)
    args = parser.parse_args()
    if args.list_missing:
        for key in missing_effects():
            print(key)
        return 0
    key = args.effect
    if args.next:
        missing = missing_effects()
        if not missing:
            print("missing common effects: none")
            return 0
        key = missing[0]
    if not key:
        parser.error("effect id が必要です")
    generate_fx(key, base=args.base, force=args.force, seed=args.seed, cell_size=args.size, update_csv=not args.no_csv, attempts=args.attempts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
