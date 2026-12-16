"""Generate tests/fx_classification_snapshot.json from the current FX classifier."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from normalize_fx_display import COMMON_KINDS, classify_effect  # noqa: E402

OUT = ROOT / "tests" / "fx_classification_snapshot.json"


def main() -> None:
    effects: dict[str, str] = {}
    for filename in ["golem_designs.json", "enemy_designs.json"]:
        designs = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
        for unit in designs:
            attack_type = str(unit.get("attack", {}).get("type", ""))
            for effect in unit.get("effects", []):
                key = f"{unit['id']}:{effect['id']}"
                effects[key] = classify_effect(effect, attack_type)
    payload = {
        "version": 1,
        "common": dict(sorted(COMMON_KINDS.items())),
        "effects": dict(sorted(effects.items())),
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {len(effects)} effects, {len(COMMON_KINDS)} common")


if __name__ == "__main__":
    main()
