"""ComfyUI/Qwen Image 2.1 でモグラのカットアウト部品を生成する。"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
from comfy_qwen import BASE, generate  # noqa: E402

COMMON = (
    " Output an RGBA PNG with a real alpha channel and a fully transparent background."
    " Hand-drawn 2D game art, thick warm brown outlines, cel shading, exactly matching the reference colors and line weight."
)

PROMPTS = {
    "part_body": (
        "Edit <image1>. Create one cutout animation part layer containing ONLY the mole miner's torso, legs, feet, tail,"
        " belly fur, scarf, clothes and bag. Completely remove the head, helmet, all arms and paws, and the whole pickaxe."
        " Paint in the body areas that were hidden behind the removed arms and pickaxe in the same art style."
        " Keep the remaining body in EXACTLY the same position, scale and orientation on the same square canvas as <image1>."
    ),
    "part_head": (
        "Edit <image1>. Create one cutout animation part layer containing ONLY the mole miner's complete head:"
        " helmet, lamp, face, muzzle, nose, eyes, ears and a small overlapping neck area."
        " Remove the torso, scarf below the neck, arms, paws, legs, feet, tail and the whole pickaxe."
        " Keep the head in EXACTLY the same position, scale and orientation on the same square canvas as <image1>."
    ),
    "part_pickaxe": (
        "Edit <image1>. Create one cutout animation part layer containing ONLY the mole miner's complete pickaxe."
        " Reconstruct the portions of the wooden handle hidden behind the paws and body."
        " Remove the entire mole character and every other object."
        " Keep the pickaxe in EXACTLY the same position, angle and scale on the same square canvas as <image1>."
    ),
    "arm_upper": (
        "Use <image1> only as the character design reference. Draw ONE isolated upper arm of this mole miner for cutout animation."
        " The upper arm lies HORIZONTALLY across the middle of the square canvas, shoulder end rounded on the LEFT and elbow end rounded on the RIGHT."
        " Make the detached piece about 420 pixels wide and 110 pixels tall: slim, gently tapered, straight enough to rotate at the shoulder and elbow."
        " Include only fur and any sleeve belonging to the upper arm. Draw a thick warm brown outer contour, subtle fur tufts and flat cel shading;"
        " do not make a featureless smooth plastic blob. Do not include the paw, torso, head or pickaxe."
    ),
    "arm_fore": (
        "Use <image1> only as the character design reference. Draw ONE isolated forearm with its paw for cutout animation."
        " The forearm lies HORIZONTALLY across the middle of the square canvas, elbow end rounded on the LEFT and paw on the RIGHT."
        " The paw is closed as if gripping a stick, seen from the side. The detached piece is straight enough to rotate at the elbow"
        " and is about 460 pixels wide. Draw a thick warm brown outer contour, subtle fur texture and flat cel shading;"
        " do not make a featureless smooth plastic blob. Do not include the upper arm, torso, head or pickaxe."
    ),
}


def generate_parts(mole: int, *, base: str = BASE, steps: int = 8, force: bool = False, seed: int = 4101, skip_pickaxe: bool = False) -> None:
    src = ROOT / "_work/parts" / f"mole{mole}" / "src"
    ref = src / "ref.png"
    if not ref.exists():
        portrait = ROOT / "assets/images/moles" / f"mole{mole}_portrait.png"
        if not portrait.exists():
            raise FileNotFoundError(f"mole{mole}: ref.png と portrait がありません")
        ref.parent.mkdir(parents=True, exist_ok=True)
        from PIL import Image
        im = Image.open(portrait).convert("RGBA")
        if im.size != (1024, 1024):
            im = im.resize((1024, 1024), Image.Resampling.LANCZOS)
        im.save(ref)
    for index, (name, prompt) in enumerate(PROMPTS.items()):
        if skip_pickaxe and name == "part_pickaxe":
            continue
        dst = src / f"{name}.png"
        print(f"[{time.strftime('%H:%M:%S')}] mole{mole} {name}", flush=True)
        generate(base, prompt + COMMON, dst, seed=seed + index * 17, steps=steps,
                 reference_paths=[ref], resolution=1024, force=force,
                 use_lora=True, lora_strength=0.7, cfg=1.0, timeout=1800)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mole", type=int)
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--steps", type=int, default=8)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=4101)
    parser.add_argument("--skip-pickaxe", action="store_true", help="ツルハシ部品を生成しない（既存アイコンを使う場合）")
    args = parser.parse_args()
    generate_parts(args.mole, base=args.base, steps=args.steps, force=args.force, seed=args.seed, skip_pickaxe=args.skip_pickaxe)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
