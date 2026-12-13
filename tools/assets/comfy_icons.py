"""残りの UI アイコンと C28 素材アイコンを ComfyUI/Qwen Image 2.1 で生成する。"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

import comfy_enemy_fx
from comfy_qwen import BASE, generate

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_work" / "raw"
UI_OUT = ROOT / "assets" / "images" / "ui" / "icons"
MAT_OUT = ROOT / "assets" / "images" / "items" / "materials"
CELL = 256

ICONS = [
    ("gold", "a shiny gold coin with a small pickaxe emblem embossed, no letters"),
    ("gem_ct", "a small brass stopwatch with a tiny glowing blue gem face, a cooldown timer icon, no numbers"),
    ("hp", "a polished red heart-shaped crystal with warm highlights"),
    ("atk", "a crossed silver sword and small pickaxe with warm brown handles"),
    ("exp", "a glowing blue five-point star crystal with tiny sparkles"),
    ("stamina", "a green leaf-shaped energy drop with a bright center"),
    ("rebirth", "a circular arrow made of golden light around a tiny cute mole silhouette, no text"),
    ("C28", "a faceted star-shaped core crystal: luminous pale-blue starlight inside a golden star lattice, matching a fantasy golem material icon"),
]

PROMPT = """Create a single PNG image containing a precise 4x2 grid of eight separate hand-drawn game icons, arranged left-to-right then top-to-bottom. Every cell is 256x256 pixels, with one centered icon per cell and a fully transparent background. Do not draw grid lines, borders, shadows on a background, text, letters or numbers.
Top row:
1. a shiny gold coin with a small pickaxe emblem embossed, no letters.
2. a small brass stopwatch with a tiny glowing blue gem face, a cooldown timer icon, no numbers.
3. a polished red heart-shaped crystal with warm highlights.
4. a crossed silver sword and small pickaxe with warm brown handles.
Bottom row:
5. a glowing blue five-point star crystal with tiny sparkles.
6. a green leaf-shaped energy drop with a bright center.
7. a circular arrow made of golden light around a tiny cute mole silhouette.
8. a faceted star-shaped core crystal: luminous pale-blue starlight inside a golden star lattice.
All icons must share the same polished commercial mobile-game style: thick warm brown outlines, cel shading, saturated colors, lighting from top-left, cute readable silhouettes, high detail, transparent PNG alpha."""


def alpha_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    data = np.asarray(im.convert("RGBA"))
    alpha = data[:, :, 3].copy()
    alpha[alpha < 20] = 0
    ys, xs = np.where(alpha > 0)
    if len(xs) == 0:
        raise ValueError("empty alpha")
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def normalize_icon(cell: Image.Image) -> Image.Image:
    cell = comfy_enemy_fx.clean_alpha(cell)
    box = alpha_bbox(cell)
    obj = cell.crop(box)
    obj = ImageOps.contain(obj, (112, 112), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    out.alpha_composite(obj, ((128 - obj.width) // 2, (128 - obj.height) // 2))
    return out


def output_path(key: str) -> Path:
    return MAT_OUT / "C28.png" if key == "C28" else UI_OUT / f"{key}.png"


def asset_id(key: str) -> str:
    return "mat_C28" if key == "C28" else f"icon_{key}"


def make(*, force: bool = False, seed: int = 9900, attempts: int = 2) -> list[Path]:
    outputs = [output_path(key) for key, _ in ICONS]
    if all(p.exists() for p in outputs) and not force:
        print("skip icons")
        return outputs
    grid_path = RAW / "icon_batch_grid.png"
    last_error: Exception | None = None
    for attempt in range(max(1, attempts)):
        try:
            print(f"[{time.strftime('%H:%M:%S')}] icon grid attempt {attempt + 1}", flush=True)
            generate(BASE, PROMPT, grid_path, negative=comfy_enemy_fx.FX_NEGATIVE, seed=seed + attempt * 101,
                     steps=8, resolution=1024, force=True, use_lora=True, lora_strength=0.7, cfg=1.0,
                     timeout=1800, width=CELL * 4, height=CELL * 2)
            grid = Image.open(grid_path).convert("RGBA")
            if grid.size != (CELL * 4, CELL * 2):
                raise ValueError(f"unexpected icon grid size: {grid.size}")
            made = []
            for index, (key, _description) in enumerate(ICONS):
                x = (index % 4) * CELL
                y = (index // 4) * CELL
                inset = 4
                cell = grid.crop((x + inset, y + inset, x + CELL - inset, y + CELL - inset))
                cell = cell.resize((CELL, CELL), Image.Resampling.LANCZOS)
                cell.save(RAW / f"icon_{key}_raw.png")
                icon = normalize_icon(cell)
                out = output_path(key)
                out.parent.mkdir(parents=True, exist_ok=True)
                icon.save(out)
                made.append(out)
                comfy_enemy_fx.update_asset_list(asset_id(key))
            print("icons " + ", ".join(str(p) for p in made), flush=True)
            return made
        except Exception as exc:
            last_error = exc
            print(f"retry icons: {exc}", flush=True)
    raise RuntimeError(str(last_error))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=9900)
    args = parser.parse_args()
    make(force=args.force, seed=args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
