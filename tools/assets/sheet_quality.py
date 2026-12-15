"""Audit sprite-sheet structure, alpha coverage, motion deltas, and final-frame consistency."""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RULES_PATH = Path(__file__).with_name("sheet_quality_rules.json")
SCAN_ROOTS = (
    ROOT / "assets/images/fx",
    ROOT / "assets/images/golems",
    ROOT / "assets/images/enemies",
    ROOT / "assets/images/moles",
    ROOT / "assets/images/bases",
)
ALPHA_THRESHOLD = 30


def rel(path: Path) -> str:
    return path.relative_to(ROOT / "assets/images").as_posix()


def metadata_path_for(path: Path) -> Path:
    direct = path.with_suffix(".json")
    if direct.exists():
        return direct
    if path.name.endswith("_sheet.png"):
        alias = path.with_name(path.name[:-len("_sheet.png")] + ".json")
        if alias.exists():
            return alias
    return direct


def category_for(path: Path) -> str:
    parts = path.relative_to(ROOT / "assets/images").parts
    if parts[0] == "fx":
        if len(parts) > 2 and parts[1] == "enemies":
            return "fx_enemy"
        if len(parts) > 2 and parts[1] == "golems":
            return "fx_golem"
        return "fx_common"
    if parts[0] == "golems":
        return "unit_golem"
    if parts[0] == "moles":
        return "unit_mole"
    if parts[0] == "bases":
        return "base_sheet"
    return "unit_enemy"


