"""Arcana Digforge - golem skill SFX: shared registry, voice synthesis, loop mastering, checks.

Used by sfx_golem_sounds_a.py / sfx_golem_sounds_b.py and driven by sfx_golem_build.py.
Builds on the DSP toolkit (sfx_dsp.py) and helpers of the main SFX generator (sfx_build.py)
so the golem sounds share the same loudness scale, reverb and texture as the existing 98 SFX.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sfx_dsp import *  # noqa: F401,F403
import sfx_dsp as D
from sfx_build import (L_UI, L_UI2, L_FREQ, L_COMBAT, L_META, L_SHOW,  # noqa: F401
                       _debris, _chain_rattle, _plastic, M)

OUT = D.ROOT / "assets" / "audio" / "sfx"
BIBLE = D.ROOT / "data" / "golem_designs.json"
L_LOOP = -27.0       # ambient loops that sit under the battle (burn, lava, barrier hum)
L_LOOP_MOVE = -25.0  # movement loops (wind, rolling boulder)
L_STEP = -24.5       # footsteps (very frequent, must be soft)

GREG = []  # dict(sfx_id, golem, new_idx, used_by, fn, target, stereo, loop, note)


def golem_sfx(sfx_id, golem, new_idx, used_by, target, stereo=True, loop=None, note=""):
    """register one sound. new_idx = index among the golem's NEW: entries (0-based).
    loop = loop length in seconds (fn must return >= loop + LOOP_XF seconds)."""
    def deco(fn):
        GREG.append(dict(sfx_id=sfx_id, golem=golem, new_idx=new_idx, used_by=used_by, fn=fn,
                         target=target, stereo=stereo, loop=loop, note=note))
        return fn
    return deco


def golem_var(base, n, golem, new_idx, used_by, target, stereo=True, note=""):
    """register base_01..base_n; fn(v) with v=1..n."""
    def deco(fn):
        for i in range(1, n + 1):
            GREG.append(dict(sfx_id=f"{base}_{i:02d}", golem=golem, new_idx=new_idx, used_by=used_by,
                             fn=(lambda i=i: fn(i)), target=target, stereo=stereo, loop=None,
                             note=f"{note}（バリエーション{i}）" if note else f"バリエーション{i}"))
        return fn
    return deco


def bible_new_texts():
    data = json.loads(BIBLE.read_text(encoding="utf-8"))
    out = {}
    for g in data:
        out[g["id"]] = [s for s in g.get("sfx", []) if isinstance(s, str) and s.startswith("NEW:")]
    return out


# =====================================================================
# small helpers
# =====================================================================
def place(dst, sig, t0, g=1.0):
    """add sig into dst at t0 seconds (in place, clipped to dst length)."""
    o = n_of(t0) if t0 > 0 else 0
    if o >= len(dst):
        return dst
    k = min(len(sig), len(dst) - o)
    if dst.ndim == 2 and sig.ndim == 1:
        sig = np.stack([sig, sig], axis=1)
    if dst.ndim == 1 and sig.ndim == 2:
        sig = sig.mean(axis=1)
    dst[o:o + k] += sig[:k] * g
    return dst


def smooth_noise(n, rate):
    """band-limited random control signal ~N(0,1) with ~rate Hz movement."""
    w = rng().standard_normal(n + 4096)
    y = lp(w, max(0.5, rate), 2)[4096:]
    return y / (np.std(y) + 1e-9)


def glass(f0, d, decay=0.5, bright=0.7):
    """thin glass/crystal: inharmonic high partials (obsidian, emerald, quartz shards)."""
    ratios = [1.0, 2.32, 3.86, 5.6, 7.7]
    amps = [1.0, 0.55 * bright, 0.35 * bright, 0.2 * bright, 0.1 * bright]
    decays = [decay, decay * 0.55, decay * 0.35, decay * 0.22, decay * 0.15]
    return modal([f0 * r for r in ratios], decays, amps, d, jitter=0.004)


def porcelain(f0, d, decay=0.25):
    return modal([f0, f0 * 1.66, f0 * 2.38, f0 * 3.15, f0 * 4.1],
                 [decay, decay * 0.6, decay * 0.4, decay * 0.28, decay * 0.2],
                 [1, 0.55, 0.4, 0.22, 0.12], d, jitter=0.01)


def droplet(f0=700, d=0.25, rise=2.2, tau=0.035):
    """water-drop 'pochan': fast upward-chirping damped sine."""
    t = tt(d)
    f = f0 * (1 + (rise - 1) * (1 - np.exp(-t / 0.018)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / tau)
    a = n_of(0.0015)
    y[:a] *= np.linspace(0, 1, a)
    return y


def splash_grains(d, rate, lo=800, hi=3500, gain=0.25):
    """many tiny droplets (rain / watering can / fizz)."""
    r = rng()
    out = np.zeros(n_of(d))
    rate_arr = np.asarray(rate, float) if not np.isscalar(rate) else np.full(n_of(d), float(rate))
    tm = 0.0
    while tm < d - 0.03:
        idx = min(len(rate_arr) - 1, n_of(tm))
        rt = max(1.0, rate_arr[idx])
        f = lo * (hi / lo) ** r.uniform()
        p = droplet(f, 0.06, r.uniform(1.4, 2.4), r.uniform(0.006, 0.014)) * r.uniform(0.3, 1.0) * gain
        place(out, p, tm)
        tm += r.exponential(1 / rt)
    return out


# =====================================================================
# voice synthesis (creature calls, giggles, laughs, hums)
# =====================================================================
VOWELS = {  # (F1, F2, F3, F4) Hz, bandwidths (Hz), gains
    "a": ((800, 1200, 2600, 3500), (90, 110, 160, 200), (1.0, 0.6, 0.25, 0.1)),
    "i": ((300, 2300, 3000, 3700), (60, 120, 170, 200), (1.0, 0.3, 0.25, 0.1)),
    "u": ((350, 1250, 2300, 3400), (60, 110, 160, 200), (1.0, 0.35, 0.12, 0.05)),
    "e": ((480, 1900, 2600, 3500), (70, 110, 160, 200), (1.0, 0.45, 0.25, 0.1)),
    "o": ((480, 850, 2600, 3400), (70, 90, 160, 200), (1.0, 0.55, 0.12, 0.05)),
    "m": ((260, 1100, 2300, 3300), (50, 200, 300, 300), (1.0, 0.08, 0.04, 0.02)),
}


def glottal(f0, d, jitter=0.004, shimmer=0.05, tilt=0.6):
    """band-limited glottal-ish source (saw + soft tilt) with jitter / shimmer."""
    n = n_of(d)
    f0 = D._freq_arr(f0, n)
    fj = f0 * (1 + jitter * smooth_noise(n, 30))
    src = saw(fj, d)
    src = lp(src, 1200 + 6000 * (1 - tilt), 1)
    src *= 1 + shimmer * smooth_noise(n, 40)
    return src


def vox(f0, d, vowels, breath=0.08, scale=1.0, jitter=0.004, shimmer=0.05, tilt=0.5, source=None):
    """formant voice. vowels = [(t_sec, 'a'), ...] interpolated in time.
    scale shifts all formants (creature size: <1 big, >1 small)."""
    n = n_of(d)
    src = glottal(f0, d, jitter, shimmer, tilt) if source is None else source
    nz = pink(d) * breath * 3
    ex = src + nz
    ts = [p[0] for p in vowels]
    out = np.zeros(n)
    t = np.arange(n) / SR
    for k in range(4):
        fc = np.interp(t, ts, [VOWELS[v][0][k] for _, v in vowels]) * scale
        bw = np.interp(t, ts, [VOWELS[v][1][k] for _, v in vowels]) * max(1.0, scale ** 0.5)
        g = np.interp(t, ts, [VOWELS[v][2][k] for _, v in vowels])
        out += svf(ex, np.minimum(fc, 18000), np.maximum(fc / bw, 0.7), "bp") * g
    return out


def syllables(spec, total, scale=1.0, base_breath=0.06, tilt=0.5, jitter=0.006):
    """spec = [(t0, dur, f0_start, f0_end, vowel, cons, amp)]; cons in ('h','k','s','f','')"""
    out = np.zeros(n_of(total))
    for t0, dur, fa, fb, vw, cons, amp in spec:
        f = sweep(fa, fb, dur)
        v = vox(f, dur, [(0, vw), (dur, vw)], breath=base_breath, scale=scale, tilt=tilt, jitter=jitter)
        e = env_points(dur, [(0, 0), (min(0.018, dur * 0.2), 1), (dur * 0.55, 0.75), (dur, 0)])
        v *= e
        if cons == "h":
            c = vox(fa, 0.05, [(0, vw), (0.05, vw)], breath=1.0, scale=scale,
                    source=np.zeros(n_of(0.05))) * env_points(0.05, [(0, 0), (0.01, 1), (0.05, 0.3)]) * 2.5
            place(out, c, max(0, t0 - 0.035), amp)
        elif cons == "k":
            c = noise_burst(0.025, 1500 * scale, 5000 * scale, 0.006) * 0.8
            place(out, c, max(0, t0 - 0.02), amp)
        elif cons == "s":
            c = bp(white(0.07), 4500, 10000) * env_points(0.07, [(0, 0), (0.02, 1), (0.07, 0)]) * 1.3
            place(out, c, max(0, t0 - 0.06), amp)
        elif cons == "f":
            c = bp(white(0.06), 1200, 7000) * env_points(0.06, [(0, 0), (0.02, 1), (0.06, 0)]) * 0.9
            place(out, c, max(0, t0 - 0.05), amp)
        place(out, v, t0, amp)
    return out


def creature(f0_pts, d, vowel_pts, scale=0.6, rasp=0.5, sub=0.4, breath=0.3, rasp_rate=55, drive=2.5):
    """growl/roar/trumpet: formant voice with rough AM (subharmonics) and saturation."""
    n = n_of(d)
    t = np.arange(n) / SR
    f0 = np.interp(t, [p[0] for p in f0_pts], [p[1] for p in f0_pts])
    f0 = f0 * (1 + 0.02 * smooth_noise(n, 8))
    src = glottal(f0, d, jitter=0.02, shimmer=0.25, tilt=0.35)
    # roughness: period-doubling + random AM
    ph = 2 * np.pi * np.cumsum(f0 / 2) / SR
    am = 1 + sub * np.sin(ph) + rasp * smooth_noise(n, rasp_rate) * 0.6
    src = src * np.clip(am, 0, 3)
    v = vox(None, d, vowel_pts, breath=breath, scale=scale, source=src)
    return distort(v * 1.5, drive) * 0.6


# =====================================================================
# mastering for loops & checks
# =====================================================================
LOOP_XF = 0.12


def finish_loop(x, loop_len, target_db, stereo=True, ceiling_db=-1.0):
    """x has >= loop_len + LOOP_XF seconds. Crossfade the overhang into the head -> seamless."""
    x = np.asarray(x, float)
    if stereo and x.ndim == 1:
        x = np.stack([x, x], axis=1)
    if not stereo and x.ndim == 2:
        x = x.mean(axis=1)
    x = hp(x, 18, 2)
    L = n_of(loop_len)
    xf = n_of(LOOP_XF)
    assert len(x) >= L + xf, "loop source too short"
    body = x[:L].copy()
    a = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
    if body.ndim == 2:
        a = a[:, None]
    body[:xf] = x[:xf] * np.sqrt(a) + x[L:L + xf] * np.sqrt(1 - a)
    body = body - body.mean(axis=0)
    tiled = np.concatenate([body, body, body])
    Lw = loudness_peak_window(tiled)
    tiled = tiled * db(target_db - Lw)
    tiled = limiter(tiled, ceiling_db)
    return tiled[L:2 * L]


def analyze(path):
    y, sr = sf.read(str(path), always_2d=True)
    a = np.max(np.abs(y), axis=1)
    pk = float(a.max())
    thr = db(-50)
    on = np.nonzero(a > thr)[0]
    lead_ms = (on[0] / sr * 1000) if len(on) else float("nan")
    clips = int(np.sum(a >= 0.9999))
    tail = y[-max(1, int(0.01 * sr)):]
    tail_db = 20 * np.log10(np.sqrt(np.mean(tail ** 2)) + 1e-12)
    seam = float(np.max(np.abs(y[0] - y[-1])))
    return dict(sr=sr, ch=y.shape[1], dur=len(y) / sr, peak_db=20 * np.log10(pk + 1e-12),
                lead_ms=lead_ms, clips=clips, tail_db=tail_db, seam=seam,
                loud=loudness_peak_window(y if y.shape[1] == 2 else y[:, 0]))


def S(*xs):
    """sum of signals of different lengths (zero-padded; mono/stereo aware)."""
    n = max(len(x) for x in xs)
    stereo = any(x.ndim == 2 for x in xs)
    out = np.zeros((n, 2)) if stereo else np.zeros(n)
    for x in xs:
        if stereo and x.ndim == 1:
            x = np.stack([x, x], axis=1)
        out[:len(x)] += x
    return out


def trim_lead(y, thresh_db=-50.0, fade_ms=2.0):
    """drop a quiet swell-in (below thresh dBFS) so the file is audible from its first ms."""
    a = np.abs(y) if y.ndim == 1 else np.max(np.abs(y), axis=1)
    on = np.nonzero(a > db(thresh_db))[0]
    if not len(on):
        return y
    start = max(0, on[0] - n_of(0.0005))
    if start < n_of(0.003):
        return y
    y = y[start:].copy()
    k = n_of(fade_ms / 1000)
    r = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    y[:k] = (y[:k].T * r).T
    return y
