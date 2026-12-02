"""Arcana Digforge SFX - DSP toolkit (numpy/scipy/numba).

Low-level building blocks used by sfx_build.py:
  oscillators (band-limited), noise colours, time-varying SVF filter,
  modal (damped resonator) synthesis, FM, envelopes, convolution reverb,
  FluidSynth sample rendering (FluidR3_GM), mastering helpers.
All signals are float64 numpy arrays at SR. Stereo = shape (N, 2).
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import shutil
import struct
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from numba import njit
from scipy import signal

SR = 44100
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "_work" / "audio" / "sfx"
SF2 = Path(os.getenv("DIGFORGE_SOUNDFONT", "C:/tools/soundfonts/FluidR3_GM.sf2"))
FLUIDSYNTH = os.getenv("DIGFORGE_FLUIDSYNTH") or shutil.which("fluidsynth") or (
    "C:/tools/fluidsynth/fluidsynth-v2.6.1-win10-x64-cpp11/bin/fluidsynth.exe"
)
SFX_MCP = Path(os.getenv("DIGFORGE_SFX_MCP", str(
    Path.home() / "git/music-composer-mcp/game-sfx-mcp/dist/index.js"
)))

_rng = np.random.default_rng(1)


def seed(s: int):
    global _rng
    _rng = np.random.default_rng(s)


def rng():
    return _rng


# ---------------------------------------------------------------- basics
def n_of(d: float) -> int:
    return max(1, int(round(d * SR)))


def tt(d: float) -> np.ndarray:
    return np.arange(n_of(d)) / SR


def silence(d: float) -> np.ndarray:
    return np.zeros(n_of(d))


def db(x: float) -> float:
    return 10 ** (x / 20)


def mix(*parts, length=None):
    """mix((sig, offset_sec, gain), ...) mono or stereo."""
    stereo = any(p[0].ndim == 2 for p in parts)
    end = 0
    for sig, off, *_ in parts:
        end = max(end, int(round(off * SR)) + len(sig))
    if length:
        end = max(end, n_of(length))
    out = np.zeros((end, 2)) if stereo else np.zeros(end)
    for p in parts:
        sig, off = p[0], p[1]
        g = p[2] if len(p) > 2 else 1.0
        o = int(round(off * SR))
        if stereo and sig.ndim == 1:
            sig = np.stack([sig, sig], axis=1)
        out[o:o + len(sig)] += sig * g
    return out


def to_stereo(x, pan=0.0):
    if x.ndim == 2:
        return x
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a) * 1.4142, x * np.sin(a) * 1.4142], axis=1)


def pan_sig(x, pan):
    return to_stereo(x, pan)


# ---------------------------------------------------------------- envelopes
def env_ad(d, attack=0.002, decay_curve=4.0, hold=0.0):
    """attack ramp then exponential-ish decay to 0 at end."""
    n = n_of(d)
    t = np.arange(n) / SR
    e = np.ones(n)
    a = max(1, n_of(attack))
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    h = n_of(hold) if hold else 0
    rest = n - a - h
    if rest > 0:
        x = np.linspace(0, 1, rest)
        e[a + h:] = (np.exp(-decay_curve * x) - np.exp(-decay_curve)) / (1 - np.exp(-decay_curve))
    return e


def env_exp(d, tau, attack=0.001):
    n = n_of(d)
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    a = max(1, n_of(attack))
    e[:a] *= np.linspace(0, 1, a)
    # force zero at end
    fl = min(n, n_of(0.01))
    e[-fl:] *= np.linspace(1, 0, fl)
    return e


def env_points(d, pts, curve="lin"):
    """pts=[(t,v),...] piecewise; t in seconds."""
    n = n_of(d)
    t = np.arange(n) / SR
    ts = [p[0] for p in pts]
    vs = [p[1] for p in pts]
    if curve == "log":
        v = np.interp(t, ts, np.log(np.maximum(vs, 1e-5)))
        return np.exp(v)
    return np.interp(t, ts, vs)


def fade(x, fin=0.0, fout=0.0):
    x = x.copy()
    if fin > 0:
        k = min(len(x), n_of(fin))
        r = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        x[:k] = (x[:k].T * r).T
    if fout > 0:
        k = min(len(x), n_of(fout))
        r = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
        x[-k:] = (x[-k:].T * r).T
    return x


# ---------------------------------------------------------------- oscillators
def _freq_arr(f, n):
    if np.isscalar(f):
        return np.full(n, float(f))
    f = np.asarray(f, dtype=float)
    if len(f) != n:
        f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f)
    return f


def sweep(f0, f1, d, curve="exp", k=1.0):
    n = n_of(d)
    x = np.linspace(0, 1, n) ** k
    if curve == "exp":
        return f0 * (f1 / f0) ** x
    return f0 + (f1 - f0) * x


def phase_of(f, n, ph0=0.0):
    f = _freq_arr(f, n)
    return ph0 + 2 * np.pi * np.cumsum(f) / SR, f


def sine(f, d, ph0=None):
    n = n_of(d)
    if ph0 is None:
        ph0 = _rng.uniform(0, 2 * np.pi)
    ph, _ = phase_of(f, n, ph0)
    return np.sin(ph)


def _polyblep(t, dt):
    out = np.zeros_like(t)
    m = t < dt
    x = t[m] / dt[m]
    out[m] = x + x - x * x - 1
    m2 = t > 1 - dt
    x = (t[m2] - 1) / dt[m2]
    out[m2] = x * x + x + x + 1
    return out


def saw(f, d):
    n = n_of(d)
    f = _freq_arr(f, n)
    dt = f / SR
    ph = (np.cumsum(dt) + _rng.uniform()) % 1.0
    return (2 * ph - 1) - _polyblep(ph, dt)


def square(f, d, pw=0.5):
    n = n_of(d)
    f = _freq_arr(f, n)
    dt = f / SR
    ph = (np.cumsum(dt) + _rng.uniform()) % 1.0
    sq = np.where(ph < pw, 1.0, -1.0)
    sq += _polyblep(ph, dt)
    sq -= _polyblep((ph + 1 - pw) % 1.0, dt)
    return sq


def triangle(f, d):
    s = square(f, d)
    n = len(s)
    f = _freq_arr(f, n)
    y = np.cumsum(s * 4 * f / SR)
    y = signal.sosfilt(signal.butter(1, 5, "hp", fs=SR, output="sos"), y)
    return y / (np.max(np.abs(y)) + 1e-9)


def fm(fc, ratio, index, d, index_env=None, fb=0.0):
    n = n_of(d)
    fc = _freq_arr(fc, n)
    phm, _ = phase_of(fc * ratio, n, _rng.uniform(0, 6.28))
    ie = index if index_env is None else index * index_env
    mod = ie * np.sin(phm)
    phc, _ = phase_of(fc, n, _rng.uniform(0, 6.28))
    return np.sin(phc + mod)


def supersaw(f, d, voices=7, detune=0.012):
    out = np.zeros(n_of(d))
    for i in range(voices):
        dd = (i - (voices - 1) / 2) / ((voices - 1) / 2 + 1e-9) * detune
        out += saw(_freq_arr(f, n_of(d)) * (1 + dd), d)
    return out / np.sqrt(voices)


# ---------------------------------------------------------------- noise
def white(d):
    return _rng.standard_normal(n_of(d)) * 0.3


def pink(d):
    n = n_of(d)
    w = _rng.standard_normal(n)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    y = signal.lfilter(b, a, w)
    return y / (np.std(y) + 1e-9) * 0.3


def brown(d):
    n = n_of(d)
    y = np.cumsum(_rng.standard_normal(n))
    y = signal.sosfilt(signal.butter(2, 20, "hp", fs=SR, output="sos"), y)
    return y / (np.std(y) + 1e-9) * 0.3


def dust(d, rate, amp_jitter=0.6):
    """sparse random impulses (rate per second, scalar or array)."""
    n = n_of(d)
    r = _freq_arr(rate, n)
    m = _rng.uniform(size=n) < r / SR
    out = np.zeros(n)
    out[m] = (1 - amp_jitter * _rng.uniform(size=m.sum())) * _rng.choice([-1, 1], m.sum())
    return out


# ---------------------------------------------------------------- filters
def _sos(kind, f, order=2, q=None):
    if kind in ("lp", "hp"):
        return signal.butter(order, min(f, SR * 0.49), kind, fs=SR, output="sos")
    if kind == "bp":
        lo, hi = f
        return signal.butter(order, [max(lo, 10), min(hi, SR * 0.49)], "bandpass", fs=SR, output="sos")


def lp(x, f, order=2):
    return signal.sosfilt(_sos("lp", f, order), x, axis=0)


def hp(x, f, order=2):
    return signal.sosfilt(_sos("hp", f, order), x, axis=0)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(_sos("bp", (lo, hi), order), x, axis=0)


def peak_eq(x, f, gain_db, q=1.0):
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f / SR
    al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]
    return signal.lfilter(b, a, x, axis=0)


def shelf(x, f, gain_db, kind="high"):
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f / SR
    cs, sn = np.cos(w0), np.sin(w0)
    al = sn / 2 * np.sqrt(2)
    sa = 2 * np.sqrt(A) * al
    if kind == "high":
        b = [A * ((A + 1) + (A - 1) * cs + sa), -2 * A * ((A - 1) + (A + 1) * cs), A * ((A + 1) + (A - 1) * cs - sa)]
        a = [(A + 1) - (A - 1) * cs + sa, 2 * ((A - 1) - (A + 1) * cs), (A + 1) - (A - 1) * cs - sa]
    else:
        b = [A * ((A + 1) - (A - 1) * cs + sa), 2 * A * ((A - 1) - (A + 1) * cs), A * ((A + 1) - (A - 1) * cs - sa)]
        a = [(A + 1) + (A - 1) * cs + sa, -2 * ((A - 1) + (A + 1) * cs), (A + 1) + (A - 1) * cs - sa]
    return signal.lfilter(b, a, x, axis=0)


@njit(cache=True)
def _svf(x, fc, q, mode):
    n = len(x)
    y = np.zeros(n)
    ic1 = 0.0
    ic2 = 0.0
    for i in range(n):
        g = np.tan(np.pi * min(fc[i], 20000.0) / 44100.0)
        k = 1.0 / q[i]
        a1 = 1.0 / (1.0 + g * (g + k))
        a2 = g * a1
        a3 = g * a2
        v3 = x[i] - ic2
        v1 = a1 * ic1 + a2 * v3
        v2 = ic2 + a2 * ic1 + a3 * v3
        ic1 = 2 * v1 - ic1
        ic2 = 2 * v2 - ic2
        if mode == 0:
            y[i] = v2
        elif mode == 1:
            y[i] = v1 * k  # normalised bandpass
        else:
            y[i] = x[i] - k * v1 - v2
    return y


def svf(x, fc, q=0.707, mode="lp"):
    n = len(x)
    fcv = _freq_arr(fc, n)
    qv = _freq_arr(q, n)
    m = {"lp": 0, "bp": 1, "hp": 2}[mode]
    if x.ndim == 2:
        return np.stack([_svf(x[:, c].copy(), fcv, qv, m) for c in range(2)], axis=1)
    return _svf(x.astype(np.float64), fcv, qv, m)


# ---------------------------------------------------------------- synthesis primitives
def modal(freqs, decays, amps, d, exc=None, jitter=0.0):
    """Sum of exponentially damped sinusoids (struck objects)."""
    n = n_of(d)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, dc, a in zip(freqs, decays, amps):
        f = f * (1 + _rng.uniform(-jitter, jitter))
        if f >= SR * 0.47:
            continue
        out += a * np.sin(2 * np.pi * f * t + _rng.uniform(0, 6.28)) * np.exp(-t / dc)
    a = n_of(0.0008)
    out[:a] *= np.linspace(0, 1, a)
    if exc is not None:
        out = signal.fftconvolve(out, exc)[:n]
    return out


def metal_hit(f0, d, bright=1.0, decay=0.5, ratios=None, jitter=0.01, n_modes=8):
    if ratios is None:
        ratios = [1.0, 2.32, 4.25, 6.63, 9.38, 12.6, 15.8, 19.7][:n_modes]
    freqs = [f0 * r for r in ratios]
    decays = [decay / (1 + 0.6 * i) for i in range(len(ratios))]
    amps = [bright ** i / (1 + 0.3 * i) for i in range(len(ratios))]
    return modal(freqs, decays, amps, d, jitter=jitter)


def bell(f0, d, decay=1.2, bright=0.7):
    ratios = [0.5, 1.0, 1.183, 1.506, 2.0, 2.514, 2.662, 3.011, 4.166]
    amps = [0.35, 1.0, 0.6, 0.45, 0.55, 0.25, 0.2, 0.18, 0.08]
    amps = [a * (bright ** i) for i, a in enumerate(amps)]
    decays = [decay * 1.6, decay, decay * 0.8, decay * 0.6, decay * 0.5, decay * 0.35, decay * 0.3, decay * 0.25, decay * 0.18]
    return modal([f0 * r for r in ratios], decays, amps, d, jitter=0.002)


def chime(f0, d, decay=0.8):
    """glassy chime (FM-ish partials)."""
    ratios = [1.0, 2.76, 5.40, 8.93]
    amps = [1.0, 0.35, 0.15, 0.06]
    decays = [decay, decay * 0.45, decay * 0.25, decay * 0.15]
    return modal([f0 * r for r in ratios], decays, amps, d, jitter=0.002)


def thump(f0, f1, d, tau=0.08, click=0.3, sweep_t=0.05):
    """kick-like body: sine pitch-drop + transient click."""
    n = n_of(d)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / max(sweep_t, 1e-4))
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / tau)
    c = hp(white(min(d, 0.02)), 1500) * env_exp(min(d, 0.02), 0.003)
    out = body
    out[:len(c)] += c * click * 3
    a = n_of(0.0006)
    out[:a] *= np.linspace(0, 1, a)
    return out


def noise_burst(d, lo, hi, tau, color="white", attack=0.0005):
    src = {"white": white, "pink": pink, "brown": brown}[color](d)
    return bp(src, lo, hi) * env_exp(d, tau, attack)


def whoosh(d, f0, f1, q=1.5, peak=0.5, color="pink", fpeak=None):
    """filtered-noise swish with rising/falling centre."""
    src = {"white": white, "pink": pink}[color](d)
    n = len(src)
    x = np.linspace(0, 1, n)
    fc = f0 * (f1 / f0) ** x
    y = svf(src, fc, q, "bp")
    e = np.where(x < peak, (x / peak) ** 2, ((1 - x) / (1 - peak)) ** 2.2)
    return y * e


def sparkle(d, density, f_lo, f_hi, decay=0.08, rise=False, rng_seed=None, amp_curve=None, stereo=True):
    """random short sine pings (glitter)."""
    n = n_of(d)
    outL = np.zeros(n)
    outR = np.zeros(n)
    cnt = int(density * d)
    times = np.sort(_rng.uniform(0, d * 0.92, cnt))
    for tm in times:
        pos = tm / d
        if rise:
            fl = f_lo * (f_hi / f_lo) ** (pos * 0.7)
            f = fl * (f_hi / fl) ** _rng.uniform(0, 0.4)
        else:
            f = f_lo * (f_hi / f_lo) ** _rng.uniform()
        dur = decay * 5
        p = chime(f, dur, decay) * _rng.uniform(0.4, 1.0)
        if amp_curve is not None:
            p *= np.interp(pos, np.linspace(0, 1, len(amp_curve)), amp_curve)
        o = int(tm * SR)
        k = min(len(p), n - o)
        pn = _rng.uniform(-0.9, 0.9)
        outL[o:o + k] += p[:k] * np.cos((pn + 1) * np.pi / 4)
        outR[o:o + k] += p[:k] * np.sin((pn + 1) * np.pi / 4)
    st = np.stack([outL, outR], axis=1)
    return st if stereo else st.mean(axis=1)


def crackle(d, rate, lo=1500, hi=9000, tau=0.002):
    imp = dust(d, rate)
    k = np.exp(-np.arange(n_of(tau * 6)) / (tau * SR))
    y = signal.fftconvolve(imp, k)[:len(imp)]
    return bp(y, lo, hi)


def distort(x, drive=2.0):
    return np.tanh(x * drive) / np.tanh(drive)


def ring(x, f):
    return x * sine(f, len(x) / SR)


def chorus_st(x, depth=0.004, rate=0.6):
    """mono -> stereo modulated delay widening."""
    n = len(x)
    t = np.arange(n) / SR
    out = []
    for ph in (0, np.pi / 2):
        dl = (0.012 + depth * (1 + np.sin(2 * np.pi * rate * t + ph)) / 2) * SR
        idx = np.arange(n) - dl
        out.append(0.6 * x + 0.5 * np.interp(idx, np.arange(n), x, left=0))
    return np.stack(out, axis=1)


# ---------------------------------------------------------------- reverb
_ir_cache = {}


def reverb_ir(rt=1.2, bright=6000, pre=0.01, size=1.0, seed_=7):
    key = (rt, bright, pre, size, seed_)
    if key in _ir_cache:
        return _ir_cache[key]
    r = np.random.default_rng(seed_)
    d = rt * 1.2
    n = n_of(d)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        w = r.standard_normal(n)
        # frequency dependent decay: blend bright early, darker late
        hi_part = lp(w, bright) * np.exp(-6.9 * t / (rt * 0.6))
        lo_part = lp(w, bright * 0.25) * np.exp(-6.9 * t / rt)
        ir = hi_part + lo_part
        # early reflections
        for k in range(10):
            dt = r.uniform(0.003, 0.04) * size
            ir[int(dt * SR)] += r.uniform(-1, 1) * 2.0 * (1 - k / 10)
        ir = np.concatenate([np.zeros(n_of(pre)), ir])
        ir[:n_of(0.002) + n_of(pre)] *= np.linspace(0, 1, n_of(0.002) + n_of(pre))
        chans.append(ir)
    ir = np.stack(chans, axis=1)
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    _ir_cache[key] = ir
    return ir


def reverb(x, wet=0.25, rt=1.2, bright=6000, pre=0.01, dry=1.0, tail=None):
    """returns stereo; appends tail."""
    ir = reverb_ir(rt, bright, pre)
    xs = to_stereo(x) if x.ndim == 1 else x
    if x.ndim == 1:
        xs = np.stack([x, x], axis=1)
    if tail is None:
        tail = rt
    n = len(xs) + n_of(tail)
    out = np.zeros((n, 2))
    for c in range(2):
        w = signal.fftconvolve(xs[:, c], ir[:, c])[:n]
        out[:len(w), c] += w * wet
    out[:len(xs)] += xs * dry
    return out


def delay(x, time, fb=0.35, wet=0.3, lp_f=5000, taps=6, pingpong=True):
    xs = x if x.ndim == 2 else np.stack([x, x], axis=1)
    n = len(xs) + n_of(time * taps)
    out = np.zeros((n, 2))
    out[:len(xs)] += xs
    cur = xs.copy()
    for k in range(1, taps + 1):
        cur = lp(cur, lp_f) * fb
        o = n_of(time * k)
        if pingpong:
            c = k % 2
            out[o:o + len(cur), c] += cur[:, c] * wet / fb * fb + cur[:, 1 - c] * 0.3 * wet
        else:
            out[o:o + len(cur)] += cur * wet
    return out


# ---------------------------------------------------------------- FluidSynth sample rendering
def _vlq(v):
    b = [v & 0x7F]
    v >>= 7
    while v:
        b.append((v & 0x7F) | 0x80)
        v >>= 7
    return bytes(reversed(b))


def _write_midi(path, notes, program, channel=0, bank=0, tpq=480, bpm=120, pitch_bend=None):
    """notes=[(start_sec, dur_sec, midi_note, vel)]"""
    spt = 60.0 / bpm / tpq
    ev = []
    for s, d, nn, v in notes:
        ev.append((int(round(s / spt)), 1, bytes([0x90 | channel, nn, v])))
        ev.append((int(round((s + d) / spt)), 0, bytes([0x80 | channel, nn, 0])))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray()
    trk += _vlq(0) + bytes([0xFF, 0x51, 3]) + struct.pack(">I", int(60e6 / bpm))[1:]
    if channel != 9:
        trk += _vlq(0) + bytes([0xB0 | channel, 0, bank])
        trk += _vlq(0) + bytes([0xC0 | channel, program])
    trk += _vlq(0) + bytes([0xB0 | channel, 7, 127])
    trk += _vlq(0) + bytes([0xB0 | channel, 11, 127])
    trk += _vlq(0) + bytes([0xB0 | channel, 91, 0])
    trk += _vlq(0) + bytes([0xB0 | channel, 93, 0])
    last = 0
    for tick, _, data in ev:
        trk += _vlq(tick - last) + data
        last = tick
    trk += _vlq(int(1.0 / spt)) + bytes([0xFF, 0x2F, 0])
    hdr = b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq)
    Path(path).write_bytes(hdr + b"MTrk" + struct.pack(">I", len(trk)) + bytes(trk))


def gm(program, notes, channel=0, gain=1.0, stereo=False):
    """Render GM notes via FluidSynth (cached). Returns float array (mono by default)."""
    cache = WORK / "sf_cache"
    cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.md5(repr((program, notes, channel)).encode()).hexdigest()[:16]
    wav = cache / f"gm_{program}_{key}.wav"
    if not wav.exists():
        mid = cache / f"gm_{key}.mid"
        _write_midi(mid, notes, program, channel)
        subprocess.run([FLUIDSYNTH, "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR),
                        "-F", str(wav), "-O", "s16", str(SF2), str(mid)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        mid.unlink(missing_ok=True)
    x, sr = sf.read(str(wav), always_2d=True)
    assert sr == SR
    # trim leading silence
    a = np.max(np.abs(x), axis=1)
    nz = np.nonzero(a > 1e-4)[0]
    x = x[nz[0]:] if len(nz) else x
    x = x * gain
    return x if stereo else x.mean(axis=1)


def mcp_voice(name: str, params: dict) -> np.ndarray:
    """Render a dry voice using the local game-sfx MCP's stdio transport."""
    work = WORK / "mcp"
    work.mkdir(parents=True, exist_ok=True)
    requests = [
        {"id": 1, "method": "initialize", "params": {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "digforge-sfx", "version": "1"},
        }},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/call", "params": {
            "name": "synthesize_sfx",
            "arguments": {"params": params, "fileName": f"{name}.wav"},
        }},
    ]
    with subprocess.Popen(
        ["node", str(SFX_MCP)], cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        text=True, encoding="utf-8",
    ) as server:
        try:
            for request in requests:
                server.stdin.write(json.dumps({"jsonrpc": "2.0", **request}) + "\n")
                server.stdin.flush()
                if "id" not in request:
                    continue
                while True:
                    line = server.stdout.readline()
                    if not line:
                        raise RuntimeError("Game SFX MCP closed before returning audio")
                    response = json.loads(line)
                    if response.get("id") == request["id"]:
                        break
                if "error" in response:
                    raise RuntimeError(response["error"])
            result = response["result"]
            if result.get("isError"):
                raise RuntimeError(result["content"])
            encoded = next(item["data"] for item in result["content"] if item["type"] == "audio")
        finally:
            server.terminate()
    samples, rate = sf.read(io.BytesIO(base64.b64decode(encoded)))
    if rate != SR or samples.ndim != 1:
        raise ValueError("Game SFX MCP voice must be mono at 44.1 kHz")
    return samples


