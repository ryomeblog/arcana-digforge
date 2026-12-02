"""Arcana Digforge BGM/ジングル一括生成。

  python tools/audio/build_bgm.py            # 全曲
  python tools/audio/build_bgm.py stage_S01 jingle_victory   # 指定曲のみ
  python tools/audio/build_bgm.py --analyze  # 出力済み OGG の検査のみ

中間ファイル: _work/audio/bgm/<曲名>/ (stems/*.mid, stems/*.wav, <曲名>.wav)
出力: assets/audio/bgm/<曲名>.ogg (Vorbis)
"""
from __future__ import annotations

import importlib
import json
import os
from pathlib import Path
import sys
import time

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, os.path.dirname(__file__))
import dfmusic as dm  # noqa: E402

MODULES = ["songs.stages_a", "songs.stages_b", "songs.misc", "songs.jingles"]


def all_songs():
    reg = {}
    for m in MODULES:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError as e:
            if e.name != m:
                raise
            continue
        reg.update(mod.SONGS)
    return reg


def analyze(path, loop):
    x, sr = sf.read(path, dtype="float64", always_2d=True)
    n = x.shape[0]
    dur = n / sr
    peak = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
    tp = dm.true_peak_db(x)
    lu = dm.lufs(np.concatenate([x, x]) if loop else x, sr)
    # 無音区間（50ms RMS < -50 dBFS）
    w = int(0.05 * sr)
    m = x.shape[0] // w
    rms = np.sqrt(np.mean(x[: m * w].reshape(m, w, 2) ** 2, axis=(1, 2)))
    db = 20 * np.log10(rms + 1e-12)
    sil = db < -50
    longest = 0
    cur = 0
    for s in sil:
        cur = cur + 1 if s else 0
        longest = max(longest, cur)
    lead = 0
    while lead < len(sil) and sil[lead]:
        lead += 1
    res = dict(file=os.path.relpath(path, dm.ROOT).replace("\\", "/"), dur=round(dur, 3),
               peak_db=round(peak, 2), true_peak_db=round(tp, 2), lufs=round(lu, 2),
               longest_silence_s=round(longest * 0.05, 2), lead_silence_s=round(lead * 0.05, 2))
    if loop:
        # 継ぎ目: 末尾→先頭のサンプル差分と、通常区間の差分分布の比較
        d = np.abs(np.diff(x, axis=0)).max(axis=1)
        wrap = np.abs(x[0] - x[-1]).max()
        res["seam_jump"] = round(float(wrap), 5)
        res["diff_p99"] = round(float(np.percentile(d, 99)), 5)
        res["diff_max"] = round(float(d.max()), 5)
        # 高域（>6kHz）エネルギーの継ぎ目前後 4ms vs 全体中央値（クリック検出）
        xx = np.concatenate([x[-sr:], x[:sr]])
        hp = signal.sosfilt(signal.butter(4, 6000, "highpass", fs=sr, output="sos"), xx, axis=0)
        e = np.abs(hp).max(axis=1)
        k = int(0.004 * sr)
        seam_e = e[sr - k: sr + k].max()
        ref = np.percentile(e, 90)
        res["seam_hf_ratio"] = round(float(seam_e / (ref + 1e-12)), 2)
        # 継ぎ目前後 0.5s の RMS 差（音量段差）
        h = int(0.5 * sr)
        r1 = 20 * np.log10(np.sqrt(np.mean(x[-h:] ** 2)) + 1e-12)
        r2 = 20 * np.log10(np.sqrt(np.mean(x[:h] ** 2)) + 1e-12)
        res["seam_rms_step_db"] = round(r2 - r1, 2)
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only_analyze = "--analyze" in sys.argv
    reg = all_songs()
    names = args or list(reg.keys())
    results = []
    for name in names:
        build, outfile = reg[name]
        out = os.path.join(dm.OUT, outfile)
        song = build()
        if not only_analyze:
            t0 = time.time()
            seg, gr = song.render()
            temp = Path(out).with_suffix(".ogg.tmp")
            try:
                with sf.SoundFile(temp, "w", dm.SR, 2, format="OGG", subtype="VORBIS") as ogg:
                    for start in range(0, len(seg), 8192):
                        ogg.write(seg[start:start + 8192].astype(np.float32))
                r = analyze(temp, song.loop)
                temp.replace(out)
                r["file"] = Path(out).relative_to(dm.ROOT).as_posix()
            finally:
                temp.unlink(missing_ok=True)
            print(f"[{name}] rendered in {time.time() - t0:.1f}s, limiter max GR {gr:.2f} dB", flush=True)
        else:
            r = analyze(out, song.loop)
        r.update(name=name, bpm=song.bpm, bars=song.bars)
        print(json.dumps(r, ensure_ascii=False), flush=True)
        results.append(r)
    os.makedirs(dm.WORK, exist_ok=True)
    with open(os.path.join(dm.WORK, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
