"""自陣の出撃ゲート開閉シートを ComfyUI/Qwen Image 2.1 で生成する。"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

from PIL import Image, ImageOps

import comfy_enemy_fx
from build_assets import write_sheet
from comfy_qwen import BASE, generate

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_work" / "raw"
OUT = ROOT / "assets" / "images" / "bases"
COUNT = 4
CELL = 384

PROMPT = """Create a single PNG image containing a precise 2x2 grid of four animation keyframes, arranged left-to-right then top-to-bottom. Each cell shows the SAME small arched metal furnace gate from a cozy dwarven forge tower, using <image1> only as the shape, color and line-style reference. Important: draw ONLY the metal portcullis-like barred gate, the warm orange furnace glow directly behind it, and a few tiny embers. Do not draw the stone wall, roof, cart, rails, tools or any other part of the building. Every cell has a fully transparent background.
Keyframe 1 (top-left): the barred gate is fully closed over the glowing furnace mouth.
Keyframe 2 (top-right): the same barred gate has slid upward by one third, more warm light spills out.
Keyframe 3 (bottom-left): the gate is almost fully raised, only its top edge remains, bright orange glow and small embers are visible.
Keyframe 4 (bottom-right): the gate is sliding down again and is about two thirds closed.
Preserve exactly the same proportions, outline weight, colors, centered position and bottom alignment in all four cells. Hand-drawn 2D game art, thick warm brown outlines, cel shading, polished commercial mobile-game quality. No text, no border, no grid lines, no extra objects."""


def prepare_reference() -> Path:
    source = OUT / "home_normal.png"
    ref = RAW / "home_gate_reference.png"
    im = Image.open(source).convert("RGBA")
    crop = im.crop((165, 455, 300, 670))
    canvas = Image.new("RGBA", (768, 768), (0, 0, 0, 0))
    crop = ImageOps.contain(crop, (525, 750), Image.Resampling.LANCZOS)
    canvas.alpha_composite(crop, ((768 - crop.width) // 2, (768 - crop.height) // 2))
    ref.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(ref)
    return ref


def make(*, force: bool = False, seed: int = 9700, update_csv: bool = True) -> Path:
    output = OUT / "home_gate_sheet.png"
    if output.exists() and not force:
        print(f"skip {output}")
        return output
    reference = prepare_reference()
    grid_path = RAW / "home_gate_grid.png"
    print(f"[{time.strftime('%H:%M:%S')}] home gate grid", flush=True)
    generate(BASE, PROMPT, grid_path, negative=comfy_enemy_fx.FX_NEGATIVE, seed=seed, steps=8,
             reference_paths=[reference], resolution=768, force=True, use_lora=True, lora_strength=0.7,
             cfg=1.0, timeout=1800, width=CELL * 2, height=CELL * 2)
    grid = Image.open(grid_path).convert("RGBA")
    if grid.size != (CELL * 2, CELL * 2):
        # TextEncode 側の基準解像度で出力が変わっても、セル比率だけは保って読む。
        if grid.width != grid.height:
            raise ValueError(f"unexpected gate grid size: {grid.size}")
        cell_size = grid.width // 2
    else:
        cell_size = CELL
    frames = []
    for index in range(COUNT):
        x = (index % 2) * cell_size
        y = (index // 2) * cell_size
        inset = max(3, cell_size // 96)
        cell = grid.crop((x + inset, y + inset, x + cell_size - inset, y + cell_size - inset))
        frames.append(comfy_enemy_fx.clean_alpha(cell).resize((256, 256), Image.Resampling.LANCZOS))
        frames[-1].save(RAW / f"home_gate_k{index + 1}.png")
    write_sheet(output, (256, 256), {"default": {"frames": frames, "fps": 10}})
    if update_csv:
        comfy_enemy_fx.update_asset_list("home_gate")
    print(f"sheet {output}", flush=True)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=9700)
    args = parser.parse_args()
    make(force=args.force, seed=args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