# ---------------------------------------------------------------- mastering
def kweight(x):
    m = x if x.ndim == 1 else x.mean(axis=1)
    y = shelf(m, 1500, 4.0, "high")
    y = hp(y, 60, 2)
    return y


def loudness_peak_window(x, win=0.1):
    """max short-window RMS (dBFS) after K-ish weighting -> perceptual 'hit' loudness."""
    y = kweight(x)
    w = n_of(win)
    if len(y) < w:
        y = np.pad(y, (0, w - len(y)))
    p = np.convolve(y ** 2, np.ones(w) / w, mode="valid")
    return 10 * np.log10(np.max(p) + 1e-12)


def limiter(x, ceiling_db=-1.0, look=0.002, release=0.06):
    c = db(ceiling_db)
    a = np.abs(x) if x.ndim == 1 else np.max(np.abs(x), axis=1)
    need = np.minimum(1.0, c / np.maximum(a, 1e-9))
    L = n_of(look)
    # min over lookahead window
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(need, size=2 * L + 1, mode="nearest")
    # smooth release (one-pole on recovery), instant attack
    g = _release(g, np.exp(-1 / (release * SR)))
    g = np.convolve(g, np.ones(L) / L, mode="same")
    g = np.minimum(g, minimum_filter1d(need, size=2 * L + 1, mode="nearest"))
    return x * g if x.ndim == 1 else x * g[:, None]


