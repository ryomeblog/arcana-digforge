"""ゴーレム・敵のモーションキーフレームを ComfyUI/Qwen Image 2.1 で生成し、統合シートへまとめる。"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image

import comfy_enemy_fx
from build_assets import save as save_png, write_sheet
from comfy_qwen import BASE, NEGATIVE, generate

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_work" / "raw"
WORK_OUT = ROOT / "_work" / "unit_actions"
NEG = NEGATIVE + ", grid lines, cell borders, labels, ground, floor, scenery, backdrop, cast shadow, drop shadow, reflection, extra characters, visual effects, magic effects, projectile, explosion, dust cloud"

PROMPT = """Create a single PNG image containing a precise 2x2 grid of four animation keyframes, arranged left-to-right then top-to-bottom. Use <image1> as the exact character reference: the same original character, silhouette, body parts, colors, outfit, face, proportions, line style, lighting and facing direction. Each cell has the full body centered at the same scale with its ground contact point on the same baseline, on a fully transparent background. The character must occupy no more than 55 percent of the cell height and 70 percent of the cell width, leaving clear empty margins on all sides. Do not crop the character. Keep every character fully inside its own cell with a clear empty margin at the cell edges; never overlap into another row or column. Do not draw grid lines, borders, ground, shadows, scenery, text, letters or numbers.
Character: {appearance}
Motion '{motion_id}': compress this animation into four key poses. Frame 1 is the start pose, frame 2 is the anticipation or first major change, frame 3 is the impact / peak / most extreme pose, and frame 4 is the recovery pose, or for terminal/death motions the final end pose. Death must end destroyed, collapsed or dispersed and must never return to neutral standing. The four key poses must be visibly different silhouettes, not four copies of the neutral reference pose. Strictly depict the extreme body pose described by the motion even when it differs from the reference image. For a looping motion, frame 4 must connect smoothly back to frame 1. Animation description: {description}
Show only the character's body and permanent equipment. Do not draw separate visual effects, magic, projectiles, damage flashes, dust clouds or scenery; those are layered by the game engine. Preserve character identity perfectly across all four cells. Hand-drawn 2D game art, thick warm brown outlines, cel shading, polished commercial mobile-game quality."""


def load_design(unit_id: str) -> tuple[dict, str]:
    filename = "golem_designs.json" if unit_id.startswith("G") else "enemy_designs.json"
    designs = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
    for design in designs:
        if design["id"] == unit_id:
            folder = "golems" if unit_id.startswith("G") else "enemies"
            return design, folder
    raise KeyError(unit_id)


