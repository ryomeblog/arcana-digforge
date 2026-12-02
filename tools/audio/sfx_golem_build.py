"""Arcana Digforge - golem skill SFX generator (the "NEW:" entries of data/golem_designs.json).

Usage:
  python tools/audio/sfx_golem_build.py              # build all + map csv + checks
  python tools/audio/sfx_golem_build.py G20 G30      # build only ids containing any of the words
  python tools/audio/sfx_golem_build.py --check      # only re-run the checks on existing files

Outputs: assets/audio/sfx/golem_<GID>_<name>.wav (44.1kHz/16bit)
Map:     tools/audio/golem_sfx_map.csv (golem_id,new_text,sfx_id,path,used_by,duration_sec)
Sound definitions: sfx_golem_sounds_a.py (G03-G27), sfx_golem_sounds_b.py (G28-G50).
Shared code: sfx_golem_lib.py (on top of sfx_dsp.py / sfx_build.py). All deterministic.
Loops (*_loop.wav) are seamless: no fade at either end, the crossfade is baked in.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx_golem_lib as L  # noqa: E402
import sfx_golem_sounds_a  # noqa: E402,F401
import sfx_golem_sounds_b  # noqa: E402,F401
from sfx_dsp import SR, finish, write_wav  # noqa: E402

MAP = Path(__file__).with_name("golem_sfx_map.csv")


def build(filters=None):
    for e in L.GREG:
        if filters and not any(f in e["sfx_id"] for f in filters):
            continue
        try:
            x = e["fn"]()
        except Exception:  # keep going so every broken definition is reported in one run
            import traceback
            print(f"ERROR {e['sfx_id']}", traceback.format_exc(limit=-2), sep="\n", flush=True)
            continue
        if e["loop"]:
            y = L.finish_loop(x, e["loop"], e["target"], stereo=e["stereo"])
        else:
            y = L.trim_lead(finish(x, e["target"], stereo=e["stereo"]))
        write_wav(L.OUT / f"{e['sfx_id']}.wav", y)
        print(f"{e['sfx_id']:42s} {len(y) / SR:5.2f}s {'st' if y.ndim == 2 else 'mo'}", flush=True)


def write_map():
    texts = L.bible_new_texts()
    rows = []
    for e in L.GREG:
        p = L.OUT / f"{e['sfx_id']}.wav"
        dur = L.analyze(p)["dur"] if p.exists() else 0.0
        rows.append([e["golem"], texts[e["golem"]][e["new_idx"]][4:], e["sfx_id"],
                     f"assets/audio/sfx/{e['sfx_id']}.wav", e["used_by"], f"{dur:.2f}"])
    with MAP.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["golem_id", "new_text", "sfx_id", "path", "used_by", "duration_sec"])
        w.writerows(rows)
    # coverage: every NEW: text must have at least one sound
    covered = {(e["golem"], e["new_idx"]) for e in L.GREG}
    missing = [(g, i, t) for g, ts in texts.items() for i, t in enumerate(ts) if (g, i) not in covered]
    total = sum(len(ts) for ts in texts.values())
    print(f"map: {len(rows)} files, NEW entries covered {total - len(missing)}/{total}")
    for m in missing:
        print("  MISSING", m)


def check():
    bad = 0
    print(f"{'sfx_id':42s} {'dur':>5s} ch {'peak':>6s} {'lead':>6s} clip {'tail':>6s} {'loud':>6s}")
    for e in L.GREG:
        p = L.OUT / f"{e['sfx_id']}.wav"
        a = L.analyze(p)
        flags = []
        if a["sr"] != 44100:
            flags.append("SR")
        if a["clips"]:
            flags.append("CLIP")
        if a["peak_db"] > -0.9:
            flags.append("HOT")
        if not e["loop"] and a["lead_ms"] > 5:
            flags.append("LEAD")
        if not e["loop"] and a["tail_db"] > -45:
            flags.append("TAIL")
        if e["loop"] and a["seam"] > 0.05:
            flags.append("SEAM")
        bad += bool(flags)
        print(f"{e['sfx_id']:42s} {a['dur']:5.2f} {a['ch']:2d} {a['peak_db']:6.1f} {a['lead_ms']:6.1f} {a['clips']:4d} "
              f"{a['tail_db']:6.1f} {a['loud']:6.1f} {' '.join(flags)}")
    print(f"checked {len(L.GREG)} files, {bad} flagged")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args != ["--check"]:
        build(args or None)
        write_map()
    check()