@njit(cache=True)
def _release(g, coef):
    out = np.empty_like(g)
    s = 1.0
    for i in range(len(g)):
        if g[i] < s:
            s = g[i]
        else:
            s = coef * s + (1 - coef) * g[i]
        out[i] = s
    return out


def trim_and_finish(x, thresh_db=-60, tail_db=-70, fout=0.03, fin_samples=16):
    """remove leading silence, cut trailing below tail_db, fade end, DC-block."""
    x = hp(x, 18, 2)
    a = np.abs(x) if x.ndim == 1 else np.max(np.abs(x), axis=1)
    pk = np.max(a) + 1e-12
    on = np.nonzero(a > pk * db(thresh_db))[0]
    start = max(0, on[0] - 4) if len(on) else 0
    # trailing: last sample above tail threshold (smoothed)
    env = np.convolve(a, np.ones(256) / 256, mode="same")
    above = np.nonzero(env > pk * db(tail_db))[0]
    end = min(len(x), above[-1] + n_of(0.01)) if len(above) else len(x)
    y = x[start:end]
    k = min(fin_samples, len(y))
    r = np.linspace(0, 1, k) ** 0.5
    y[:k] = (y[:k].T * r).T
    y = fade(y, 0, min(fout, len(y) / SR * 0.3))
    return y


