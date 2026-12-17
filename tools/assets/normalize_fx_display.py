"""Measure FX sheets and write display-normalization metadata into their JSON files."""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from sheet_quality import load_rules, scan_sheet  # noqa: E402

FX_ROOT = ROOT / "assets/images/fx"
VERSION = 1
ALPHA_TARGET = 195.0
ALPHA_SCALE_MIN = 0.92
ALPHA_SCALE_MAX = 1.18
EDGE_LIMIT = 0.95

# kind ごとの、セル内の最大不透明占有率の目標。方向性のあるものは低めにし、
# はみ出しと拡大しすぎを防ぐ。極端に薄いシートは DF-FX-02 の対象なので、ここでは世代差を
# 揃える範囲に clamp する。
KIND_RULES: dict[str, dict[str, float]] = {
    "aura": {"target": 0.115, "min_scale": 0.68, "max_scale": 1.32},
    "beam": {"target": 0.120, "min_scale": 0.70, "max_scale": 1.20},
    "burst": {"target": 0.120, "min_scale": 0.68, "max_scale": 1.32},
    "circle": {"target": 0.095, "min_scale": 0.70, "max_scale": 1.28},
    "dust": {"target": 0.100, "min_scale": 0.70, "max_scale": 1.28},
    "fall": {"target": 0.115, "min_scale": 0.70, "max_scale": 1.24},
    "heal": {"target": 0.085, "min_scale": 0.68, "max_scale": 1.30},
    "projectile": {"target": 0.105, "min_scale": 0.70, "max_scale": 1.24},
    "shock": {"target": 0.110, "min_scale": 0.68, "max_scale": 1.28},
    "slash": {"target": 0.090, "min_scale": 0.70, "max_scale": 1.20},
}
DEFAULT_RULE = {"target": 0.110, "min_scale": 0.70, "max_scale": 1.25}

COMMON_KINDS = {
    "hit": "burst",
    "aoe": "shock",
    "heal": "heal",
    "burn": "aura",
    "freeze": "aura",
    "slow": "aura",
    "barrier": "aura",
    "lightning": "beam",
    "revive": "heal",
    "base_hit": "burst",
    "ore_pop": "burst",
    "dig_dust": "dust",
    "levelup": "heal",
    "rebirth": "heal",
    "tea_heal": "heal",
    "spawn": "circle",
    "boss_aura": "aura",
    "gacha_rays": "beam",
    "gacha_radial": "burst",
    "gacha_rainbow": "aura",
    "gacha_confetti": "burst",
    "gacha_sparkle": "heal",
}


def _word_forms(word: str) -> list[str]:
    # 語幹変化までは推測しない。circling→circle / sparkling→sparkle のような
    # 分類済み演出の意図しない再分類を避け、単語と単純な複数形だけを見る。
    return [word, word + "s", word + "es"]


def id_token_match(id_text: str, word: str) -> bool:
    """snake_case id を意味単位で見る（uppercut→cut、rainbow→rainを防ぐ）。"""
    tokens = [token for token in id_text.split("_") if token]
    return any(token in _word_forms(word) or (word == "beam" and token.endswith("beam")) for token in tokens)


def description_word_match(description: str, word: str) -> bool:
    """説明文を英単語境界で見る。spraying→ray / narrow→arrow を防ぐ。"""
    if " " in word:
        return word in description
    return any(re.search(r"(^|[^A-Za-z0-9])" + re.escape(form) + r"([^A-Za-z0-9]|$)", description) for form in _word_forms(word))


def has_any_effect(id_text: str, description: str, words: list[str]) -> bool:
    return any(id_token_match(id_text, word) or description_word_match(description, word) for word in words)