def load_rules(path: Path = RULES_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def kind_for(path: Path, rules: dict[str, Any]) -> str:
    stem = path.stem.lower()
    for kind in rules.get("kinds", []):
        if any(pattern in stem for pattern in kind.get("patterns", [])):
            return str(kind.get("name", ""))
    return "default"


def merged_rules(path: Path, category: str, rules: dict[str, Any]) -> tuple[dict[str, float], str, str]:
    merged = dict(rules.get("categories", {}).get(category, {}))
    kind = kind_for(path, rules)
    for entry in rules.get("kinds", []):
        if entry.get("name") == kind:
            merged.update(entry.get("rules", {}))
            break
    key = rel(path)
    merged.update(rules.get("key_rules", {}).get(key, {}))
    exception = rules.get("exceptions", {}).get(key, {})
    merged.update(exception.get("rules", {}))
    return merged, kind, str(exception.get("reason", ""))


def frame_at(sheet: np.ndarray, meta: dict[str, Any], index: int) -> np.ndarray:
    cell_w = int(meta.get("cell_width", 256))
    cell_h = int(meta.get("cell_height", cell_w))
    columns = int(meta.get("columns", max(1, sheet.shape[1] // cell_w)))
    x = (index % columns) * cell_w
    y = (index // columns) * cell_h
    return sheet[y:y + cell_h, x:x + cell_w]


def frame_metrics(frame: np.ndarray) -> dict[str, Any]:
    rgba = frame.astype(np.float32)
    alpha = rgba[:, :, 3]
    visible = alpha > ALPHA_THRESHOLD
    count = int(visible.sum())
    total = float(alpha.size)
    weights = alpha / 255.0
    weight_sum = float(weights.sum())
    if weight_sum > 0.0:
        mean_rgb = [float((rgba[:, :, channel] * weights).sum() / weight_sum / 255.0) for channel in range(3)]
        yy, xx = np.indices(alpha.shape)
        centroid = [float((xx * weights).sum() / weight_sum / alpha.shape[1]), float((yy * weights).sum() / weight_sum / alpha.shape[0])]
    else:
        mean_rgb = [0.0, 0.0, 0.0]
        centroid = [0.5, 0.5]
    mean_alpha = float(alpha[visible].mean()) if count else 0.0
    edge_width = max(2, min(frame.shape[0], frame.shape[1]) // 32)
    edge_mask = np.zeros(alpha.shape, dtype=bool)
    edge_mask[:edge_width, :] = True
    edge_mask[-edge_width:, :] = True
    edge_mask[:, :edge_width] = True
    edge_mask[:, -edge_width:] = True
    if count:
        ys, xs = np.where(visible)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)]
    else:
        bbox = [0, 0, 0, 0]
    return {
        "occupancy": count / total,
        "mean_alpha": mean_alpha,
        "mean_rgb": mean_rgb,
        "centroid": centroid,
        "bbox": bbox,
        "edge_occupancy": float((visible & edge_mask).sum() / edge_mask.sum()),
    }


def frame_delta(previous: np.ndarray, current: np.ndarray) -> float:
    prev = previous.astype(np.float32)
    cur = current.astype(np.float32)
    alpha_delta = float(np.abs(prev[:, :, 3] - cur[:, :, 3]).mean() / 255.0)
    union = (prev[:, :, 3] > ALPHA_THRESHOLD) | (cur[:, :, 3] > ALPHA_THRESHOLD)
    if not union.any():
        return alpha_delta
    rgb_delta = float(np.abs(prev[:, :, :3] - cur[:, :, :3]).mean(axis=2)[union].mean() / 255.0)
    return alpha_delta * 0.55 + rgb_delta * 0.45


def rgb_delta(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((a[channel] - b[channel]) ** 2 for channel in range(3)) / 3.0)


def scan_sheet(path: Path, rules: dict[str, Any]) -> dict[str, Any]:
    category = category_for(path)
    thresholds, kind, exception_reason = merged_rules(path, category, rules)
    result: dict[str, Any] = {
        "path": rel(path),
        "category": category,
        "kind": kind,
        "exception_reason": exception_reason,
        "errors": [],
        "warnings": [],
        "animations": {},
    }
    meta_path = metadata_path_for(path)
    if not meta_path.exists():
        result["errors"].append({"code": "missing_metadata", "message": f"missing {meta_path.name}"})
        return result
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as exc:
        result["errors"].append({"code": "invalid_metadata", "message": str(exc)})
        return result
    try:
        sheet = np.asarray(Image.open(path).convert("RGBA"))
    except Exception as exc:
        result["errors"].append({"code": "invalid_image", "message": str(exc)})
        return result
    if not meta.get("animations") and meta.get("frames") and meta.get("size"):
        size = int(meta["size"])
        meta = dict(meta)
        meta["cell_width"] = size
        meta["cell_height"] = size
        meta["columns"] = max(1, sheet.shape[1] // size)
        meta["animations"] = {"default": {"start": 0, "frames": int(meta["frames"]), "fps": int(meta.get("fps", 12))}}

    cell_w = int(meta.get("cell_width", 0) or 0)
    cell_h = int(meta.get("cell_height", cell_w) or 0)
    columns = int(meta.get("columns", 0) or 0)
    if cell_w <= 0 or cell_h <= 0 or columns <= 0:
        result["errors"].append({"code": "invalid_cell_metadata", "message": "cell_width/cell_height/columns must be positive"})
        return result
    if sheet.shape[1] % cell_w != 0 or sheet.shape[0] % cell_h != 0:
        result["errors"].append({"code": "dimension_mismatch", "message": f"image {sheet.shape[1]}x{sheet.shape[0]} is not divisible by cell {cell_w}x{cell_h}"})
    rows = sheet.shape[0] // cell_h if cell_h else 0
    capacity = rows * columns
    animations = meta.get("animations", {})
    if not isinstance(animations, dict) or not animations:
        result["errors"].append({"code": "missing_animations", "message": "animations metadata is empty"})
        return result

    for name, animation in sorted(animations.items(), key=lambda item: item[1].get("start", 0)):
        start = int(animation.get("start", 0))
        count = int(animation.get("frames", 0))
        if count <= 0:
            result["errors"].append({"code": "empty_animation", "message": f"{name}: frame count is zero"})
            continue
        if start < 0 or start + count > capacity:
            result["errors"].append({"code": "frame_range", "message": f"{name}: frames {start}..{start + count - 1} exceed sheet capacity {capacity}"})
            continue
        frames = [frame_at(sheet, meta, start + index) for index in range(count)]
        metrics = [frame_metrics(frame) for frame in frames]
        occupancies = [metric["occupancy"] for metric in metrics]
        alphas = [metric["mean_alpha"] for metric in metrics]
        deltas = [frame_delta(frames[index - 1], frames[index]) for index in range(1, count)]
        mean_delta = float(np.mean(deltas)) if deltas else 0.0
        max_occupancy = max(occupancies)
        mean_alpha = float(np.mean(alphas))
        occupancy_cv = float(np.std(occupancies) / max(np.mean(occupancies), 0.0001))
        final_color_delta = rgb_delta(metrics[-2]["mean_rgb"], metrics[-1]["mean_rgb"]) if count >= 2 else 0.0
        max_edge_occupancy = max(metric["edge_occupancy"] for metric in metrics)
        display = meta.get("display", {}) if isinstance(meta.get("display", {}), dict) else {}
        display_scale = float(display.get("scale", 1.0)) if category.startswith("fx") else 1.0
        display_alpha = float(display.get("alpha_scale", 1.0)) if category.startswith("fx") else 1.0
        effective_occupancies = [value * display_scale * display_scale for value in occupancies]
        effective_max_occupancy = max(effective_occupancies)
        effective_mean_alpha = min(255.0, mean_alpha * display_alpha)
        effective_final_vanish_ratio = effective_occupancies[-1] / max(effective_max_occupancy, 0.0001)
        final_vanish_ratio = occupancies[-1] / max(max_occupancy, 0.0001)
        animation_summary = {
            "frames": count,
            "max_occupancy": round(max_occupancy, 5),
            "mean_occupancy": round(float(np.mean(occupancies)), 5),
            "mean_alpha": round(mean_alpha, 2),
            "mean_frame_delta": round(mean_delta, 5),
            "occupancy_cv": round(occupancy_cv, 4),
            "final_color_delta": round(final_color_delta, 4),
            "final_vanish_ratio": round(final_vanish_ratio, 4),
            "max_edge_occupancy": round(max_edge_occupancy, 4),
            "effective_max_occupancy": round(effective_max_occupancy, 5),
            "effective_mean_alpha": round(effective_mean_alpha, 2),
            "effective_final_vanish_ratio": round(effective_final_vanish_ratio, 4),
            "frame_metrics": metrics,
        }
        result["animations"][name] = animation_summary

        warns = result["warnings"]
        label = f"{rel(path)}:{name}"
        if effective_max_occupancy < float(thresholds.get("min_max_occupancy", 0.0)):
            warns.append({"code": "low_occupancy", "animation": name, "value": round(effective_max_occupancy, 5), "raw_value": round(max_occupancy, 5), "threshold": thresholds.get("min_max_occupancy"), "message": f"{label} effective max occupancy {effective_max_occupancy:.3%}"})
        if effective_mean_alpha < float(thresholds.get("min_mean_alpha", 0.0)):
            warns.append({"code": "low_alpha", "animation": name, "value": round(effective_mean_alpha, 2), "raw_value": round(mean_alpha, 2), "threshold": thresholds.get("min_mean_alpha"), "message": f"{label} effective mean alpha {effective_mean_alpha:.1f}"})
        if mean_delta < float(thresholds.get("min_mean_frame_delta", 0.0)):
            warns.append({"code": "static_sequence", "animation": name, "value": round(mean_delta, 5), "threshold": thresholds.get("min_mean_frame_delta"), "message": f"{label} frames are nearly static"})
        if occupancy_cv > float(thresholds.get("max_occupancy_cv", 99.0)):
            warns.append({"code": "occupancy_jump", "animation": name, "value": round(occupancy_cv, 3), "threshold": thresholds.get("max_occupancy_cv"), "message": f"{label} occupancy jumps between frames"})
        lower_name = name.lower()
        allows_vanish = any(word in lower_name for word in ("death", "spawn", "evade", "hide", "teleport")) or kind == "dissipating"
        vanish_limit = 0.003 if category.startswith("fx") else 0.12
        if final_vanish_ratio < vanish_limit and not allows_vanish:
            warns.append({"code": "final_vanishes", "animation": name, "value": round(final_vanish_ratio, 4), "message": f"{label} final frame nearly disappears"})
        if final_color_delta > float(thresholds.get("max_final_color_delta", 99.0)) and not allows_vanish:
            warns.append({"code": "final_color_jump", "animation": name, "value": round(final_color_delta, 4), "threshold": thresholds.get("max_final_color_delta"), "message": f"{label} final frame color changes sharply"})
        if category.startswith("unit") and "spawn" in lower_name and count >= 2:
            previous_bbox = metrics[-2]["bbox"]
            final_bbox = metrics[-1]["bbox"]
            previous_height = max(1, previous_bbox[3] - previous_bbox[1])
            final_height = max(0, final_bbox[3] - final_bbox[1])
            height_ratio = final_height / float(previous_height)
            centroid_distance = math.dist(metrics[-2]["centroid"], metrics[-1]["centroid"])
            occupancy_ratio = occupancies[-1] / max(occupancies[-2], 0.0001)
            if height_ratio < 0.55 or centroid_distance > 0.18 or occupancy_ratio < 0.55:
                warns.append({"code": "final_shape_jump", "animation": name, "value": round(min(height_ratio, occupancy_ratio), 4), "centroid_distance": round(centroid_distance, 4), "message": f"{label} final spawn frame shape or position changes sharply"})
        if max_edge_occupancy > float(thresholds.get("max_edge_occupancy", 99.0)):
            warns.append({"code": "edge_overflow", "animation": name, "value": round(max_edge_occupancy, 4), "threshold": thresholds.get("max_edge_occupancy"), "message": f"{label} reaches the cell edge"})
        # セル跨ぎ断片の検出: 主成分と接続していない小さなアルファ成分が
        # セル上下端に接している場合、隣接行のキャラクター断片の混入とみなす。
        # 武器やオーブ等の正当な離れ部品を誤検出しないよう、ユニット系かつ
        # 主成分比15%以下・端24px以内に接するものだけを対象とする。
        if category.startswith("unit") and not any(word in lower_name for word in ("death", "spawn", "evade", "hide", "teleport")):
            try:
                from scipy import ndimage
                bleed_frames = 0
                for frame in frames:
                    alpha = frame[:, :, 3]
                    mask = alpha > 40
                    if not mask.any():
                        continue
                    labels, count_labels = ndimage.label(mask, structure=np.ones((3, 3)))
                    if count_labels <= 1:
                        continue
                    sizes = ndimage.sum(mask, labels, range(1, count_labels + 1))
                    main_label = int(np.argmax(sizes)) + 1
                    main_size = float(sizes[main_label - 1])
                    fh = mask.shape[0]
                    for comp_label in range(1, count_labels + 1):
                        if comp_label == main_label or sizes[comp_label - 1] > main_size * 0.15:
                            continue
                        comp = labels == comp_label
                        ys, xs = np.nonzero(comp)
                        if len(ys) == 0:
                            continue
                        if not (ys.min() < 24 or ys.max() >= fh - 24):
                            continue
                        # セル跨ぎ断片は水平に切断されるため横長の帯状になる。
                        # オーブ等の正当な離れ部品(コンパクトな形)と区別するため
                        # 幅対高さ比2以上を条件とする。
                        bw = xs.max() - xs.min() + 1
                        bh = ys.max() - ys.min() + 1
                        if bw >= bh * 2 and bw >= 24:
                            bleed_frames += 1
                            break
                if bleed_frames:
                    warns.append({"code": "cell_bleed_fragment", "animation": name, "value": bleed_frames, "message": f"{label} has disconnected fragments touching the cell edge in {bleed_frames} frame(s)"})
            except ImportError:
                pass
    return result


def missing_asset_list_sheets() -> list[dict[str, Any]]:
    asset_list = ROOT / "docs/ASSET_LIST.csv"
    if not asset_list.exists():
        return []
    missing: list[dict[str, Any]] = []
    with asset_list.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            raw_path = str(row.get("path", "")).strip()
            status = str(row.get("status", "")).strip()
            if not raw_path.endswith("_sheet.png") or not status or "未着手" in status:
                continue
            path = ROOT / raw_path
            if path.exists():
                continue
            try:
                display_path = path.relative_to(ROOT / "assets/images").as_posix()
            except ValueError:
                display_path = raw_path
            missing.append({
                "path": display_path,
                "category": "asset_list",
                "kind": "default",
                "exception_reason": "",
                "errors": [{"code": "missing_asset_list_sheet", "message": f"ASSET_LIST marks {row.get('asset_id', display_path)} as created, but {raw_path} is missing"}],
                "warnings": [],
                "animations": {},
            })
    return missing


def scan(paths: list[Path], rules: dict[str, Any]) -> dict[str, Any]:
    sheets = [scan_sheet(path, rules) for path in paths]
    sheets.extend(missing_asset_list_sheets())
    by_category: dict[str, list[dict[str, Any]]] = {}
    for sheet in sheets:
        if sheet["errors"]:
            continue
        maxima = [animation["max_occupancy"] for animation in sheet["animations"].values()]
        effective_maxima = [animation.get("effective_max_occupancy", animation["max_occupancy"]) for animation in sheet["animations"].values()]
        if maxima:
            sheet["sheet_max_occupancy"] = max(maxima)
            sheet["sheet_effective_max_occupancy"] = max(effective_maxima)
            by_category.setdefault(sheet["category"], []).append(sheet)
    medians: dict[str, float] = {}
    for category, entries in by_category.items():
        values = sorted(entry["sheet_effective_max_occupancy"] for entry in entries)
        medians[category] = float(np.median(values)) if values else 0.0
    for sheet in sheets:
        median = medians.get(sheet["category"], 0.0)
        value = sheet.get("sheet_effective_max_occupancy", 0.0)
        if median > 0.0 and value > 0.0 and sheet["kind"] == "default":
            ratio = value / median
            sheet["category_occupancy_ratio"] = round(ratio, 3)
            if ratio < 0.35 or ratio > 2.8:
                sheet["warnings"].append({"code": "scale_outlier", "value": round(ratio, 3), "category_median": round(median, 5), "message": f"{sheet['path']} effective occupancy is {ratio:.2f}x the category median"})
    error_count = sum(len(sheet["errors"]) for sheet in sheets)
    warning_count = sum(len(sheet["warnings"]) for sheet in sheets)
    return {
        "summary": {
            "sheets": len(sheets),
            "errors": error_count,
            "warnings": warning_count,
            "category_median_max_occupancy": {key: round(value, 5) for key, value in sorted(medians.items())},
        },
        "sheets": sheets,
    }


def sheet_paths(extra: list[str]) -> list[Path]:
    if extra:
        return [Path(value).resolve() for value in extra]
    paths: list[Path] = []
    for root in SCAN_ROOTS:
        if root.exists():
            paths.extend(sorted(root.rglob("*_sheet.png")))
    return sorted(paths)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", nargs="*", help="optional sheet PNG paths; defaults to all fx/golem/enemy sheets")
    parser.add_argument("--rules", default=str(RULES_PATH))
    parser.add_argument("--out", default="", help="write the full JSON report here")
    parser.add_argument("--fail-warnings", action="store_true", help="return nonzero when warnings exist")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()
    rules = load_rules(Path(args.rules))
    report = scan(sheet_paths(args.sheets), rules)
    if args.out:
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if not args.quiet:
        summary = report["summary"]
        print(f"sheet quality: {summary['sheets']} sheets, {summary['errors']} errors, {summary['warnings']} warnings")
        print("category median max occupancy: " + json.dumps(summary["category_median_max_occupancy"], sort_keys=True))
        shown = 0
        for sheet in report["sheets"]:
            for error in sheet["errors"]:
                print(f"ERROR {sheet['path']}: {error['message']}")
                shown += 1
            for warning in sheet["warnings"]:
                if shown >= 80:
                    continue
                print(f"WARN  {warning['message']}")
                shown += 1
        remaining = summary["errors"] + summary["warnings"] - shown
        if remaining > 0:
            print(f"... {remaining} additional findings; see JSON report")
    if report["summary"]["errors"]:
        return 1
    return 1 if args.fail_warnings and report["summary"]["warnings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