def alpha_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    data = np.asarray(im.convert("RGBA"))
    alpha = data[:, :, 3].copy()
    alpha[alpha < 20] = 0
    ys, xs = np.where(alpha > 0)
    if len(xs) == 0:
        raise ValueError("empty alpha")
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def clean_character_alpha(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    data = np.asarray(im).copy()
    alpha = data[:, :, 3].copy()
    alpha[alpha < 24] = 0
    # Qwen の透明背景には全面へ薄いノイズアルファが残ることがある。
    # 不透明な本体に接したアンチエイリアスだけ残し、背景ノイズは除去する。
    try:
        import cv2
        core = (alpha >= 128).astype("uint8")
        near_core = cv2.dilate(core, np.ones((3, 3), np.uint8), iterations=1).astype(bool)
        alpha[(alpha < 128) & (~near_core)] = 0
        mask = (alpha > 0).astype("uint8")
        count, labels, stats, _centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
        if count > 2:
            main_label = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
            main_area = int(stats[main_label, cv2.CC_STAT_AREA])
            edge = max(5, im.width // 36)
            for label in range(1, count):
                if label == main_label:
                    continue
                x, y, w, h, area = [int(v) for v in stats[label]]
                touches_edge = y <= edge or x <= edge or x + w >= im.width - edge or y + h >= im.height - edge
                if touches_edge and area < max(24, main_area * 0.03):
                    alpha[labels == label] = 0
    except Exception:
        pass
    data[:, :, 3] = alpha
    return Image.fromarray(data, "RGBA")



def split_bands_error(im: Image.Image) -> str | None:
    """上下に分断された二重化・抽出ずれの検出。中央域に完全な空白行があり、
    上下両側に十分な質量がある場合は分裂とみなす(death/spawn等の終端系では呼ばない)。"""
    data = np.asarray(im.convert("RGBA"))
    alpha = (data[:, :, 3] > 40).astype(np.uint8)
    h = alpha.shape[0]
    prof = alpha.sum(axis=1)
    total = int(prof.sum())
    if total == 0:
        return None
    for y in range(int(h * 0.22), int(h * 0.78)):
        if prof[y] <= 1:
            above = float(prof[:y].sum()) / total
            below = float(prof[y + 1:].sum()) / total
            if above > 0.18 and below > 0.18:
                return f"split into horizontal bands at row {y} (above {above:.2f} / below {below:.2f})"
    return None


def valid_cell(path: Path, *, check_edges: bool = True) -> bool:
    try:
        # 生成直後のセルには全面へ薄いノイズアルファが残ることがある。
        # 生アルファを検証すると背景ノイズをセル端欠けと誤認するため、
        # 本体抽出後のアルファで寸法・端接続を判定する。
        im = clean_character_alpha(Image.open(path))
        x0, y0, x1, y1 = alpha_bbox(im)
        if (x1 - x0) <= im.width * 0.08 or (y1 - y0) <= im.height * 0.1:
            return False
        # セル端へ達しているものは、行ずれ・サイズ超過で欠けている可能性が高い。
        inset = max(4, im.width // 42)
        if check_edges and (x0 <= inset + 1 or y0 <= inset + 1 or x1 >= im.width - inset or y1 >= im.height - inset):
            return False
        return True
    except Exception:
        return False


def valid_motion_cell(path: Path, motion_id: str, index: int, *, check_edges: bool = True) -> bool:
    if valid_cell(path, check_edges=check_edges):
        if not (motion_id == "death" or motion_id == "spawn" or "evade" in motion_id):
            err = split_bands_error(clean_character_alpha(Image.open(path).convert("RGBA")))
            if err:
                print(f"reject split cell: {err}", flush=True)
                return False
        return True
    if not (motion_id == "death" or motion_id == "spawn" or "evade" in motion_id):
        return False
    # 砂・瓦礫へ崩れる・そこから形成されるモーションでは、完全なキャラクターが
    # 写らないフレームが正しい。ノイズだけは通さず、低い砂丘や散った破片は許可する。
    try:
        im = Image.open(path).convert("RGBA")
        data = np.asarray(im)
        alpha = data[:, :, 3]
        area = float((alpha > 30).mean())
        if area < 0.004:
            return False
        box = alpha_bbox(im)
        width_ratio = (box[2] - box[0]) / im.width
        height_ratio = (box[3] - box[1]) / im.height
        return width_ratio > 0.16 or height_ratio > 0.035 or area > 0.025
    except Exception:
        return False


def multi_grid_layout_error(grid: Image.Image) -> str | None:
    data = np.asarray(grid.convert("RGBA"))
    # Qwen の透明背景には薄いノイズアルファが全面へ残ることがあるため、
    # レイアウト検証では輪郭・本体が確実に含まれる実用アルファだけを見る。
    alpha = data[:, :, 3] > 30
    total = int(alpha.sum())
    if total < grid.width * grid.height * 0.01:
        return "grid is mostly empty"
    outer = int(alpha[0, :].sum() + alpha[-1, :].sum() + alpha[:, 0].sum() + alpha[:, -1].sum()) / total
    if outer > 0.005:
        return f"character mass reaches the outer image edge ({outer * 100:.1f}%)"
    cell = grid.width // 4
    margin = max(6, cell // 32)
    worst = 0.0
    for boundary in (cell, cell * 2, cell * 3):
        horizontal = alpha[max(0, boundary - margin):min(grid.height, boundary + margin), :].sum() / total
        vertical = alpha[:, max(0, boundary - margin):min(grid.width, boundary + margin)].sum() / total
        worst = max(worst, float(horizontal), float(vertical))
    if worst > 0.02:
        return f"too much character mass crosses a grid boundary ({worst * 100:.1f}%)"
    for row in range(4):
        part = alpha[row * cell:(row + 1) * cell, :].sum() / total
        if part < 0.08:
            return f"row {row + 1} is nearly empty"
    return None


def detect_horizontal_row_bands(grid: Image.Image) -> list[tuple[int, int, float]]:
    # 4行指定でも、Qwenが5〜6行へ詰めて描くことがある。
    # 透過本体の水平投影から帯の数を数え、標準4行検証に失敗したときだけ使う。
    data = np.asarray(grid.convert("RGBA"))
    alpha = data[:, :, 3] > 30
    projection = alpha.sum(axis=1).astype(np.float32)
    if float(projection.max()) <= 0.0:
        return []
    kernel_size = max(15, grid.height // 40)
    if kernel_size % 2 == 0:
        kernel_size += 1
    kernel = np.ones(kernel_size, dtype=np.float32) / float(kernel_size)
    smooth = np.convolve(projection, kernel, mode="same")
    threshold = float(smooth.max()) * 0.08
    segments: list[tuple[int, int, float]] = []
    start = None
    for y, active in enumerate(smooth > threshold):
        if active and start is None:
            start = y
        if start is not None and (not active or y == len(smooth) - 1):
            end = y if not active else y + 1
            mass = float(projection[start:end].sum()) if end > start else 0.0
            if end - start > max(12, grid.height // 64) and mass > float(projection.sum()) * 0.03:
                segments.append((start, end, mass))
            start = None
    return segments


def detect_horizontal_row_count(grid: Image.Image) -> int | None:
    segments = detect_horizontal_row_bands(grid)
    if 5 <= len(segments) <= 7:
        return len(segments)
    return None


def scaled_compressed_cell(cell: Image.Image, grid_cell: int, scale: float) -> Image.Image:
    scaled_width = max(1, round(cell.width * scale))
    scaled_height = max(1, round(cell.height * scale))
    resized = cell.resize((scaled_width, scaled_height), Image.Resampling.LANCZOS)
    output = Image.new("RGBA", (grid_cell, grid_cell), (0, 0, 0, 0))
    if scaled_width > grid_cell:
        x_crop = (scaled_width - grid_cell) // 2
        resized = resized.crop((x_crop, 0, x_crop + grid_cell, scaled_height))
        scaled_width = grid_cell
    x0 = max(0, (grid_cell - scaled_width) // 2)
    y0 = max(0, grid_cell - scaled_height - max(2, grid_cell // 64))
    output.alpha_composite(resized, (x0, y0))
    return output


def motion_work_path(unit_id: str, motion_id: str) -> Path:
    return WORK_OUT / unit_id / f"{motion_id}_sheet.png"


def cell_size_for(design: dict) -> int:
    return 384 if design.get("size") == "huge" or bool(design.get("boss", False)) else 256


def key_times(logical: int, hit: int, loop: bool) -> list[int]:
    if loop:
        return [round(logical * i / 4) for i in range(4)]
    return [0, max(1, round(hit * 0.55)), max(2, hit), max(3, logical - 1)]


def estimate_ground(frames: list[Image.Image], cell_size: int) -> tuple[float, float]:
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
    x = float(np.mean(xs)) if xs else cell_size * 0.5
    return round(x, 2), float(bottom)


def make_motion(unit_id: str, motion_id: str, *, force: bool = False, seed: int = 16000, attempts: int = 2, resolution: int = 0) -> Path:
    design, folder = load_design(unit_id)
    motions = {m["id"]: m for m in design.get("motions", [])}
    if motion_id not in motions:
        raise KeyError(f"{unit_id} has no motion {motion_id}")
    motion = motions[motion_id]
    if resolution <= 0:
        resolution = cell_size_for(design) * 2
    output = motion_work_path(unit_id, motion_id)
    if output.exists() and not force:
        print(f"skip {output}")
        return output
    reference = ROOT / "assets" / "images" / folder / f"{unit_id}_portrait.png"
    if motion_id.startswith(("fly", "hover")):
        pose_reference = ROOT / "tools" / "assets" / "references" / f"{unit_id}_flight_reference.png"
        work_pose_reference = ROOT / "_work" / "unit_action_refs" / f"{unit_id}_flight_reference.png"
        if pose_reference.exists():
            reference = pose_reference
        elif work_pose_reference.exists():
            reference = work_pose_reference
    prefix = f"unit_{unit_id}_{motion_id}"
    grid_path = RAW / f"{prefix}_grid.png"
    prompt = PROMPT.format(appearance=design.get("appearance_en", ""), motion_id=motion_id,
                           description=motion.get("description_en", ""))
    if motion_id.startswith(("fly", "hover", "float")):
        prompt = prompt.replace(
            "Each cell has the full body centered at the same scale with its ground contact point on the same baseline, on a fully transparent background.",
            "Each cell has the full body centered at the same scale and at a consistent airborne height, with clear empty transparent space beneath the body, on a fully transparent background. The character is actively flying in every frame: torso horizontal and wings spread wide when wings are present; any legs are folded and tucked tightly beneath the belly, feet no lower than the belly silhouette, and there are no vertical or weight-bearing limbs.",
        )
    negative = NEG
    if motion_id.startswith(("fly", "hover", "float")):
        negative += ", standing, walking, running, feet touching ground, ground contact pose, vertical weight-bearing legs, extended dangling legs"
    last_error: Exception | None = None
    for attempt in range(max(1, attempts)):
        try:
            print(f"[{time.strftime('%H:%M:%S')}] {unit_id} {motion_id} attempt {attempt + 1}", flush=True)
            generate(BASE, prompt, grid_path, negative=negative, seed=seed + int(unit_id[1:]) * 181 + attempt * 107,
                     steps=8, reference_paths=[reference], resolution=resolution, force=True, use_lora=True,
                     lora_strength=0.7, cfg=1.0, timeout=7200, width=1024, height=1024)
            grid = Image.open(grid_path).convert("RGBA")
            if abs(grid.width - grid.height) > 8 or grid.width < resolution * 0.75:
                raise ValueError(f"unexpected unit grid size: {grid.size}")
            half_w = grid.width // 2
            half_h = grid.height // 2
            cell_size = cell_size_for(design)
            frames = []
            for index in range(4):
                x = (index % 2) * half_w
                y = (index // 2) * half_h
                inset_x = max(3, half_w // 128)
                inset_y = max(3, half_h // 128)
                cell = grid.crop((x + inset_x, y + inset_y, x + half_w - inset_x, y + half_h - inset_y))
                cell = cell.resize((half_w, half_h), Image.Resampling.LANCZOS)
                raw_cell = RAW / f"{prefix}_k{index + 1}.png"
                cell.save(raw_cell)
                if not valid_motion_cell(raw_cell, motion_id, index):
                    raise RuntimeError(f"character validation failed: cell {index + 1}")
                side = min(half_w, half_h)
                square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
                square.alpha_composite(cell, ((side - cell.width) // 2, (side - cell.height) // 2))
                frames.append(clean_character_alpha(square).resize((cell_size, cell_size), Image.Resampling.LANCZOS))
            output.parent.mkdir(parents=True, exist_ok=True)
            logical = int(motion.get("frames", 30))
            hit = int(motion.get("hit_frame", round(logical * 0.6)))
            write_sheet(output, (cell_size, cell_size), {"default": {"frames": frames, "fps": 30}}, ground=estimate_ground(frames, cell_size))
            meta = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
            meta["logical_frames"] = logical
            meta["hit_frame"] = hit
            meta["loop"] = bool(motion.get("loop", False))
            meta["times"] = key_times(logical, hit, bool(motion.get("loop", False)))
            output.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
            print(f"sheet {output}", flush=True)
            return output
        except Exception as exc:
            last_error = exc
            print(f"retry {unit_id} {motion_id}: {exc}", flush=True)
    raise RuntimeError(str(last_error))


def multi_motion_prompt(design: dict, motions: list[dict]) -> str:
    row_texts = []
    for index, motion in enumerate(motions, 1):
        if motion["id"] == "death":
            row_texts.append("Row {} motion 'death': f1 alive, f2 damaged, f3 collapsing or breaking apart, f4 final destroyed/collapsed fragments on the ground; never upright in f4. Details: {}".format(index, motion.get("description_en", "")))
        else:
            row_texts.append("Row {} motion '{}': {}".format(index, motion["id"], motion.get("description_en", "")))
    return f"""Create a single PNG image containing a precise 4x4 grid of sixteen animation keyframes. The four columns are frame 1, frame 2, frame 3, and frame 4. Each row is a separate motion for the same character. Use <image1> as the exact character reference: the same original character, silhouette, body parts, colors, outfit, face, proportions, line style, lighting and facing direction. Each cell has the full body centered at the same scale with its ground contact point on the same baseline, on a fully transparent background. The character must occupy no more than 55 percent of the cell height and 70 percent of the cell width, leaving clear empty margins on all sides. Do not crop the character. Keep every character fully inside its own cell with a clear empty margin at the cell edges; never overlap into another row or column. Do not draw grid lines, borders, ground, shadows, scenery, text, letters or numbers.
Character: {design.get('appearance_en', '')}
{chr(10).join(row_texts)}
For every row, frame 1 is the start pose, frame 2 is the anticipation or first major change, frame 3 is the impact / peak / most extreme pose, and frame 4 is the recovery pose, or for terminal/death motions the final end pose. Column 3 must always contain the impact or peak pose; never place the impact in column 2 or 4, and never move a motion's peak pose into another row. Death must end destroyed, collapsed or dispersed and must never return to neutral standing. Hurt reactions must recover upright in frame 4 and must not end collapsed like death. The four key poses in each row must be visibly different silhouettes, not four copies of the neutral reference pose; strictly depict the extreme body pose described by the motion even when it differs from the reference image. For a looping motion, frame 4 must connect smoothly back to frame 1. Exactly four rows are required, not three, five, six or more. Even when a motion has multiple phases, compress the entire motion into the four columns of its single assigned row. All four rows must be present, occupied, and aligned to the exact horizontal quarters of the image; do not omit, merge, split or shift any row. Keep the motions in their correct rows and do not mix them. Exactly one instance of the character may appear in each cell; never duplicate the character or draw a second miniature copy. The body, armor plates, accessories and limbs must remain physically connected unless the motion explicitly breaks the character apart; do not draw random detached shards or fragmented body pieces. Show only the character's body and permanent equipment. Do not draw separate visual effects, magic, projectiles, damage flashes, dust clouds or scenery; those are layered by the game engine. Preserve character identity perfectly across all sixteen cells. Hand-drawn 2D game art, thick warm brown outlines, cel shading, polished commercial mobile-game quality."""



def prefer_terminal_death_frames(rows: list[list[Image.Image]], primary_row: int, valid_rows: list[bool], motion_count: int) -> list[Image.Image]:
    # death 行の予備バリエーションから、横向きに潰れ終わる最終フレームを優先する。
    frames = list(rows[primary_row])

    def aspect(frame: Image.Image) -> float:
        box = alpha_bbox(frame)
        return max(1, box[2] - box[0]) / max(1, box[3] - box[1])

    candidate_rows = {primary_row}
    candidate_rows.update(index for index in range(motion_count, 4) if valid_rows[index])
    best_row = max(candidate_rows, key=lambda row: aspect(rows[row][3]) / max(aspect(rows[row][0]), 0.001))
    frames = list(rows[best_row])
    best_score = aspect(frames[3]) / max(aspect(frames[0]), 0.001)
    best_frame = frames[3]
    for row in sorted(candidate_rows):
        first_aspect = max(aspect(rows[row][0]), 0.001)
        for column in (2, 3):
            frame = rows[row][column]
            score = aspect(frame) / first_aspect
            if score > best_score + 0.15:
                best_score = score
                best_frame = frame
    frames[3] = best_frame
    return frames


def repair_terminal_hurt_frames(frames: list[Image.Image]) -> list[Image.Image]:
    # death の予備行を併記したグリッドでは、hurt の最終列まで崩壊ポーズへ引っ張られることがある。
    # 明らかに横向きへ潰れている場合だけ、直立の開始ポーズへ戻す。
    first_box = alpha_bbox(frames[0])
    last_box = alpha_bbox(frames[3])
    first_aspect = max(1, first_box[2] - first_box[0]) / max(1, first_box[3] - first_box[1])
    last_aspect = max(1, last_box[2] - last_box[0]) / max(1, last_box[3] - last_box[1])
    first_height = max(1, first_box[3] - first_box[1])
    last_height = max(1, last_box[3] - last_box[1])
    repaired = list(frames)
    if last_aspect > max(1.35, first_aspect * 1.55) and last_height < first_height * 0.65:
        repaired[3] = frames[0].copy()
    return repaired


def is_locomotion_motion(motion_id: str) -> bool:
    return motion_id == "walk" or motion_id.startswith(("walk", "fly", "float", "hover", "dash")) or motion_id.endswith("idle")


def locomotion_measure(frame: Image.Image) -> tuple[float, float]:
    # 薄いノイズや飛沫ではなく、不透明な本体の重心と下端を測る。
    data = np.asarray(frame.convert("RGBA"))
    alpha = data[:, :, 3].astype(np.float32)
    mask = alpha >= 128
    if int(mask.sum()) < 64:
        mask = alpha >= 30
    ys, xs = np.where(mask)
    if len(xs) == 0:
        box = alpha_bbox(frame)
        return float(box[0] + box[2]) * 0.5, float(box[3])
    weights = alpha[ys, xs]
    return float(np.average(xs, weights=weights)), float(ys.max() + 1)


def stabilize_locomotion_frames(frames: list[Image.Image]) -> list[Image.Image]:
    # 生成キーフレームはセル内の中心・足元がずれやすい。
    # 移動・待機系だけ身体の重心と下端をそろえ、クロスフェード中の瞬間移動を防ぐ。
    measures = [locomotion_measure(frame) for frame in frames]
    centers = [measure[0] for measure in measures]
    bottoms = [measure[1] for measure in measures]
    target_x = float(np.median(centers))
    target_bottom = float(np.median(bottoms))
    stabilized: list[Image.Image] = []
    for frame, measure in zip(frames, measures, strict=True):
        dx = target_x - measure[0]
        dy = target_bottom - measure[1]
        stabilized.append(translate_frame(frame, dx, dy))
    return stabilized


def write_unit_motion_strip(unit_id: str, motion: dict, frames: list[Image.Image], cell_size: int) -> Path:
    output = motion_work_path(unit_id, motion["id"])
    output.parent.mkdir(parents=True, exist_ok=True)
    if is_locomotion_motion(motion["id"]):
        frames = stabilize_locomotion_frames(frames)
    logical = int(motion.get("frames", 30))
    hit = int(motion.get("hit_frame", round(logical * 0.6)))
    write_sheet(output, (cell_size, cell_size), {"default": {"frames": frames, "fps": 30}}, ground=estimate_ground(frames, cell_size))
    meta = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
    meta["logical_frames"] = logical
    meta["hit_frame"] = hit
    meta["loop"] = bool(motion.get("loop", False))
    meta["times"] = key_times(logical, hit, bool(motion.get("loop", False)))
    output.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"sheet {output}", flush=True)
    return output


def arrange_motion_rows(group: list[dict]) -> list[dict]:
    # Qwen は行ラベルを完全には追跡せず、最も動きの大きいモーションをしばしば2行目へ置く。
    # その傾向に合わせ、先頭が idle/walk のグループでは主動作を2行目、walkを3行目へ配置する。
    if len(group) < 3 or "idle" not in group[0]["id"] or "walk" not in group[1]["id"]:
        return group
    action_index = next((index for index in range(2, len(group)) if not any(key in group[index]["id"] for key in ("hurt", "death", "idle", "walk"))), None)
    if action_index is None:
        return group
    action = group[action_index]
    rest = [motion for index, motion in enumerate(group[2:], 2) if index != action_index]
    return [group[0], action, group[1]] + rest


def split_unit_multi_grid(unit_id: str, motions: list[dict], grid_path: Path, *, overwrite: bool = False) -> list[Path]:
    design, _folder = load_design(unit_id)
    cell_size = cell_size_for(design)
    grid = Image.open(grid_path).convert("RGBA")
    if grid.width != grid.height or grid.width < 512:
        raise ValueError(f"unexpected unit multi-grid size: {grid.size}")
    layout_error = multi_grid_layout_error(grid)
    row_count = 4
    uniform_fallback = False
    if layout_error:
        row_bands = detect_horizontal_row_bands(grid)
        detected_rows = len(row_bands) if 5 <= len(row_bands) <= 7 else None
        if detected_rows is None:
            # 帯が癒合して検出できない場合は、Qwen が等間隔へ詰めて描くことが多いので
            # 5行の等分分割を試す。行が無効なら従来通り下流の検証で弾かれる。
            row_count = 5
            uniform_fallback = True
            row_bands = []
            print(f"{unit_id}: try uniform 5-row grid split after layout error: {layout_error}", flush=True)
        else:
            row_count = detected_rows
            print(f"{unit_id}: use adaptive {row_count}-row grid split after layout error: {layout_error}", flush=True)
    else:
        row_bands = []
    grid_cell = grid.width // 4
    row_bounds: list[tuple[int, int]] = []
    if row_count == 4:
        row_bounds = [(row * grid_cell, (row + 1) * grid_cell) for row in range(4)]
    elif uniform_fallback:
        band_h = grid.height // row_count
        for row in range(4):
            row_bounds.append((row * band_h, (row + 1) * band_h))
    else:
        for row in range(4):
            start_band = row_bands[row]
            # 上下の帯の隙間の中点を境界にすると、次行の欠片を拾わない。
            previous_end = row_bands[row - 1][1] if row > 0 else 0
            y0 = 0 if row == 0 else (previous_end + start_band[0]) // 2
            next_start = row_bands[row + 1][0] if row + 1 < len(row_bands) else grid.height
            y1 = grid.height if row + 1 == len(row_bands) else (start_band[1] + next_start) // 2
            row_bounds.append((y0, y1))
    rows: list[list[Image.Image]] = []
    valid_rows: list[bool] = []
    for row in range(4):
        frames: list[Image.Image] = []
        valid = True
        raw_cells: list[Image.Image] = []
        for col in range(4):
            inset = max(4, grid_cell // 42)
            x0 = col * grid_cell
            if row_count == 4:
                y0 = row * grid_cell
                inner = grid.crop((x0 + inset, y0 + inset, x0 + grid_cell - inset, y0 + grid_cell - inset))
                cell = Image.new("RGBA", (grid_cell, grid_cell), (0, 0, 0, 0))
                cell.alpha_composite(inner, (inset, inset))
            else:
                y0, y1 = row_bounds[row]
                cell = grid.crop((x0, y0, x0 + grid_cell, y1))
            raw_cells.append(cell)
        if row_count != 4:
            # 余分な行へ詰められたグリッドでは、セル高さが4行想定より低い。
            # 同じ行の4フレームへ同じ倍率を掛け、横にはみ出しすぎる場合だけ倍率を下げる。
            scale = grid_cell / max(1.0, float(row_bounds[row][1] - row_bounds[row][0]))
            widths = []
            for cell in raw_cells:
                try:
                    box = alpha_bbox(cell)
                    widths.append(box[2] - box[0])
                except ValueError:
                    pass
            if widths:
                limit = grid_cell * 0.92
                widest = max(widths) * scale
                if widest > limit:
                    scale *= limit / widest
            raw_cells = [scaled_compressed_cell(cell, grid_cell, scale) for cell in raw_cells]
        for col, cell in enumerate(raw_cells):
            raw_cell = RAW / f"{grid_path.stem}_r{row + 1}_k{col + 1}.png"
            cell.save(raw_cell)
            if row < len(motions) and not valid_motion_cell(raw_cell, motions[row]["id"], col, check_edges=False):
                valid = False
            elif row >= len(motions) and not valid_cell(raw_cell, check_edges=False):
                valid = False
            frames.append(clean_character_alpha(cell).resize((cell_size, cell_size), Image.Resampling.LANCZOS))
        rows.append(frames)
        valid_rows.append(valid)
    outputs: list[Path] = []
    bad: list[str] = []
    for row, motion in enumerate(motions):
        if not valid_rows[row]:
            # 余った行は最後のモーションの予備なので、その予備としてだけ使う。
            backup = None
            if row == len(motions) - 1:
                backup = next((index for index in range(len(motions), 4) if valid_rows[index]), None)
            if backup is None:
                bad.append(motion["id"])
                continue
            row = backup
        output = motion_work_path(unit_id, motion["id"])
        if output.exists() and not overwrite:
            print(f"skip {output}", flush=True)
            outputs.append(output)
            continue
        frames = prefer_terminal_death_frames(rows, row, valid_rows, len(motions)) if motion["id"] == "death" else rows[row]
        if motion["id"] == "hurt":
            frames = repair_terminal_hurt_frames(frames)
        outputs.append(write_unit_motion_strip(unit_id, motion, frames, cell_size))
    if bad:
        raise RuntimeError("character validation failed: " + ", ".join(bad))
    return outputs


def make_multi_motions(unit_id: str, *, force: bool = False, seed: int = 16000, resolution: int = 0, attempts: int = 2) -> list[Path]:
    design, _folder = load_design(unit_id)
    cell_size = cell_size_for(design)
    render_resolution = resolution or cell_size * 4
    reference = ROOT / "assets" / "images" / ("golems" if unit_id.startswith("G") else "enemies") / f"{unit_id}_portrait.png"
    motions = list(design.get("motions", []))
    # death は終端ポーズが最重要なので最後のグリッドへ寄せ、余り行を予備バリエーションとして使う
    motions = [motion for motion in motions if motion["id"] != "death"] + [motion for motion in motions if motion["id"] == "death"]
    if not force:
        motions = [motion for motion in motions if not motion_work_path(unit_id, motion["id"]).exists()]
    outputs: list[Path] = []
    for group_index in range(0, len(motions), 4):
        group = motions[group_index:group_index + 4]
        rows = list(group)
        while len(rows) < 4:
            rows.append(rows[-1])
        grid_label = str(group_index // 4 + 1) + ("_partial" if len(group) < 4 else "")
        grid_path = RAW / f"unit_{unit_id}_multi{grid_label}_grid.png"
        rows = arrange_motion_rows(rows)
        prompt = multi_motion_prompt(design, rows)
        print(f"[{time.strftime('%H:%M:%S')}] {unit_id} multi-motion grid {group_index // 4 + 1}: {[m['id'] for m in group]}", flush=True)
        last_error: Exception | None = None
        for attempt in range(max(1, attempts)):
            try:
                generate(BASE, prompt, grid_path, negative=NEG, seed=seed + int(unit_id[1:]) * 181 + group_index * 37 + attempt * 9973,
                         steps=8, reference_paths=[reference], resolution=render_resolution, force=True, use_lora=True,
                         lora_strength=0.7, cfg=1.0, timeout=7200, width=render_resolution, height=render_resolution)
                outputs.extend(split_unit_multi_grid(unit_id, rows[:len(group)], grid_path, overwrite=force))
                break
            except Exception as exc:
                last_error = exc
                print(f"retry {unit_id} grid {grid_label}: {exc}", flush=True)
        else:
            raise RuntimeError(str(last_error))
    return outputs


def translate_frame(frame: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.5 and abs(dy) < 0.5:
        return frame.copy()
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def split_motion_sheet(path: Path, count: int = 4) -> list[Image.Image]:
    sheet = Image.open(path).convert("RGBA")
    cell = sheet.height
    return [sheet.crop((i * cell, 0, (i + 1) * cell, cell)) for i in range(count)]


def combine(unit_id: str, *, force: bool = False) -> Path:
    design, folder = load_design(unit_id)
    output = ROOT / "assets" / "images" / folder / f"{unit_id}_sheet.png"
    if output.exists() and not force:
        print(f"skip {output}")
        return output
    motions = design.get("motions", [])
    missing = [str(motion_work_path(unit_id, m["id"])) for m in motions if not motion_work_path(unit_id, m["id"]).exists()]
    if missing:
        raise FileNotFoundError("missing: " + ", ".join(missing))
    cell_size = cell_size_for(design)
    frames = []
    animations = {}
    ground = None
    content_height = 0
    for index, motion in enumerate(motions):
        mid = motion["id"]
        path = motion_work_path(unit_id, mid)
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        part = split_motion_sheet(path, 4)
        # 敵は進行方向(右)を向く必要があるが、生成は参照ポートレートの向きに
        # 引きずられて混在する。flipマーカーがあるユニットは結合時に水平反転する。
        flip_spec = motion_work_path(unit_id, mid).parent / "flip.txt"
        if flip_spec.exists():
            # "flip"単体=全モーション反転。モーション名の列挙なら該当のみ反転。
            spec = flip_spec.read_text(encoding="utf-8").split()
            if "flip" in spec or mid in spec:
                part = [frame.transpose(Image.FLIP_LEFT_RIGHT) for frame in part]
        # 生成が逆順で出力されることがある(deathが復活に見える等)ため、
        # reverseマーカーに列挙されたモーションはフレーム順を逆転する。
        rev_spec = motion_work_path(unit_id, mid).parent / "reverse.txt"
        if rev_spec.exists() and mid in rev_spec.read_text(encoding="utf-8").split():
            part = list(reversed(part))
        # フレーム単位の並べ替え。reorder.txtに「<motion> <i0> <i1> <i2> <i3>」と
        # 書くと、その順にフレームを並べ替える(death終端が中立立ちに戻る等、
        # 再生成でも崩壊終端が得られない場合の最終手段)。
        reo_spec = motion_work_path(unit_id, mid).parent / "reorder.txt"
        if reo_spec.exists():
            for line in reo_spec.read_text(encoding="utf-8").splitlines():
                tokens = line.split()
                if len(tokens) == 5 and tokens[0] == mid:
                    order = [int(x) for x in tokens[1:]]
                    if sorted(order) == [0, 1, 2, 3]:
                        part = [part[i] for i in order]
        if is_locomotion_motion(mid):
            part = stabilize_locomotion_frames(part)
        if index == 0:
            content_height = max(alpha_bbox(frame)[3] - alpha_bbox(frame)[1] for frame in part)
        part_ground = estimate_ground(part, cell_size)
        if ground is None:
            ground = part_ground
        dx = float(ground[0]) - float(part_ground[0])
        dy = float(ground[1]) - float(part_ground[1])
        # 生成時点で同じ中心・基線へ揃っているため、翼尾や崩壊破片に偏った
        # 推定groundへ過剰に引きずらない。大きな補正はセル端欠けの原因になる。
        dx = max(-12.0, min(12.0, dx))
        dy = max(-12.0, min(12.0, dy))
        frames.extend(translate_frame(frame, dx, dy) for frame in part)
        logical = int(motion.get("frames", 30))
        hit = int(motion.get("hit_frame", round(logical * 0.6)))
        animations[mid] = {
            "start": index * 4,
            "frames": 4,
            "fps": 30,
            "logical_frames": logical,
            "hit_frame": hit,
            "loop": bool(motion.get("loop", False)),
            "times": meta.get("times", key_times(logical, hit, bool(motion.get("loop", False)))),
        }
    columns = 4
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGBA", (columns * cell_size, rows * cell_size), (0, 0, 0, 0))
    for frame_index, frame in enumerate(frames):
        sheet.alpha_composite(frame, (frame_index % columns * cell_size, frame_index // columns * cell_size))
    output.parent.mkdir(parents=True, exist_ok=True)
    save_png(sheet, output)
    meta = {"cell_width": cell_size, "cell_height": cell_size, "columns": columns, "animations": animations, "ground": ground,
            "content_height": content_height}
    # 幅の広い大型シート(竜等)は高さ正規化だけでは過剰に大きく見えるため、
    # display_scale.txtに倍率を書くとjsonへ引き継ぐ(例: 0.6)。
    scale_spec = motion_work_path(unit_id, motions[0]["id"]).parent / "display_scale.txt"
    if scale_spec.exists():
        try:
            meta["display_scale"] = float(scale_spec.read_text(encoding="utf-8").strip())
        except ValueError:
            pass
    output.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    comfy_enemy_fx.update_asset_list(("golem_" if unit_id.startswith("G") else "enemy_") + unit_id + "_sheet")
    print(f"sheet {output}", flush=True)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit")
    parser.add_argument("motion", nargs="?")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--seed", type=int, default=16000)
    parser.add_argument("--resolution", type=int, default=0, help="0 uses the final cell size times the grid width")
    parser.add_argument("--combine", action="store_true")
    parser.add_argument("--all", action="store_true", help="generate every designed motion for the unit")
    parser.add_argument("--multi", action="store_true", help="generate missing motions in batches of four rows")
    args = parser.parse_args()
    if args.multi:
        make_multi_motions(args.unit, force=args.force, seed=args.seed, resolution=args.resolution)
        if args.combine:
            combine(args.unit, force=args.force)
    elif args.all:
        design, _folder = load_design(args.unit)
        for motion in design.get("motions", []):
            make_motion(args.unit, motion["id"], force=args.force, seed=args.seed, resolution=args.resolution)
        if args.combine:
            combine(args.unit, force=args.force)
    elif args.combine:
        combine(args.unit, force=args.force)
    elif args.motion:
        make_motion(args.unit, args.motion, force=args.force, seed=args.seed, resolution=args.resolution)
    else:
        parser.error("motion, --all, or --combine is required")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
