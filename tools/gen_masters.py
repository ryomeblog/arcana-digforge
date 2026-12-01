"""docs/SPECIFICATION.md のマスター表から data/*.json を生成する。

実行: python tools/gen_masters.py
仕様書の表を変更したら再実行すること。data/*.json を手で直接編集しない。
数値はすべて仕様書記載の暫定値。表に無い値（移動速度・射程など）は data/roles.json の暫定既定値を使う。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "docs" / "SPECIFICATION.md"
OUT = ROOT / "data"


def parse_tables(text: str) -> list[list[list[str]]]:
    tables: list[list[list[str]]] = []
    cur: list[list[str]] = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s[1:-1].split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            cur.append(cells)
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables


def find(tables: list[list[list[str]]], header: list[str]) -> list[list[str]]:
    for t in tables:
        if t[0] == header:
            return t[1:]
    raise SystemExit(f"table not found: {header}")


def pct(s: str) -> float:
    return round(float(s.rstrip("%")) / 100.0, 4)


def ids(s: str) -> list[str]:
    return [x.strip() for x in s.split(",") if x.strip()]


def cost(s: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for part in s.split("+"):
        oid, n = part.split("×")
        out[oid.strip()] = out.get(oid.strip(), 0) + int(n)
    return out


def id_range(s: str) -> list[str]:
    m = re.fullmatch(r"([A-Z])(\d+)〜[A-Z](\d+)", s)
    if not m:
        return [s]
    p, a, b = m.group(1), int(m.group(2)), int(m.group(3))
    return [f"{p}{i:02d}" for i in range(a, b + 1)]


def main() -> None:
    tables = parse_tables(SPEC.read_text(encoding="utf-8"))

    ores = [
        {"id": r[0], "name": r[1], "required_tier": int(r[2]), "base_probability": pct(r[3])}
        for r in find(tables, ["ID", "鉱石", "必要等級", "基礎確率"])
    ]

    mines = [
        {"id": r[0], "name": r[1], "ore_ids": ids(r[2]), "unlock_stage": int(r[3])}
        for r in find(tables, ["ID", "名称", "産出鉱石", "解放ステージ"])
    ]

    pickaxes = []
    for r in find(tables, ["等級", "名称", "入手方法", "速度倍率", "確率補正（ポイント）"]):
        tier = int(r[0])
        price = re.search(r"(\d+)G", r[2])
        recipe = None
        if tier >= 5:  # 5章 製作レシピ案: 直前ステージ鍛造片10個 + 1000×等級² G
            recipe = {"materials": {f"F{tier - 1:02d}": 10}, "gold": 1000 * tier * tier}
        pickaxes.append({
            "id": f"P{tier:02d}",
            "tier": tier,
            "name": r[1],
            "shop_price": int(price.group(1)) if price else None,
            "recipe": recipe,
            "speed_multiplier": float(r[3]),
            "probability_bonus": round(int(r[4]) / 100.0, 4),
            "kind": "tier",
            "acquisition": r[2],
            "ore_whitelist": None,
            "exp_multiplier": 1.0,
        })
    # 5.1 特殊ツルハシ
    for r in find(tables, ["ID", "名称", "入手方法", "等級", "速度倍率", "確率補正（ポイント）", "対応鉱石", "経験値倍率"]):
        pickaxes.append({
            "id": r[0], "tier": int(r[3]), "name": r[1], "shop_price": None, "recipe": None,
            "speed_multiplier": float(r[4]), "probability_bonus": round(int(r[5]) / 100.0, 4),
            "kind": "special", "acquisition": r[2],
            "ore_whitelist": None if r[6] == "-" else ids(r[6]),
            "exp_multiplier": float(r[7]),
        })

    golems = []
    for r in find(tables, ["ID", "名称", "役割", "HP/ATK", "生成費用", "CT", "固有能力", "入手・レアリティ"]):
        hp, atk = (int(x) for x in r[3].split("/"))
        acq, rarity = r[7].split("・")
        golems.append({
            "id": r[0], "name": r[1], "role": r[2], "hp": hp, "atk": atk,
            "cost": cost(r[4]), "cooldown": float(r[5]), "ability_text": r[6],
            "ability_id": None,
            "acquisition": {"ガチャ": "gacha", "合成": "fusion"}[acq], "rarity": rarity,
        })

    fusion = [
        {"output": r[0], "input_a": r[1], "input_b": r[2], "gold": int(r[3])}
        for r in find(tables, ["結果ID", "素材A", "素材B", "費用G"])
    ]

    enemies = []
    for r in find(tables, ["ID", "名称", "役割", "HP/ATK", "特徴"]):
        hp, atk = (int(x) for x in r[3].split("/"))
        enemies.append({"id": r[0], "name": r[1], "role": r[2], "hp": hp, "atk": atk,
                        "ability_text": r[4], "ability_id": None})

    loot_rows = {int(r[0]): r for r in find(tables, ["S", "枠1 70%", "枠2 35%", "枠3 20%", "枠4 15%", "枠5 10%", "枠6 3%"])}
    slot_rates = [0.70, 0.35, 0.20, 0.15, 0.10, 0.03]

    stages = []
    loot = []
    for r in find(tables, ["S", "名称", "自陣HP/敵陣HP", "通常敵/ボス", "間隔秒", "ボスHP閾値", "確定G"]):
        sid = int(r[0])
        base_hp, enemy_hp = (int(x) for x in r[2].split("/"))
        normals, boss = (x.strip() for x in r[3].split("/"))
        stages.append({
            "id": f"S{sid:02d}", "index": sid, "name": r[1],
            "base_hp": base_hp, "enemy_base_hp": enemy_hp,
            "normal_enemies": ids(normals), "boss": boss,
            "spawn_interval": float(r[4]), "boss_threshold": pct(r[5]), "gold": int(r[6]),
        })
        lr = loot_rows[sid]
        slots = []
        prev: list[str] = []
        for i, cell in enumerate(lr[1:]):
            m = re.fullmatch(r"等級(\d+)ツルハシ", cell)
            if cell == "同左":
                pool = prev
            elif m:
                pool = [f"P{int(m.group(1)):02d}"]
            else:
                pool = id_range(cell)
            prev = pool
            slots.append({"rate": slot_rates[i], "pool": pool})
        loot.append({"stage": f"S{sid:02d}", "slots": slots})

    mole_slots = []
    for r in find(tables, ["体数", "購入条件（目安）", "価格（暫定）"]):
        m = re.fullmatch(r"(?:転生(\d+)回・)?Lv\.(\d+)", r[1])
        mole_slots.append({
            "index": int(r[0]),
            "req_rebirth": int(m.group(1) or 0) if m else 0,
            "req_level": int(m.group(2)) if m else 0,
            "price": int(r[2].replace(",", "").rstrip("G")) if r[2] != "-" else 0,
        })

    gacha = {
        "single_cost": 1000, "ten_cost": 10000,
        "rarity_weights": {"N": 0.50, "R": 0.30, "SR": 0.15, "SSR": 0.05},
        "pool": [g["id"] for g in golems if g["acquisition"] == "gacha"],
    }

    OUT.mkdir(exist_ok=True)
    for name, data in [("ores", ores), ("mines", mines), ("pickaxes", pickaxes), ("golems", golems),
                       ("fusion", fusion), ("enemies", enemies), ("stages", stages), ("loot", loot),
                       ("gacha", gacha), ("mole_slots", mole_slots)]:
        (OUT / f"{name}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8", newline="\n")
        print(f"data/{name}.json: {len(data)}")


if __name__ == "__main__":
    main()
