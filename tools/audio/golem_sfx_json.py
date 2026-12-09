"""golem_sfx_map.csv（固有技の効果音とバイブルのモーション・演出の対応）から data/golem_sfx.json を作る。

ゲーム側（GolemRig）の鳴らし方：
- motions があれば、そのモーションの開始時に鳴らす（同じモーションに複数あれば1つをランダムに選ぶ＝別テイク）。
- motions が無ければ effects の演出が出た瞬間に鳴らす。
- 名前が _loop で終わる音は、演出があれば演出に付け、その長さだけループさせて止める。

実行: python tools/audio/golem_sfx_json.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDLE = ("idle", "float_idle", "fly_hover", "idle_carry")  # 常に流れる待機モーションには鳴らさない


def main() -> None:
    designs = json.loads((ROOT / "data/golem_designs.json").read_text(encoding="utf-8"))
    designs = designs if isinstance(designs, list) else list(designs.values())
    by_id = {g["id"]: g for g in designs}
    out: dict = {}
    with (ROOT / "tools/audio/golem_sfx_map.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            g = by_id[r["golem_id"]]
            motions = {m["id"] for m in g["motions"]}
            effects = {e["id"] for e in g["effects"]}
            used = [u for u in r["used_by"].split(";") if u]
            ms = [u for u in used if u in motions and u not in IDLE]
            es = [u for u in used if u in effects]
            unknown = [u for u in used if u not in motions and u not in effects]
            assert not unknown, (r["sfx_id"], unknown)
            assert (ROOT / r["path"]).exists(), r["path"]
            if r["sfx_id"].endswith("_loop") and es:
                ms = []  # ループ音は演出が出ている間だけ鳴らす
            out.setdefault(r["golem_id"], []).append({"sfx": r["sfx_id"], "motions": ms, "effects": [] if ms else es})
    (ROOT / "data/golem_sfx.json").write_text(json.dumps(out, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8", newline="\n")
    print(f"data/golem_sfx.json: {sum(len(v) for v in out.values())} 件（{len(out)} 体）")


if __name__ == "__main__":
    main()
