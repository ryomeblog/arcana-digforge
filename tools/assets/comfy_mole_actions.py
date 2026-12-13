"""モグラの待機・休憩・歓喜アニメを ComfyUI/Qwen Image 2.1 で試験生成する。"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import comfy_enemy_fx
from build_assets import write_sheet
from comfy_qwen import BASE, NEGATIVE, generate

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_work" / "raw"
OUT = ROOT / "assets" / "images" / "moles"
WORK_OUT = ROOT / "_work" / "mole_actions"
CELL = 512

ACTIONS = {
    "idle": """the mole standing upright and holding its pickaxe, in a gentle idle breathing loop. Frame 1 neutral relaxed pose, frame 2 chest slightly raised and body a tiny bit taller, frame 3 neutral again, frame 4 a soft blink with relaxed shoulders. Only subtle changes; the pose, feet, pickaxe and silhouette must remain almost identical.""",
    "rest": """the mole sitting low on the ground and peacefully drinking tea, with bent legs and its feet forward. Its pickaxe rests across its lap. Frame 1 sitting with a small steaming teacup held low in both paws, frame 2 lifting the teacup toward its mouth, frame 3 sipping with closed happy eyes, frame 4 lowering the cup with a content smile. The teacup must remain visible in every frame. Keep the same sitting pose, scale and placement. No table, no chair, no scenery.""",
    "cheer": """the mole celebrating with joy. Frame 1 crouched slightly while gripping the pickaxe, frame 2 jumping upward with both arms and the pickaxe raised, frame 3 at the peak with a huge happy open-mouth smile, frame 4 landing softly while still smiling. Keep the same outfit, pickaxe, scale and horizontal position.""",
}

MOLE_NEGATIVE = NEGATIVE + ", grid lines, cell borders, labels, ground, floor, scenery, backdrop, cast shadow, drop shadow, reflection, table, chair, cropped feet, missing pickaxe"

ACTION_FPS = {"idle": 4, "rest": 4, "cheer": 6}
# 生成画像はポートレート基準で大きめに描かれるため、採掘シートと同じ体格へ揃える。
ACTION_SCALE = 0.8

BASE_PROMPT = """Create a single PNG image containing a precise 2x2 grid of four animation keyframes, arranged left-to-right then top-to-bottom. Use <image1> as the exact character reference: the same cute mole miner, {appearance}, face, proportions, pickaxe design, line style, colors and lighting. Each cell has the full body centered at the same scale with the feet on the same baseline, on a fully transparent background. Do not crop the character. Do not draw grid lines, borders, ground, shadows, scenery, text, letters or numbers.
Animation: {action}
Hand-drawn 2D game art, thick warm brown outlines, cel shading, polished commercial mobile-game quality. Preserve character identity perfectly across all four cells."""


def mole_appearance(mole: int) -> str:
    visuals = json.loads((ROOT / "data" / "visuals.json").read_text(encoding="utf-8"))
    look = visuals["moles"][mole - 1]
    extra = {
        "scarf": "a red scarf",
        "goggles": "round blue goggles on the helmet",
        "bandana": "a bandana around the neck",
        "ribbon": "a pink ribbon on the helmet",
        "": "a small leather satchel",
    }[look.get("extra", "")]
    return (f"fur color {look['fur']}, belly color {look['body']}, helmet color {look['hat']} with a small lamp, "
            f"wearing {extra}, with the same outfit and accessories")


def alpha_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    data = np.asarray(im.convert("RGBA"))
    alpha = data[:, :, 3].copy()
    alpha[alpha < 20] = 0
    ys, xs = np.where(alpha > 0)
    if len(xs) == 0:
        raise ValueError("empty alpha")
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def clean_character_alpha(im: Image.Image, min_component: int = 0) -> Image.Image:
    """キャラ用に低透過ヘイズだけを落とす（黒い輪郭線は残す）。"""
    im = im.convert("RGBA")
    data = np.asarray(im).copy()
    alpha = data[:, :, 3].copy()
    alpha[alpha < 24] = 0
    if min_component > 0:
        mask = (alpha > 0).astype("uint8")
        count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, 8)
        for index in range(1, count):
            if stats[index, cv2.CC_STAT_AREA] < min_component:
                alpha[labels == index] = 0
    data[:, :, 3] = alpha
    return Image.fromarray(data, "RGBA")


def valid_cell(path: Path) -> bool:
    try:
        im = Image.open(path).convert("RGBA")
        x0, y0, x1, y1 = alpha_bbox(im)
        return (x1 - x0) > im.width * 0.2 and (y1 - y0) > im.height * 0.35
    except Exception:
        return False


def estimate_ground(frames: list[Image.Image]) -> tuple[float, float]:
    """足元・座った下端の位置。最下部 8% に触れるシルエットの中央を使う。"""
    bottom = 0
    boxes = []
    for frame in frames:
        box = alpha_bbox(frame)
        boxes.append(box)
        bottom = max(bottom, box[3])
    xs = []
    for frame, box in zip(frames, boxes, strict=True):
        data = np.asarray(frame)
        y0 = max(box[1], bottom - max(8, round((box[3] - box[1]) * 0.08)))
        region = data[y0:box[3], box[0]:box[2], 3]
        yy, xx = np.nonzero(region > 30)
        if len(xx):
            xs.extend((xx + box[0]).tolist())
    x = float(np.mean(xs)) if xs else sum((b[0] + b[2]) * 0.5 for b in boxes) / len(boxes)
    return round(x, 2), float(bottom)


def action_work_path(mole: int, action: str) -> Path:
    return WORK_OUT / f"mole{mole}_{action}_sheet.png"


def action_input_path(mole: int, action: str) -> Path:
    work = action_work_path(mole, action)
    legacy = OUT / f"mole{mole}_{action}_sheet.png"
    return work if work.exists() or not legacy.exists() else legacy


def make(mole: int, action: str, *, force: bool = False, seed: int = 10200, attempts: int = 2, resolution: int = 0) -> Path:
    output = action_work_path(mole, action)
    if output.exists() and not force:
        print(f"skip {output}")
        return output
    if resolution <= 0:
        resolution = 512
    reference = OUT / f"mole{mole}_portrait.png"
    prefix = f"mole{mole}_{action}"
    grid_path = RAW / f"{prefix}_grid.png"
    prompt = BASE_PROMPT.format(action=ACTIONS[action], appearance=mole_appearance(mole))
    last_error: Exception | None = None
    for attempt in range(max(1, attempts)):
        try:
            print(f"[{time.strftime('%H:%M:%S')}] mole{mole} {action} attempt {attempt + 1}", flush=True)
            generate(BASE, prompt, grid_path, negative=MOLE_NEGATIVE, seed=seed + mole * 131 + attempt * 101,
                     steps=8, reference_paths=[reference], resolution=resolution, force=True, use_lora=True,
                     lora_strength=0.7, cfg=1.0, timeout=7200, width=CELL * 2, height=CELL * 2)
            grid = Image.open(grid_path).convert("RGBA")
            if grid.width != grid.height or grid.width < resolution * 0.75:
                raise ValueError(f"unexpected mole grid size: {grid.size}")
            cell_size = grid.width // 2
            frames = []
            for index in range(4):
                x = (index % 2) * cell_size
                y = (index // 2) * cell_size
                inset = max(3, cell_size // 128)
                cell = grid.crop((x + inset, y + inset, x + cell_size - inset, y + cell_size - inset))
                cell = cell.resize((cell_size, cell_size), Image.Resampling.LANCZOS)
                raw_cell = RAW / f"{prefix}_k{index + 1}.png"
                cell.save(raw_cell)
                if not valid_cell(raw_cell):
                    raise RuntimeError(f"character validation failed: cell {index + 1}")
                frames.append(clean_character_alpha(cell, min_component=80).resize((256, 256), Image.Resampling.LANCZOS))
            output.parent.mkdir(parents=True, exist_ok=True)
            write_sheet(output, (256, 256), {"default": {"frames": frames, "fps": ACTION_FPS[action]}}, ground=estimate_ground(frames))
            print(f"sheet {output}", flush=True)
            return output
        except Exception as exc:
            last_error = exc
            print(f"retry mole{mole} {action}: {exc}", flush=True)
    raise RuntimeError(str(last_error))


def multi_prompt(mole: int) -> str:
    rows = [
        ("idle", ACTIONS["idle"]),
        ("rest", ACTIONS["rest"]),
        ("cheer", ACTIONS["cheer"]),
        ("cheer variation", ACTIONS["cheer"] + " Make this variant visibly different while preserving identity."),
    ]
    row_text = "\n".join(f"Row {index} ({name}): {description}" for index, (name, description) in enumerate(rows, 1))
    return f"""Create a single PNG image containing a precise 4x4 grid of sixteen animation keyframes. The four columns are frame 1, frame 2, frame 3, and frame 4. Each row is a separate motion for the same character. Use <image1> as the exact character reference: the same cute mole miner, {mole_appearance(mole)}, face, proportions, pickaxe design, line style, colors and lighting. Each cell has the full body centered at the same scale with the feet on the same baseline, on a fully transparent background. Do not crop the character. Keep every character fully inside its own cell with a clear empty margin at the cell edges; never overlap into another row or column. Do not draw grid lines, borders, ground, shadows, scenery, text, letters or numbers.
{row_text}
Hand-drawn 2D game art, thick warm brown outlines, cel shading, polished commercial mobile-game quality. Preserve character identity perfectly across all sixteen cells."""


def split_multi_grid(mole: int, grid_path: Path, *, overwrite: bool = False) -> dict[str, Path]:
    """4x4 まとめグリッドを row1=idle, row2=rest, row3/4=cheer の単独 strip へ分ける。"""
    grid = Image.open(grid_path).convert("RGBA")
    if grid.width != grid.height or grid.width < 512:
        raise ValueError(f"unexpected mole multi-grid size: {grid.size}")
    cell_size = grid.width // 4
    row_frames: list[list[Image.Image]] = []
    row_valid: list[bool] = []
    for row in range(4):
        frames: list[Image.Image] = []
        valid = True
        for col in range(4):
            inset = max(4, cell_size // 42)
            x0 = col * cell_size
            y0 = row * cell_size
            inner = grid.crop((x0 + inset, y0 + inset, x0 + cell_size - inset, y0 + cell_size - inset))
            cell = Image.new("RGBA", (cell_size, cell_size), (0, 0, 0, 0))
            cell.alpha_composite(inner, (inset, inset))
            raw_cell = RAW / f"mole{mole}_multi_r{row + 1}_k{col + 1}.png"
            cell.save(raw_cell)
            if not valid_cell(raw_cell):
                valid = False
            frames.append(clean_character_alpha(cell, min_component=80).resize((256, 256), Image.Resampling.LANCZOS))
        row_frames.append(frames)
        row_valid.append(valid)
    cheer_row = 2 if row_valid[2] or not row_valid[3] else 3
    wanted = {"idle": 0, "rest": 1, "cheer": cheer_row, "cheer_alt": 3}
    outputs: dict[str, Path] = {}
    bad = []
    for action, row in wanted.items():
        output = WORK_OUT / f"mole{mole}_{action}_sheet.png"
        outputs[action] = output
        if output.exists() and not overwrite:
            print(f"skip {output}", flush=True)
            continue
        if not row_valid[row] and action != "cheer_alt":
            bad.append(action)
            continue
        write_sheet(output, (256, 256), {"default": {"frames": row_frames[row], "fps": ACTION_FPS["cheer"] if action == "cheer_alt" else ACTION_FPS[action]}},
                    ground=estimate_ground(row_frames[row]))
        print(f"sheet {output}", flush=True)
    if bad:
        raise RuntimeError("character validation failed: " + ", ".join(bad))
    return outputs


def make_multi(mole: int, *, force: bool = False, seed: int = 10200, resolution: int = 0) -> dict[str, Path]:
    outputs = {action: action_work_path(mole, action) for action in ACTIONS}
    if all(path.exists() for path in outputs.values()) and not force:
        print("skip existing mole action sheets", flush=True)
        return outputs
    if resolution <= 0:
        resolution = 1024
    reference = OUT / f"mole{mole}_portrait.png"
    grid_path = RAW / f"mole{mole}_multi_grid.png"
    prompt = multi_prompt(mole)
    print(f"[{time.strftime('%H:%M:%S')}] mole{mole} multi-action grid", flush=True)
    generate(BASE, prompt, grid_path, negative=MOLE_NEGATIVE, seed=seed + mole * 131 + 17,
             steps=8, reference_paths=[reference], resolution=resolution, force=True, use_lora=True,
             lora_strength=0.7, cfg=1.0, timeout=7200, width=resolution, height=resolution)
    return split_multi_grid(mole, grid_path, overwrite=force)



def split_sheet(path: Path, count: int) -> list[Image.Image]:
    sheet = Image.open(path).convert("RGBA")
    cell = sheet.height if sheet.width == sheet.height * count else 256
    if sheet.width == sheet.height * count:
        return [sheet.crop((i * cell, 0, (i + 1) * cell, cell)) for i in range(count)]
    cols = max(1, sheet.width // cell)
    frames = []
    for i in range(count):
        x = (i % cols) * cell
        y = (i // cols) * cell
        frames.append(sheet.crop((x, y, x + cell, y + cell)))
    return frames


def scale_frame(frame: Image.Image, cx: float, cy: float, scale: float) -> Image.Image:
    if abs(scale - 1.0) < 0.001:
        return frame.copy()
    inv = 1.0 / scale
    return frame.transform(frame.size, Image.Transform.AFFINE,
                           (inv, 0, cx - cx * inv, 0, inv, cy - cy * inv), resample=Image.Resampling.BICUBIC)


def translate_frame(frame: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.5 and abs(dy) < 0.5:
        return frame.copy()
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def combine(mole: int, *, force: bool = False) -> Path:
    """待機・採掘・休憩・歓喜を、資材一覧の統合シート moleN_sheet へまとめる。"""
    output = OUT / f"mole{mole}_sheet.png"
    if output.exists() and not force:
        print(f"skip {output}")
        return output
    dig_sheet = OUT / f"mole{mole}_dig_sheet.png"
    dig_meta_path = OUT / f"mole{mole}_dig.json"
    action_paths = {action: action_input_path(mole, action) for action in ACTIONS}
    missing = [str(p) for p in [dig_sheet, dig_meta_path, *action_paths.values()] if not p.exists()]
    if missing:
        raise FileNotFoundError("missing: " + ", ".join(missing))
    import json
    dig_meta = json.loads(dig_meta_path.read_text(encoding="utf-8"))
    dig_ground = tuple(dig_meta.get("ground", [128.0, 202.0]))
    action_clips = {}
    for action in ("idle", "rest", "cheer"):
        path = action_paths[action]
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        frames = split_sheet(path, 4)
        ground = tuple(meta.get("ground", [128.0, 202.0]))
        dx = float(dig_ground[0]) - float(ground[0])
        dy = float(dig_ground[1]) - float(ground[1])
        scaled = [scale_frame(frame, ground[0], ground[1], ACTION_SCALE) for frame in frames]
        action_clips[action] = {"frames": [translate_frame(frame, dx, dy) for frame in scaled], "fps": ACTION_FPS[action]}
    dig_frames = split_sheet(dig_sheet, int(dig_meta.get("frames", 30)))
    clips = {
        "idle": action_clips["idle"],
        "dig": {"frames": dig_frames, "fps": int(dig_meta.get("fps", 30)), "impact_frame": int(dig_meta.get("impact_frame", 14))},
        "rest": action_clips["rest"],
        "cheer": action_clips["cheer"],
    }
    write_sheet(output, (256, 256), clips, ground=(float(dig_ground[0]), float(dig_ground[1])))
    comfy_enemy_fx.update_asset_list(f"mole{mole}_sheet")
    print(f"sheet {output}", flush=True)
    return output

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mole", type=int)
    parser.add_argument("action", nargs="?", choices=sorted(ACTIONS))
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=10200)
    parser.add_argument("--resolution", type=int, default=0, help="0 uses the final cell size times the grid width")
    parser.add_argument("--combine", action="store_true", help="生成済みの3動作と採掘シートを統合シートへまとめる")
    parser.add_argument("--multi", action="store_true", help="1枚の4x4グリッドから3動作をまとめて生成する")
    args = parser.parse_args()
    if args.multi:
        make_multi(args.mole, force=args.force, seed=args.seed, resolution=args.resolution)
    elif args.combine:
        combine(args.mole, force=args.force)
    elif args.action:
        make(args.mole, args.action, force=args.force, seed=args.seed, resolution=args.resolution)
    else:
        parser.error("action or --combine is required")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
