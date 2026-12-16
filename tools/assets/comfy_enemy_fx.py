"""ComfyUI/Qwen Image 2.1 で敵の不足エフェクトを生成し、シートへ焼き出す。"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/assets"))
from comfy_qwen import BASE, NEGATIVE, alpha_stats, generate  # noqa: E402
from build_assets import write_sheet  # noqa: E402

RAW = ROOT / "_work/raw"
OUT = ROOT / "assets/images/fx/enemies"
ASSET_LIST = ROOT / "docs/ASSET_LIST.csv"
STYLE_COMMON = (
    " The visual effect is isolated: no enemy, no character, no weapon, no ground, no scenery, no text."
    " fusal style. Luminous clean cel-shaded anime illustration; hand-drawn anime game VFX,"
    " clean colored outlines only where appropriate, polished commercial mobile-game quality,"
    " consistent with a fantasy mining game."
)
FX_NEGATIVE = NEGATIVE + ", visible anchor point, center marker, black dot, hole, character, creature, face, weapon, scenery, ground, floor, backdrop, cast shadow, drop shadow, reflection, grid lines, cell borders, labels, solid rectangular aura, colored energy field filling the cell, sky, noise, grain, grainy speckles, dense particle noise, chromatic aberration"
COMMON = (
    " The image has an alpha channel and a transparent background."
    " Place the effect's invisible alignment center at the exact center of the square canvas, with transparent margin around it. Do not draw any marker, dot, object or hole at the center. Keep the effect large enough to read clearly at game size; do not make it tiny."
    + STYLE_COMMON
)
PHASE_EN = {"charge": "wind-up / charging", "main": "the main body of the move", "impact": "the moment of impact", "linger": "the lingering after-effect"}


def keyframe_count(frames: int) -> int:
    return 4 if frames <= 16 else 5 if frames <= 26 else 6


def stage_label(index: int, count: int) -> str:
    if index == 1:
        return "at its start, already clearly visible at about 60 percent of full size"
    if index == count:
        return "at its end, broken into sparse faint fragments or wisps and translucent mist, weaker and partly dissolved but still visible"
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
        data = np.asarray(Image.open(path).convert("RGBA"))
        alpha = data[:, :, 3].copy()
        alpha[np.max(data[:, :, :3], axis=2) < 28] = 0
    except Exception:
        return False
    coverage = float((alpha >= 24).mean())
    h, w = alpha.shape
    edge = np.concatenate([
        alpha[:max(2, h // 40), :].ravel(), alpha[-max(2, h // 40):, :].ravel(),
        alpha[:, :max(2, w // 40)].ravel(), alpha[:, -max(2, w // 40):].ravel(),
    ])
    border_coverage = float((edge >= 24).mean())
    # VFXは小さな火花だけのフレームもある。不透明背景だけは厳しく弾き、薄い残滓は焼き出し時に落とす。
    return lo == 0 and hi > 0 and 0.03 < transparent < 0.999 and coverage < 0.75 and border_coverage < 0.10


def prompts(enemy: dict, effect: dict, count: int) -> list[str]:
    what = (
        f"{effect['description_en']} (layer: {effect['layer']}, anchored at: {effect['anchor']}, "
        f"phase: {PHASE_EN.get(effect.get('phase', 'main'), 'main')})"
    )
    first = (
        "Game visual effect for a fantasy mining game attack; directional motion points toward the right, "
        f"keyframe 1 of {count}: "
        f"{what}, {stage_label(1, count)}."
    )
    result = [first + COMMON]
    for index in range(2, count + 1):
        preserve = (
            "Preserve the exact style, color palette, outline color, line weight, lighting, shape language, alignment and canvas position of <image1>, "
            "but allow the effect to become clearly smaller, broken apart and partly transparent as it dissipates. "
            if index == count else
            "Preserve the exact style, color palette, outline color, line weight, lighting, shape language, alignment, canvas position and approximate scale of <image1>. "
        )
        result.append(
            "Edit <image1>. Create keyframe "
            f"{index} of {count} of the SAME visual effect: {what}. The effect is now {stage_label(index, count)}. "
            + preserve +
            "Do not turn it into a different effect." + COMMON
        )
    return result


def clean_alpha(im: Image.Image) -> Image.Image:
    """Qwen が残す alpha 1〜数%の色付きヘイズを落とし、輪郭の半透明は残す。"""
    im = im.convert("RGBA")
    data = np.asarray(im).copy()
    source_alpha = data[:, :, 3].copy()
    alpha = np.power(source_alpha.astype(np.float32) / 255.0, 1.8) * 255.0
    alpha[source_alpha < 24] = 0.0
    alpha[np.max(data[:, :, :3], axis=2) < 28] = 0.0
    alpha[alpha < 14.0] = 0.0
    bright = (np.max(data[:, :, :3], axis=2) > 140) & (alpha > 0.0)
    alpha[bright] = np.minimum(255.0, alpha[bright] * 1.35 + 8.0)
    data[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def remove_unlisted_cool_colors(im: Image.Image, effect: dict) -> Image.Image:
    description = str(effect.get("description_en", "")).lower()
    if not any(word in description for word in ["golden", "yellow", "brown", "dirt", "orange", "red", "flame", "fire", "ember", "rock", "dust", "debris", "white"]):
        return im
    if any(word in description for word in ["blue", "cyan", "violet", "purple", "rainbow", "prismatic"]):
        return im
    data = np.asarray(im).copy()
    rgb = data[:, :, :3].astype(np.float32)
    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]
    mx = np.maximum.reduce([r, g, b])
    mn = np.minimum.reduce([r, g, b])
    saturation = (mx - mn) / np.maximum(mx, 1.0)
    blue_haze = (b > r * 1.15) & (b > g * 1.05) & (b > 60.0) & (saturation > 0.25)
    data[:, :, 3] = np.where(blue_haze, 0, data[:, :, 3])
    return Image.fromarray(data, "RGBA")


def remove_pure_blue_backdrop(im: Image.Image, effect: dict) -> Image.Image:
    description = str(effect.get("description_en", "")).lower()
    if "cyan" not in description or any(word in description for word in ["violet", "purple"]):
        return im
    data = np.asarray(im).copy()
    rgb = data[:, :, :3].astype(np.float32)
    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]
    pure_blue = (b > 60.0) & (g < b * 0.22) & (r < b * 0.35)
    data[:, :, 3] = np.where(pure_blue, 0, data[:, :, 3])
    return Image.fromarray(data, "RGBA")


def remove_unlisted_purple_haze(im: Image.Image, effect: dict) -> Image.Image:
    description = str(effect.get("description_en", "")).lower()
    if any(word in description for word in ["purple", "violet", "pink", "magenta", "rainbow", "prismatic"]):
        return im
    data = np.asarray(im).copy()
    rgb = data[:, :, :3].astype(np.float32)
    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]
    mx = np.maximum.reduce([r, g, b])
    mn = np.minimum.reduce([r, g, b])
    saturation = (mx - mn) / np.maximum(mx, 1.0)
    purple_haze = (b > 70.0) & (r > 45.0) & (r > b * 0.45) & (g < b * 0.55) & (saturation > 0.20)
    data[:, :, 3] = np.where(purple_haze, 0, data[:, :, 3])
    return Image.fromarray(data, "RGBA")


def soften_radial_edges(im: Image.Image, effect: dict) -> Image.Image:
    text = (str(effect.get("id", "")) + " " + str(effect.get("description_en", ""))).lower()
    if not any(word in text for word in ["barrier", "sphere", "dome", "aura", "burst", "explosion", "halo", "ring", "circle", "ward"]):
        return im
    data = np.asarray(im).copy()
    h, w = data.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = np.abs(xx / float(max(1, w - 1)) * 2.0 - 1.0)
    ny = np.abs(yy / float(max(1, h - 1)) * 2.0 - 1.0)
    radius = np.sqrt(nx * nx + ny * ny)
    t = np.clip((1.08 - radius) / 0.20, 0.0, 1.0)
    feather = t * t * (3.0 - 2.0 * t)
    data[:, :, 3] = (data[:, :, 3].astype(np.float32) * feather).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def clean_effect_frame(path: Path, effect: dict) -> Image.Image:
    cleaned = clean_alpha(Image.open(path))
    cleaned = remove_unlisted_cool_colors(cleaned, effect)
    cleaned = remove_pure_blue_backdrop(cleaned, effect)
    cleaned = remove_unlisted_purple_haze(cleaned, effect)
    return soften_radial_edges(cleaned, effect)


def shift_image(im: Image.Image, dx: int, dy: int) -> Image.Image:
    if dx == 0 and dy == 0:
        return im
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (dx, dy))
    return out


def sequence_alignment(images: list[Image.Image]) -> tuple[int, int]:
    min_x = min_y = 10**9
    max_x = max_y = -1
    for im in images:
        alpha = np.asarray(im.getchannel("A"))
        ys, xs = np.where(alpha > 24)
        if len(xs) == 0:
            continue
        min_x = min(min_x, int(xs.min()))
        min_y = min(min_y, int(ys.min()))
        max_x = max(max_x, int(xs.max()))
        max_y = max(max_y, int(ys.max()))
    if max_x < 0:
        return (0, 0)
    cx = (float(min_x) + float(max_x)) * 0.5
    cy = (float(min_y) + float(max_y)) * 0.5
    return (int(round(images[0].width * 0.5 - cx)), int(round(images[0].height * 0.5 - cy)))


def scale_about_center(im: Image.Image, scale: float) -> Image.Image:
    if abs(scale - 1.0) < 0.001:
        return im
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    scaled = im.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(scaled, ((im.width - nw) // 2, (im.height - nh) // 2))
    return out


def normalize_scale(images: list[Image.Image]) -> list[Image.Image]:
    min_x = min_y = 10**9
    max_x = max_y = -1
    for im in images:
        alpha = np.asarray(im.getchannel("A"))
        ys, xs = np.where(alpha > 24)
        if len(xs) == 0:
            continue
        min_x = min(min_x, int(xs.min()))
        min_y = min(min_y, int(ys.min()))
        max_x = max(max_x, int(xs.max()))
        max_y = max(max_y, int(ys.max()))
    max_dim = max(1, max_x - min_x + 1, max_y - min_y + 1)
    scale = (images[0].width * 0.78) / float(max_dim)
    scale = min(scale, 1.8)
    return [scale_about_center(im, scale) for im in images]


def bake(enemy_id: str, effect: dict, count: int) -> Path:
    prefix = f"enemyv2_{enemy_id}_fx_{effect['id']}"
    images = []
    for index in range(1, count + 1):
        path = RAW / f"{prefix}_k{index}.png"
        if not valid_effect(path):
            raise FileNotFoundError(f"invalid or missing keyframe: {path}")
        cleaned = clean_effect_frame(path, effect)
        if int((np.asarray(cleaned.getchannel("A")) > 24).sum()) < 20 and index == count and index > 1:
            previous = RAW / f"{prefix}_k{index - 1}.png"
            if valid_effect(previous):
                synthesize_final_frame(previous, path)
                cleaned = clean_effect_frame(path, effect)
        if int((np.asarray(cleaned.getchannel("A")) > 24).sum()) < 20:
            raise ValueError(f"keyframe is empty after alpha cleanup: {path}")
        images.append(cleaned)
    size = images[0].size
    if any(im.size != size for im in images):
        raise ValueError("related effect frames must use the same source canvas")
    dx, dy = sequence_alignment(images)
    images = [shift_image(im, dx, dy) for im in images]
    images = normalize_scale(images)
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
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def grid_layout(count: int) -> tuple[int, int]:
    return (2, 2) if count <= 4 else (3, 2)


def element_guard(description: str) -> str:
    s = description.lower()
    forbidden = ["the enemy itself", "characters", "faces", "eyes", "mouths", "weapons", "unrelated props", "scenery", "text"]
    if not any(word in s for word in ["rune", "glyph", "sigil"]):
        forbidden.extend(["runes", "glyphs", "sigils"])
    if not any(word in s for word in ["orb", "sphere", "ball"]):
        forbidden.extend(["orbs", "solid cores"])
    if "bone" in s and "skull" not in s:
        forbidden.extend(["skulls", "creature silhouettes"])
    if any(word in s for word in ["flame", "fire", "ember"]):
        forbidden.extend(["lanterns", "charms", "talismans", "candles", "objects inside the flames"])
    return "Do not include " + ", ".join(forbidden) + ". "


def orientation_text(effect: dict, description: str) -> str:
    s = description.lower()
    anchor = str(effect.get("anchor", ""))
    if anchor == "sky_above_target" or any(word in s for word in ["falling", "striking down", "pillars", "rain "]) or s.endswith("rain") or " rain" in s.replace("rainbow", ""):
        return "The effect strikes or falls downward vertically; do not angle it sideways. "
    if any(word in s for word in ["beam", "breath", "stream", "ray", "laser", "jet"]):
        return "The effect is a horizontal stream pointing toward the right, strictly parallel to the ground; never vertical, never falling downward, never angled steeply. "
    if any(word in s for word in ["barrier", "sphere", "dome", "aura", "burst", "explosion", "halo", "ring", "circle", "ward"]):
        return "The effect expands symmetrically outward in all directions around its invisible center. "
    return "Directional motion points toward the right. "


def grid_prompt(enemy: dict, effect: dict, count: int) -> str:
    cols, rows = grid_layout(count)
    description = str(effect["description_en"])
    clarity = ""
    if str(effect.get("anchor", "")) == "ground_target":
        description = description.replace("over the ground", "outward in all directions")
        description = description.replace("on the ground", "outward in all directions")
        clarity = "The effect shapes float on transparency; do not depict a surface, soil, terrain, a floor or a landscape. "
    if any(word in description.lower() for word in ["flame", "fire", "ember"]):
        clarity = "The flames are self-contained magical fire, continuous bright flame throughout the center, with no hole, no solid object and no source object. "
    if any(word in description.lower() for word in ["barrier", "sphere", "dome"]):
        clarity = "The barrier is only a hollow transparent spherical shell, with a completely empty transparent center. Do not draw any unit, object, core, creature, face or silhouette inside it. The shell is thin glowing magic with sparse star glints, not a solid crystal mass. "
    if "slash" in description.lower():
        clarity = "The slashes are exactly three distinct thin curved crescent blades of cyan light, separated by transparent gaps, never merged into one solid blob, arrow, projectile or creature silhouette. "
    if any(word in description.lower() for word in ["afterimage", "streak"]):
        clarity = "The afterimage is exactly three or four separate thin horizontal cyan light ribbons with transparent gaps between them, smooth speed blur and tapered comet-trail ends pointing right. It is never one filled oval, creature, fish, arrow, projectile, weapon or solid object, and it has no shadow or reflection beneath it. "
    if any(word in description.lower() for word in ["breath", "beam", "ray", "stream"]):
        clarity = "The effect is one continuous thick tapered horizontal stream of translucent magical energy with luminous edges, a bright intense core, and swirling particles and mist trailing around it, widening slightly like a horizontal cone pointing right and occupying up to 70 percent of the cell height. It reads as a powerful ultimate attack breath or beam, never a thin line. Its edges are irregular and wispy with individual smoke or flame filaments and small transparent gaps breaking the silhouette, never a smooth rounded rectangle, uniform solid mass, separate blobs, spheres, creatures, solid objects, a rectangular fog bank, or a filled backdrop. Dark parts remain translucent rather than opaque black, and all space around the stream remains fully transparent. "
    if any(word in description.lower() for word in ["pillar", "pillars"]):
        clarity = "Only the bright vertical light pillars and their small impact flashes are visible. The pillars are narrow luminous columns surrounded by transparency. Do not fill the cell with a blue aura, night sky, rectangular energy field, cloud bank, backdrop or ground plane; every pixel outside the pillars and impact flash must be transparent. "
    if "starfall" in effect.get("id", "").lower() or "falling" in description.lower():
        clarity = "The effect is several small glowing star shapes falling vertically with thin light trails, with no sky, landscape, ground or background. "
    what = (
        f"{description} (layer: {effect['layer']}, anchored at: {effect['anchor']}, "
        f"phase: {PHASE_EN.get(effect.get('phase', 'main'), 'main')})"
    )
    positions = ["top-left", "top-middle", "top-right", "bottom-left", "bottom-middle", "bottom-right"]
    if rows == 2 and cols == 2:
        positions = ["top-left", "top-right", "bottom-left", "bottom-right"]
    cells = []
    frame_labels = effect.get("frame_labels_en", [])
    for index in range(1, count + 1):
        label = frame_labels[index - 1] if len(frame_labels) >= index else stage_label(index, count)
        cells.append(f"{positions[index - 1]} cell: keyframe {index}, {label}")
    return (
        "This is an RGBA format image with transparency. Treat the canvas as a transparent sticker sheet, not an illustrated scene. "
        f"Create one RGBA sprite-sheet image containing {count} keyframes of the SAME game visual effect "
        f"for a fantasy mining game attack: {what}. "
        + orientation_text(effect, description)
        + clarity
        + f"Arrange the keyframes in a strict {cols} by {rows} grid of equal rectangular cells, in reading order. "
        + "; ".join(cells) + ". "
        "Every used cell must show the same effect identity with exactly consistent colors, outline style, lighting, alignment and canvas position. "
        + ("The bottom-right cell is unused and must remain completely transparent. " if count < cols * rows else "")
        + "Place the effect's invisible alignment center at the exact center of each used cell. Do not draw any marker, dot, object or hole at the center. Do not draw grid lines, cell borders, frames, numbers or labels. "
        + "Even at maximum expansion, keep every part of the effect inside the central 82 percent of its cell, leaving a transparent margin on all four sides. "
        + "Do not let the effect cross into neighboring cells. "
        + element_guard(str(effect.get("description_en", "")))
        + "Every pixel outside the effect itself must have alpha 0. Do not paint any background color, ground plane, floor, fog fill, haze, vignette, rectangular panel, backdrop, cast shadow, drop shadow or reflection, even faintly. "
        + "The image has an alpha channel and a transparent background." + STYLE_COMMON
    )


def synthesize_final_frame(source: Path, dst: Path) -> None:
    im = Image.open(source).convert("RGBA").filter(ImageFilter.GaussianBlur(1.1))
    data = np.asarray(im).copy()
    data[:, :, 3] = (data[:, :, 3].astype(np.float32) * 0.55).astype(np.uint8)
    Image.fromarray(data, "RGBA").save(dst)


def generate_grid_effect(enemy_id: str, effect_id: str, *, base: str = BASE, force: bool = False, seed: int = 7300, cell_size: int = 512, update_csv: bool = True, attempts: int = 2) -> Path:
    enemy = load_design(enemy_id)
    effect = effect_design(enemy, effect_id)
    count = keyframe_count(int(effect["frames"]))
    cols, rows = grid_layout(count)
    prefix = f"enemyv2_{enemy_id}_fx_{effect_id}"
    grid_path = RAW / f"{prefix}_grid.png"
    last_error: Exception | None = None
    for attempt in range(max(1, attempts)):
        try:
            if force or not valid_effect(grid_path):
                print(f"[{time.strftime('%H:%M:%S')}] {enemy_id} {effect_id} grid {count}f attempt {attempt + 1}", flush=True)
                generate(base, grid_prompt(enemy, effect, count), grid_path, negative=FX_NEGATIVE, seed=seed + attempt * 101, steps=8,
                         resolution=cell_size, force=True, use_lora=True, lora_strength=0.7, cfg=1.0,
                         timeout=1800, need_alpha=False, width=cell_size * cols, height=cell_size * rows)
            if not valid_effect(grid_path):
                raise RuntimeError(f"transparent VFX grid validation failed: {grid_path}")
            grid = Image.open(grid_path).convert("RGBA")
            if grid.size != (cell_size * cols, cell_size * rows):
                raise ValueError(f"unexpected grid size: {grid.size}")
            for index in range(count):
                x = (index % cols) * cell_size
                y = (index // cols) * cell_size
                cell_path = RAW / f"{prefix}_k{index + 1}.png"
                inset = max(3, cell_size // 96)
                cell = grid.crop((x + inset, y + inset, x + cell_size - inset, y + cell_size - inset))
                cell = cell.resize((cell_size, cell_size), Image.Resampling.LANCZOS)
                cell.save(cell_path)
                if not valid_effect(cell_path) and index == count - 1 and index > 0:
                    previous = RAW / f"{prefix}_k{index}.png"
                    if valid_effect(previous):
                        print(f"synthesize faint final frame {index + 1}", flush=True)
                        synthesize_final_frame(previous, cell_path)
                if not valid_effect(cell_path):
                    raise RuntimeError(f"transparent VFX validation failed: grid cell {index + 1}")
            output = bake(enemy_id, effect, count)
            if update_csv:
                update_asset_list(f"enemy_{enemy_id}_fx_{effect_id}")
            print(f"sheet {output}", flush=True)
            return output
        except (RuntimeError, ValueError, FileNotFoundError) as e:
            last_error = e
            if attempt + 1 >= max(1, attempts):
                raise
            print(f"retry {enemy_id} {effect_id}: {e}", flush=True)
    raise last_error or RuntimeError("generation failed")


def generate_effect(enemy_id: str, effect_id: str, *, base: str = BASE, force: bool = False, seed: int = 7300, size: int = 1024, update_csv: bool = True) -> Path:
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
        refs = [] if index == 1 else [RAW / f"{prefix}_k{index - 1}.png"]
        print(f"[{time.strftime('%H:%M:%S')}] {enemy_id} {effect_id} k{index}/{count}", flush=True)
        generate(base, prompt, dst, negative=FX_NEGATIVE, seed=seed, steps=8,
                 reference_paths=refs, resolution=size, force=True,
                 use_lora=True, lora_strength=0.7, cfg=1.0, timeout=1800,
                 need_alpha=False, width=size, height=size)
        if not valid_effect(dst):
            raise RuntimeError(f"transparent VFX validation failed: {dst}")
    output = bake(enemy_id, effect, count)
    if update_csv:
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
    parser.add_argument("--grid", action="store_true", help="複数キーフレームを1枚のグリッドとして生成（--size は1セルの一辺）")
    parser.add_argument("--attempts", type=int, default=2, help="グリッド生成の自動再試行回数")
    parser.add_argument("--no-csv", action="store_true", help="ASSET_LIST.csv を更新しない（コミット前に手動で更新する場合）")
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
    if args.grid:
        generate_grid_effect(enemy_id, effect_id, base=args.base, force=args.force, seed=args.seed, cell_size=args.size, update_csv=not args.no_csv, attempts=args.attempts)
    else:
        generate_effect(enemy_id, effect_id, base=args.base, force=args.force, seed=args.seed, size=args.size, update_csv=not args.no_csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