def finish(x, target_db, ceiling_db=-1.0, stereo=None):
    x = np.asarray(x, dtype=np.float64)
    if stereo is False and x.ndim == 2:
        x = x.mean(axis=1)
    if stereo is True and x.ndim == 1:
        x = np.stack([x, x], axis=1)
    x = trim_and_finish(x)
    L = loudness_peak_window(x)
    x = x * db(target_db - L)
    x = limiter(x, ceiling_db)
    x = trim_and_finish(x, fin_samples=8, fout=0.01)
    return x


def write_wav(path, x):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), np.clip(x, -1, 1), SR, subtype="PCM_16")


# ---------------------------------------------------------------- extra helpers
@njit(cache=True)
def _ks(n, buf, damp, blend):
    L = len(buf)
    out = np.zeros(n)
    idx = 0
    for i in range(n):
        v = buf[idx]
        out[i] = v
        nxt = buf[(idx + 1) % L]
        buf[idx] = damp * (blend * v + (1 - blend) * nxt)
        idx = (idx + 1) % L
    return out


def karplus(f, d, damp=0.996, bright=0.5):
    L = max(2, int(round(SR / f)))
    buf = _rng.uniform(-1, 1, L)
    buf = lp(buf, 2000 + bright * 12000, 1) if L > 12 else buf
    return _ks(n_of(d), buf.astype(np.float64), damp, 0.5) * env_exp(d, d)


