"""敵拠点 S06〜S10 の損傷・破壊差分を ComfyUI/Qwen Image 2.1 で生成する。"""
from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path

import numpy as np
from PIL import Image

import comfy_enemy_fx
from comfy_qwen import BASE, generate

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_work" / "raw"
OUT = ROOT / "assets" / "images" / "bases"
STAGES = ["S06", "S07", "S08", "S09", "S10"]
SIZE = (512, 768)

PROMPTS = {
    "damaged": (
        "Edit <image1>. Keep the exact same hand-drawn cartoon enemy fortress, camera angle, proportions, palette, outline style, lighting and position. "
        "Show battle damage without redesigning it: cracked stone, broken battlements, chipped towers, tattered banners, scorch marks, a few collapsed chunks, dim or broken windows. "
        "The fortress must remain standing and clearly recognizable as the same building. Fully transparent background, no ground, no smoke plume covering the silhouette, no text."
    ),
    "destroyed": (
        "Edit <image1>. Keep the exact same hand-drawn cartoon enemy fortress design, palette, outline style, lighting and footprint, but show it after destruction: "
        "the upper towers have collapsed, the fortress is a low broken ruin with rubble, cracked walls, fallen banners and dim embers. "
        "Keep it centered with the same bottom position and general width so it can replace the original sprite in game. Fully transparent background, no ground plane, no text."
    ),
}


def alpha_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    data = np.asarray(im.convert("RGBA"))
    alpha = data[:, :, 3].copy()
    alpha[alpha < 20] = 0
    ys, xs = np.where(alpha > 0)
    if len(xs) == 0:
        raise ValueError("empty alpha")
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def clean_and_normalize(source: Path, reference: Path, output: Path) -> None:
    """透過ヘイズを落とし、基準画像と中心x・下端・幅をそろえて 512x768 に収める。"""
    ref = Image.open(reference).convert("RGBA")
    im = Image.open(source).convert("RGBA")
    data = np.asarray(im).copy()
    data[:, :, 3][data[:, :, 3] < 24] = 0
    im = Image.fromarray(data, "RGBA")
    rb = alpha_bbox(ref)
    ob = alpha_bbox(im)
    obj = im.crop(ob)
    ref_w = rb[2] - rb[0]
    obj_w = max(1, ob[2] - ob[0])
    scale = ref_w / obj_w
    new_size = (max(1, round(obj.width * scale)), max(1, round(obj.height * scale)))
    obj = obj.resize(new_size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    ref_cx = (rb[0] + rb[2]) / 2.0
    x = round(ref_cx - obj.width / 2.0)
    y = rb[3] - obj.height
    canvas.alpha_composite(obj, (x, y))
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)


def make(stage: str, variant: str, *, force: bool = False, seed: int = 9400) -> Path:
    reference = OUT / f"enemy_{stage}_normal.png"
    output = OUT / f"enemy_{stage}_{variant}.png"
    raw = RAW / f"basev2_{stage}_{variant}.png"
    if output.exists() and not force:
        print(f"skip {output}")
        return output
    index = STAGES.index(stage) * 10 + (1 if variant == "damaged" else 2)
    print(f"[{time.strftime('%H:%M:%S')}] {stage} {variant}", flush=True)
    generate(BASE, PROMPTS[variant], raw, seed=seed + index * 113, steps=8, reference_paths=[reference],
             resolution=768, force=True, use_lora=True, lora_strength=0.7, cfg=1.0, timeout=1800)
    clean_and_normalize(raw, reference, output)
    print(f"image {output}", flush=True)
    return output


def update_rows() -> None:
    for stage in STAGES:
        if (OUT / f"enemy_{stage}_damaged.png").exists() and (OUT / f"enemy_{stage}_destroyed.png").exists():
            comfy_enemy_fx.update_asset_list(f"base_enemy_{stage}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=STAGES)
    parser.add_argument("--variant", choices=["damaged", "destroyed"])
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=9400)
    args = parser.parse_args()
    stages = [args.stage] if args.stage else STAGES
    variants = [args.variant] if args.variant else ["damaged", "destroyed"]
    for stage in stages:
        for variant in variants:
            make(stage, variant, force=args.force, seed=args.seed)
    update_rows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