def classify_effect(effect: dict[str, Any], attack_type: str) -> str:
    """FxClassification.effective_kind と同じ、実行時の表示種別を返す。"""
    explicit = str(effect.get("kind", ""))
    if explicit in KIND_RULES:
        return explicit
    id_text = str(effect.get("id", "")).lower()
    description = str(effect.get("description_en", "")).lower()

    def has_any(words: list[str]) -> bool:
        return has_any_effect(id_text, description, words)

    anchor = str(effect.get("anchor", ""))
    phase = str(effect.get("phase", ""))
    ground_impact = anchor in ["ground_target", "target"] and phase in ["impact", "linger"]
    falls_from_sky = has_any(["meteor", "falling", "drop from", "star fall", "comet"]) or (id_token_match(id_text, "rain") or description_word_match(description, "rain"))
    traveling_phase = phase in ["main", ""]
    if has_any(["footstep", "step", "puff", "skid", "landing dust"]) and anchor in ["self", ""]:
        kind = "dust"
    elif anchor == "sky_above_target" or (falls_from_sky and not ground_impact):
        kind = "fall"
    elif anchor == "projectile" or (traveling_phase and has_any(["projectile", "orb", "bolt", "fireball", "arrow", "needle", "bullet", "shot", "missile", "throw", "rolling", "boulder"])):
        kind = "projectile"
    elif traveling_phase and any(id_token_match(id_text, word) for word in ["breath", "beam", "ray", "laser", "stream", "torrent", "jet"]):
        # beam化は演出の主属性なので id 主体で決める。説明文の sun-ray / light rays 等の装飾語では伸ばさない。
        kind = "beam"
    elif has_any(["circle", "rune", "sigil", "glyph", "seal"]):
        kind = "circle"
    elif has_any(["heal", "sparkle", "leaf", "petal", "note", "blessing", "restore", "revive"]):
        kind = "heal"
    elif has_any(["slash", "arc", "claw", "blade", "cut", "rake", "swing", "sweep", "crescent"]) and not (anchor in ["target", "ground_target"] and phase in ["impact", "linger"]):
        # 斬撃シートは術者位置に描くため、着弾点の爆発・火花を術者へ戻さない。
        kind = "slash"
    elif has_any(["shockwave", "quake", "ring", "wave", "crack", "dust", "stomp", "slam"]):
        kind = "shock"
    elif has_any(["impact", "hit", "burst", "shard", "spark", "explosion", "flash"]) or str(effect.get("phase", "")) == "impact":
        kind = "burst"
    elif has_any(["aura", "shield", "barrier", "glow", "chain", "link"]):
        kind = "aura"
    else:
        kind = "burst" if attack_type == "melee" else "aura"

    sync = str(effect.get("sync", ""))
    on_attack = sync.startswith("attack") or sync.startswith("heal") or sync.startswith("buff")
    if not on_attack and kind in ["projectile", "beam", "fall", "slash"]:
        kind = "aura" if kind != "slash" else "burst"
    return kind


def load_effect_kinds() -> dict[tuple[str, str], str]:
    result: dict[tuple[str, str], str] = {}
    for filename in ["golem_designs.json", "enemy_designs.json"]:
        designs = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
        for unit in designs:
            attack_type = str(unit.get("attack", {}).get("type", ""))
            for effect in unit.get("effects", []):
                result[(str(unit["id"]), str(effect["id"]))] = classify_effect(effect, attack_type)
    return result


def kind_for_sheet(path: Path, effect_kinds: dict[tuple[str, str], str]) -> str:
    stem = path.name[:-len("_sheet.png")]
    if stem in COMMON_KINDS:
        return COMMON_KINDS[stem]
    if path.parent.name in ["golems", "enemies"] and "_" in stem:
        unit_id, effect_id = stem.split("_", 1)
        return effect_kinds.get((unit_id, effect_id), "burst")
    return "burst"


def frame_capacities(meta: dict[str, Any]) -> tuple[int, int, int, int]:
    cell_w = int(meta.get("cell_width", 256))
    cell_h = int(meta.get("cell_height", cell_w))
    columns = int(meta.get("columns", 1))
    count = 0
    for animation in meta.get("animations", {}).values():
        count = max(count, int(animation.get("start", 0)) + int(animation.get("frames", 1)))
    return cell_w, cell_h, columns, count


def edge_cap(scan: dict[str, Any], cell_w: int, cell_h: int) -> float:
    """中心拡大したときセル端を超えない拡大上限。方向性エフェクトの clipping 防止。"""
    max_ratio = 0.0
    cx = cell_w * 0.5
    cy = cell_h * 0.5
    for animation in scan.get("animations", {}).values():
        for metric in animation.get("frame_metrics", []):
            x0, y0, x1, y1 = metric.get("bbox", [0, 0, 0, 0])
            if x1 <= x0 or y1 <= y0:
                continue
            rx = max(abs(float(x0) - cx), abs(float(x1) - cx)) / max(1.0, cx)
            ry = max(abs(float(y0) - cy), abs(float(y1) - cy)) / max(1.0, cy)
            max_ratio = max(max_ratio, rx, ry)
    if max_ratio <= 0.0:
        return 2.0
    return EDGE_LIMIT / max_ratio


def beam_width_metrics(scan: dict[str, Any], cell_w: int) -> tuple[float, float]:
    """beamシート内で実際に光線が占有する幅比率と、bbox中心の横位置比率。"""
    max_width = 0.0
    center_x = cell_w * 0.5
    for animation in scan.get("animations", {}).values():
        for metric in animation.get("frame_metrics", []):
            x0, _y0, x1, _y1 = metric.get("bbox", [0, 0, 0, 0])
            width = float(x1 - x0)
            if width > max_width:
                max_width = width
                center_x = (float(x0) + float(x1)) * 0.5
    width_ratio = min(max(max_width / max(1.0, float(cell_w)), 0.25), 1.0)
    center_ratio = min(max(center_x / max(1.0, float(cell_w)), 0.0), 1.0)
    return width_ratio, center_ratio