def nf(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def reverse(x):
    return x[::-1].copy()


def varispeed(x, ratio):
    """resample by (possibly time-varying) playback ratio."""
    if np.isscalar(ratio):
        pos = np.arange(0, len(x) - 1, ratio)
    else:
        r = np.asarray(ratio, float)
        pos = np.cumsum(np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, len(r)), r))
        pos = pos[pos < len(x) - 1]
    if x.ndim == 2:
        return np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)
    return np.interp(pos, np.arange(len(x)), x)


def pad(x, d):
    n = n_of(d)
    if len(x) >= n:
        return x[:n]
    z = np.zeros((n - len(x),) + x.shape[1:])
    return np.concatenate([x, z])


def wood(f0, d, decay=0.08):
    """marimba / kalimba-like soft mallet tone."""
    return modal([f0, f0 * 3.93, f0 * 9.2], [decay, decay * 0.3, decay * 0.12], [1.0, 0.25, 0.06], d, jitter=0.002)


def pluck_tone(f0, d, decay=0.25, bright=0.4):
    """soft harp-like tone (additive, fast attack)."""
    n = n_of(d)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for h in range(1, 8):
        if f0 * h > SR * 0.45:
            break
        out += (bright ** (h - 1)) / h * np.sin(2 * np.pi * f0 * h * t + _rng.uniform(0, 6)) * np.exp(-t * h / decay * 0.7)
    a = n_of(0.002)
    out[:a] *= np.linspace(0, 1, a)
    return out