def normalization_for(path: Path, scan: dict[str, Any], kind: str) -> dict[str, Any] | None:
    if scan.get("errors") or not scan.get("animations"):
        return None
    animation = next(iter(scan["animations"].values()))
    measured = float(animation.get("max_occupancy", 0.0))
    mean_alpha = float(animation.get("mean_alpha", 0.0))
    if measured <= 0.0:
        return None
    meta_path = path.with_suffix(".json")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    cell_w, cell_h, _columns, _count = frame_capacities(meta)
    rule = KIND_RULES.get(kind, DEFAULT_RULE)
    raw_scale = math.sqrt(float(rule["target"]) / measured)
    scale = min(max(raw_scale, float(rule["min_scale"])), float(rule["max_scale"]))
    cap = edge_cap(scan, cell_w, cell_h)
    if scale > 1.0:
        scale = min(scale, cap)
    alpha_scale = ALPHA_TARGET / max(mean_alpha, 1.0)
    alpha_scale = min(max(alpha_scale, ALPHA_SCALE_MIN), ALPHA_SCALE_MAX)
    display = {
        "version": VERSION,
        "kind": kind,
        "measured_max_occupancy": round(measured, 5),
        "measured_mean_alpha": round(mean_alpha, 2),
        "target_max_occupancy": float(rule["target"]),
        "scale": round(scale, 4),
        "alpha_scale": round(alpha_scale, 4),
        "edge_cap": round(cap, 4),
        "occupancy_cv": round(float(animation.get("occupancy_cv", 0.0)), 4),
    }
    if kind == "beam":
        width_ratio, center_ratio = beam_width_metrics(scan, cell_w)
        display["beam_width_ratio"] = round(width_ratio, 4)
        display["beam_center_ratio"] = round(center_ratio, 4)
    return display


def scan_all() -> dict[Path, dict[str, Any]]:
    rules = load_rules()
    result: dict[Path, dict[str, Any]] = {}
    for path in sorted(FX_ROOT.rglob("*_sheet.png")):
        result[path] = scan_sheet(path, rules)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--out", default="", help="summary report JSON path")
    args = parser.parse_args()

    effect_kinds = load_effect_kinds()
    scans = scan_all()
    rows: list[dict[str, Any]] = []
    skipped: list[str] = []
    for path, scan in scans.items():
        kind = kind_for_sheet(path, effect_kinds)
        display = normalization_for(path, scan, kind)
        if display is None:
            skipped.append(path.relative_to(ROOT).as_posix())
            continue
        meta_path = path.with_suffix(".json")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["display"] = display
        if not args.dry_run:
            meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        measured = float(display["measured_max_occupancy"])
        scale = float(display["scale"])
        rows.append({
            "path": path.relative_to(ROOT).as_posix(),
            "category": scan.get("category", ""),
            "kind": kind,
            "measured_max_occupancy": measured,
            "measured_mean_alpha": float(display["measured_mean_alpha"]),
            "scale": scale,
            "alpha_scale": float(display["alpha_scale"]),
            "effective_max_occupancy": measured * scale * scale,
            "effective_mean_alpha": min(255.0, float(display["measured_mean_alpha"]) * float(display["alpha_scale"])),
            "edge_capped": scale >= float(display["edge_cap"]) - 0.0001,
            "occupancy_cv": float(display["occupancy_cv"]),
        })

    summary: dict[str, Any] = {"count": len(rows), "skipped": skipped, "kinds": {}}
    for row in rows:
        entry = summary["kinds"].setdefault(row["kind"], {"count": 0, "scale_min": 99.0, "scale_max": 0.0, "effective_occupancies": [], "edge_capped": 0})
        entry["count"] += 1
        entry["scale_min"] = min(entry["scale_min"], row["scale"])
        entry["scale_max"] = max(entry["scale_max"], row["scale"])
        entry["effective_occupancies"].append(row["effective_max_occupancy"])
        entry["edge_capped"] += 1 if row["edge_capped"] else 0
    for entry in summary["kinds"].values():
        values = sorted(entry.pop("effective_occupancies"))
        entry["effective_median"] = round(values[len(values) // 2], 5) if values else 0.0
        entry["scale_min"] = round(entry["scale_min"], 4)
        entry["scale_max"] = round(entry["scale_max"], 4)
    categories: dict[str, list[dict[str, float]]] = {}
    for row in rows:
        categories.setdefault(str(row["category"]), []).append(row)
    summary["categories"] = {}
    for category, cat_rows in sorted(categories.items()):
        summary["categories"][category] = {
            "count": len(cat_rows),
            "measured_median_occupancy": round(statistics.median(float(row["measured_max_occupancy"]) for row in cat_rows), 5),
            "effective_median_occupancy": round(statistics.median(float(row["effective_max_occupancy"]) for row in cat_rows), 5),
            "measured_median_alpha": round(statistics.median(float(row["measured_mean_alpha"]) for row in cat_rows), 2),
            "effective_median_alpha": round(statistics.median(float(row["effective_mean_alpha"]) for row in cat_rows), 2),
        }
    if args.out:
        out = ROOT / args.out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"summary": summary, "sheets": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if not skipped else 1


if __name__ == "__main__":
    raise SystemExit(main())