def pad_tone(freqs, d, attack=0.3, release=0.5, detune=0.006, bright=2500, shape="saw"):
    """warm detuned pad chord, mono."""
    out = np.zeros(n_of(d))
    for f in freqs:
        for k in (-1, 0, 1):
            osc = saw if shape == "saw" else triangle
            out += osc(f * (1 + k * detune), d) * (0.6 if k else 1.0)
    out = lp(out, bright, 2)
    e = env_points(d, [(0, 0), (attack, 1), (max(attack, d - release), 0.8), (d, 0)])
    return out * e / (len(freqs) * 2)


def formant_vox(f0, d, vowel="a", vib=5.0, vib_depth=0.012, voices=5, detune=0.01):
    """synthetic choir 'aah'/'ooh'."""
    F = {"a": [(800, 80, 1.0), (1150, 90, 0.5), (2900, 120, 0.25), (3900, 130, 0.12)],
         "o": [(450, 70, 1.0), (800, 80, 0.4), (2830, 100, 0.1)],
         "u": [(325, 50, 1.0), (700, 60, 0.25), (2530, 170, 0.05)],
         "e": [(400, 60, 1.0), (1600, 80, 0.35), (2700, 120, 0.2)]}[vowel]
    n = n_of(d)
    t = np.arange(n) / SR
    src = np.zeros(n)
    for v in range(voices):
        fv = f0 * (1 + _rng.uniform(-detune, detune)) * (1 + vib_depth * np.sin(2 * np.pi * (vib + _rng.uniform(-0.6, 0.6)) * t + _rng.uniform(0, 6)))
        src += saw(fv, d)
    src /= voices
    out = np.zeros(n)
    for fc, bw, g in F:
        out += svf(src, fc, fc / bw, "bp") * g
    return out


def riser(d, f0=300, f1=6000, q=2.0, color="white"):
    src = white(d) if color == "white" else pink(d)
    x = np.linspace(0, 1, n_of(d))
    y = svf(src, f0 * (f1 / f0) ** x, q, "bp")
    return y * x ** 1.5


def st_spread(x, ms=0.012):
    """cheap mono->stereo haas-ish widening (decorrelated)."""
    d1 = np.concatenate([np.zeros(n_of(ms)), x])[:len(x)]
    return np.stack([x * 0.8 + d1 * 0.2, x * 0.8 - d1 * 0.2 + 0.2 * x], axis=1)
