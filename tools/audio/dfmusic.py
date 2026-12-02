"""Arcana Digforge BGM 作曲・レンダリング用ミニライブラリ。

MIDI をトラック（ステム）ごとに書き出し → fluidsynth（FluidR3_GM.sf2）で個別レンダリング →
numpy/scipy でミックス（EQ・畳み込みリバーブ・リミッタ・ラウドネス正規化）→ OGG Vorbis 出力。

ループ曲は「ループ本体を2回並べて」レンダリングし、2周目 [L, 2L) を切り出す。
2周目の頭には1周目の残響・リリースが乗っているので、末尾→先頭の継ぎ目が実演奏と同じ状態になる。
（fluidsynth のイベント処理の量子化誤差を吸収するため継ぎ目に 20ms の相関クロスフェードを入れる）

使い方: python tools/audio/build_bgm.py [曲名...]
"""
from __future__ import annotations

import math
import os
import random
import re
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.path.join(ROOT, "_work", "audio", "bgm")
OUT = os.path.join(ROOT, "assets", "audio", "bgm")
FLUIDSYNTH = r"C:/tools/fluidsynth/fluidsynth-v2.6.1-win10-x64-cpp11/bin/fluidsynth.exe"
SF2 = r"C:/tools/soundfonts/FluidR3_GM.sf2"
SR = 44100
PPQ = 960

# ---------------------------------------------------------------- pitch / chord
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def P(p) -> int:
    """'C4'=60, 'F#3', 'Bb5', 数値はそのまま。"""
    if isinstance(p, (int, np.integer)):
        return int(p)
    m = re.fullmatch(r"([A-Ga-g])([#b]*)(-?\d+)", p.strip())
    if not m:
        raise ValueError(f"bad pitch {p!r}")
    pc = _PC[m.group(1).upper()] + m.group(2).count("#") - m.group(2).count("b")
    return 12 * (int(m.group(3)) + 1) + pc


QUAL = {
    "": [0, 4, 7], "maj": [0, 4, 7], "m": [0, 3, 7], "5": [0, 7],
    "7": [0, 4, 7, 10], "maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10], "mmaj7": [0, 3, 7, 11],
    "dim": [0, 3, 6], "dim7": [0, 3, 6, 9], "m7b5": [0, 3, 6, 10], "aug": [0, 4, 8],
    "sus4": [0, 5, 7], "sus2": [0, 2, 7], "7sus4": [0, 5, 7, 10],
    "add9": [0, 4, 7, 14], "madd9": [0, 3, 7, 14], "6": [0, 4, 7, 9], "m6": [0, 3, 7, 9],
    "9": [0, 4, 7, 10, 14], "m9": [0, 3, 7, 10, 14], "maj9": [0, 4, 7, 11, 14],
    "7b9": [0, 4, 7, 10, 13], "maj7#11": [0, 4, 7, 11, 18], "m11": [0, 3, 7, 10, 14, 17],
    "6/9": [0, 4, 7, 9, 14], "7#5": [0, 4, 8, 10], "add2": [0, 2, 4, 7], "m(b6)": [0, 3, 7, 8],
}


def parse_chord(sym: str):
    """'D/F#' -> (root_pc, intervals, bass_pc)"""
    m = re.fullmatch(r"([A-G])([#b]?)(.*?)(?:/([A-G][#b]?))?", sym.strip())
    if not m:
        raise ValueError(f"bad chord {sym!r}")
    root = (_PC[m.group(1)] + (1 if m.group(2) == "#" else -1 if m.group(2) == "b" else 0)) % 12
    q = m.group(3)
    if q not in QUAL:
        raise ValueError(f"unknown chord quality {q!r} in {sym}")
    bass = root
    if m.group(4):
        b = m.group(4)
        bass = (_PC[b[0]] + (1 if b[1:] == "#" else -1 if b[1:] == "b" else 0)) % 12
    return root, QUAL[q], bass


def chord_pcs(sym):
    r, iv, _ = parse_chord(sym)
    return [(r + i) % 12 for i in iv]


def voicing(sym, lo, hi, n=None, prev=None, top=None, drop_root=False):
    """lo..hi の範囲で和音を積む。prev があれば最小移動の転回を選ぶ。"""
    lo, hi = P(lo), P(hi)
    r, iv, _ = parse_chord(sym)
    pcs = [(r + i) % 12 for i in iv]
    if drop_root and len(pcs) > 3:
        pcs = pcs[1:]
    # 9th 等は積み上げ順で自然に配置される
    n = n or len(pcs)
    cands = []
    for rot in range(len(pcs)):
        order = pcs[rot:] + pcs[:rot]
        for base in range(lo, lo + 12):
            if base % 12 != order[0]:
                continue
            notes = [base]
            k = 1
            while len(notes) < n:
                pc = order[k % len(order)]
                nx = notes[-1] + 1
                while nx % 12 != pc:
                    nx += 1
                notes.append(nx)
                k += 1
            if notes[-1] <= hi:
                cands.append(notes)
            # 1オクターブ上も候補
            up = [x + 12 for x in notes]
            if up[-1] <= hi:
                cands.append(up)
    if not cands:
        raise ValueError(f"no voicing for {sym} in {lo}-{hi}")
    if top is not None:
        top = P(top)
        cands.sort(key=lambda c: (abs(c[-1] - top), sum(c)))
        return cands[0]
    if prev:
        def cost(c):
            a, b = sorted(c), sorted(prev)
            m_ = min(len(a), len(b))
            return sum(abs(x - y) for x, y in zip(a[:m_], b[:m_])) + abs(np.mean(a) - np.mean(b))
        cands.sort(key=cost)
        return cands[0]
    cands.sort(key=lambda c: c[0])
    return cands[0]


def bass_note(sym, lo="E1", hi="D#3", degree="R"):
    r, iv, b = parse_chord(sym)
    if degree == "R":
        pc = b
    elif degree == "r":  # 転回無視の根音
        pc = r
    elif degree == "5":
        pc = (r + 7) % 12
    elif degree == "3":
        pc = (r + iv[1]) % 12
    elif degree == "7":
        pc = (r + (iv[3] if len(iv) > 3 else 10)) % 12
    elif degree == "b7":
        pc = (r + 10) % 12
    elif degree == "6":
        pc = (r + 9) % 12
    elif degree == "2":
        pc = (r + 2) % 12
    elif degree == "4":
        pc = (r + 5) % 12
    else:
        raise ValueError(degree)
    lo_ = P(lo)
    x = lo_ + ((pc - lo_) % 12)
    if x > P(hi):
        x -= 12
    return x


def prog(text, t0=0.0):
    """'G:4 D/F#:4 ...' -> [(t, dur, sym)]"""
    out, t = [], t0
    for tok in text.split():
        if tok == "|":
            continue
        sym, d = tok.rsplit(":", 1)
        d = float(Fraction(d))
        out.append((t, d, sym))
        t += d
    return out


def chord_at(pr, t):
    for (s, d, sym) in pr:
        if s <= t + 1e-9 < s + d:
            return sym
    return pr[-1][2]


SCALES = {
    "maj": [0, 2, 4, 5, 7, 9, 11], "min": [0, 2, 3, 5, 7, 8, 10], "hmin": [0, 2, 3, 5, 7, 8, 11],
    "dor": [0, 2, 3, 5, 7, 9, 10], "mix": [0, 2, 4, 5, 7, 9, 10], "lyd": [0, 2, 4, 6, 7, 9, 11],
    "phr": [0, 1, 3, 5, 7, 8, 10],
}


def dshift(p, steps, key):
    """key='G:maj' の音階上で p を steps 度ずらす（3度下=-2）。音階外の音は直下の音階音基準。"""
    tonic, mode = key.split(":")
    t = P(tonic + "0") % 12
    sc = SCALES[mode]
    base = p
    while (base - t) % 12 not in sc:
        base -= 1
    chrom = p - base
    o, r = divmod(base - t, 12)
    o2, d2 = divmod(o * 7 + sc.index(r) + steps, 7)
    return t + o2 * 12 + sc[d2] + chrom


# ---------------------------------------------------------------- drums
DR = {
    "kick": 36, "kick2": 35, "snare": 38, "snare2": 40, "rim": 37, "clap": 39,
    "hhc": 42, "hhp": 44, "hho": 46, "crash": 49, "crash2": 57, "ride": 51, "bell": 53,
    "tamb": 54, "splash": 55, "cowbell": 56, "china": 52, "vibra": 58,
    "tomL": 41, "tomL2": 43, "tomM": 45, "tomM2": 47, "tomH": 48, "tomH2": 50,
    "bongoH": 60, "bongoL": 61, "congaM": 62, "congaH": 63, "congaL": 64,
    "timbH": 65, "timbL": 66, "agogoH": 67, "agogoL": 68, "cabasa": 69, "shaker": 70,
    "guiroS": 73, "guiroL": 74, "claves": 75, "wbH": 76, "wbL": 77, "triM": 80, "triO": 81,
    "cuicaO": 79, "cuicaM": 78, "whistleS": 71,
}


# ---------------------------------------------------------------- tracks
class Track:
    def __init__(self, song, name, prog_, bank=0, drum=False, pan=64, chorus=0, gain=0.0,
                 hp=None, lp=None, rev=0.25, ht=0.005, hv=5, gate=0.92, expr=127, vol=100,
                 pb_range=None, lvl=None):
        self.song, self.name, self.prog, self.bank, self.drum = song, name, prog_, bank, drum
        self.pan, self.chorus, self.gain, self.hp, self.lp, self.rev = pan, chorus, gain, hp, lp, rev
        self.ht, self.hv, self.gate, self.expr, self.vol = ht, hv, gate, expr, vol
        self.lvl = lvl  # ステムの目標ラウドネス（LU, ミックス基準 -20 LUFS に対する相対）
        self.notes = []  # [t, d, pitch, vel, humanize]
        self.ccs = []    # [t, cc, val]

    def note(self, t, d, p, v=80, gate=None, human=True):
        g = self.gate if gate is None else gate
        v = int(max(1, min(127, round(v))))
        self.notes.append([float(t), max(0.02, float(d) * g), P(p), v, human])

    def cc(self, t, c, v):
        self.ccs.append([float(t), int(c), int(max(0, min(127, round(v))))])

    def swell(self, t0, t1, v0, v1, c=11, step=0.125, curve=1.0):
        n = max(1, int(round((t1 - t0) / step)))
        for i in range(n + 1):
            x = i / n
            self.cc(t0 + (t1 - t0) * x, c, v0 + (v1 - v0) * (x ** curve))


class Song:
    def __init__(self, name, bpm, bars, bpb=4, loop=True, tail=3.0, seed=1,
                 reverb=None, lufs=-16.0, ceiling=-1.0, shelf=-1.0, tempo_map=None,
                 lead_silence=0.0):
        self.name, self.bpm, self.bars, self.bpb, self.loop = name, bpm, bars, bpb, loop
        self.tail, self.seed = tail, seed
        self.reverb = dict(decay=2.0, predelay=0.02, wet=1.0, damp=0.55, early=0.25)
        if reverb:
            self.reverb.update(reverb)
        self.lufs, self.ceiling, self.shelf = lufs, ceiling, shelf
        self.tempo_map = tempo_map  # [(beat, bpm)] jingle 用
        self.tracks: list[Track] = []
        self.length_beats = bars * bpb
        self.fade_out = 0.0

    # ----- helpers
    def B(self, bar, beat=0.0):
        return bar * self.bpb + beat

    def track(self, name, prog_, **kw):
        t = Track(self, name, prog_, **kw)
        self.tracks.append(t)
        return t

    def seq(self, tr, t0, text, vel=80, trans=0, gate=None, oct=0, dia=0, key=None):
        """メロディ記法: 'E5:1 D5:.5 r:.5 C5+E5:2^' (^強 _弱 ' スタッカート ~レガート @v 音量指定)"""
        t = float(t0)
        d = 1.0
        for tok in text.replace("|", " ").split():
            if tok in ("|", ","):
                continue
            v = vel
            g = gate
            m = re.fullmatch(r"([^:@]+)(?::([0-9./]+))?([\^_'~]*)(?:@(\d+))?", tok)
            if not m:
                raise ValueError(f"bad token {tok!r}")
            pp, dd, mods, vv = m.groups()
            if dd:
                d = float(Fraction(dd)) if "/" in dd else float(dd)
            if vv:
                v = int(vv)
            for ch in mods:
                if ch == "^":
                    v += 14
                elif ch == "_":
                    v -= 14
                elif ch == "'":
                    g = 0.45
                elif ch == "~":
                    g = 1.0
            if pp != "r":
                for q in pp.split("+"):
                    pq = P(q)
                    if dia:
                        pq = dshift(pq, dia, key)
                    tr.note(t, d, pq + trans + 12 * oct, v, gate=g)
            t += d
        return t

    def strum(self, tr, t, d, pitches, v=70, spread=0.010, up=False, gate=None):
        ps = sorted(P(p) for p in pitches)
        if up:
            ps = ps[::-1]
        spb = 60.0 / self.bpm
        for i, p in enumerate(ps):
            dt = i * spread / spb
            tr.note(t + dt, d - dt, p, v - (i * 2 if not up else 0), gate=gate)

    def comp(self, tr, pr, pattern, lo, hi, vel=70, n=None, step=0.25, gate=None, strum=0.0,
             accents=None, top=None, drop_root=False):
        """パターン文字列（step 刻み、x/X/o/数字=打点）で和音を刻む。"""
        prev = None
        plen = len(pattern) * step
        for (s, dur, sym) in pr:
            vo = voicing(sym, lo, hi, n=n, prev=prev, top=top, drop_root=drop_root)
            prev = vo
            hits = []
            t = s
            while t < s + dur - 1e-9:
                off = (t - self_floor(t, plen))
                idx = int(round(off / step)) % len(pattern)
                c = pattern[idx]
                if c != ".":
                    hits.append((t, c))
                t += step
            for i, (ht, c) in enumerate(hits):
                nxt = hits[i + 1][0] if i + 1 < len(hits) else s + dur
                v = _accent(c, vel)
                if strum > 0:
                    self.strum(tr, ht, nxt - ht, vo, v, spread=strum, up=(c == "u"), gate=gate)
                else:
                    for p in vo:
                        tr.note(ht, nxt - ht, p, v, gate=gate)

    def pad(self, tr, pr, lo, hi, vel=60, n=None, gate=0.98, top=None, drop_root=False):
        prev = None
        for (s, dur, sym) in pr:
            vo = voicing(sym, lo, hi, n=n, prev=prev, top=top, drop_root=drop_root)
            prev = vo
            for p in vo:
                tr.note(s, dur, p, vel, gate=gate)

    def arp(self, tr, pr, pattern, step=0.5, lo="C4", hi="C6", vel=70, n=4, gate=None, accent=None):
        """pattern: 和音構成音インデックス（4,5.. はオクターブ上）。'-'/None は休符"""
        prev = None
        for (s, dur, sym) in pr:
            vo = voicing(sym, lo, hi, n=n, prev=prev)
            prev = vo
            t = s
            k = 0
            while t < s + dur - 1e-9:
                idx = pattern[k % len(pattern)]
                if idx is not None and idx != "-":
                    o, i = divmod(int(idx), len(vo))
                    p = vo[i] + 12 * o
                    v = vel
                    if accent and k % accent == 0:
                        v += 10
                    tr.note(t, min(step, s + dur - t), p, v, gate=gate)
                t += step
                k += 1

    def bassline(self, tr, pr, pattern, lo="E1", hi="D#3", vel=85, gate=None):
        """pattern: 'R:1 5:1 R:.5 8:.5 ...' を各コード長ぶん繰り返す。8=根音オクターブ上, r=休符"""
        toks = []
        for tok in pattern.split():
            deg, d = tok.split(":")
            toks.append((deg, float(Fraction(d))))
        for (s, dur, sym) in pr:
            t = s
            k = 0
            while t < s + dur - 1e-9:
                deg, d = toks[k % len(toks)]
                d = min(d, s + dur - t)
                acc = deg.endswith("^")
                deg = deg.rstrip("^")
                if deg not in ("-", "rest"):
                    if deg == "8":
                        p = bass_note(sym, lo, hi, "R") + 12
                    elif deg == "-5":
                        p = bass_note(sym, lo, hi, "5")
                        if p > bass_note(sym, lo, hi, "R"):
                            p -= 12
                    else:
                        p = bass_note(sym, lo, hi, deg)
                    tr.note(t, d, p, vel + (12 if acc else 0), gate=gate)
                t += d
                k += 1

    def drums(self, tr, t0, bars, pats, step=0.25, vel=80, vmap=None):
        """pats: {'kick': 'x...x...', ...} 文字列は step 刻み、bars 小節ぶん繰り返し"""
        total = bars * self.bpb
        for key, pat in pats.items():
            note = DR[key] if isinstance(key, str) else key
            pat = pat.replace(" ", "").replace("|", "")
            n = int(round(total / step))
            for i in range(n):
                c = pat[i % len(pat)]
                if c == ".":
                    continue
                tr.note(t0 + i * step, step, note, _accent(c, vel), gate=1.0)

    def roll(self, tr, t0, t1, p, v0, v1, step=0.125):
        n = int(round((t1 - t0) / step))
        for i in range(n):
            x = i / max(1, n - 1)
            tr.note(t0 + i * step, step, p, v0 + (v1 - v0) * x, gate=1.0)

    # ----- render
    def render(self, verbose=True):
        return render_song(self, verbose)


def self_floor(t, plen):
    return math.floor(t / plen + 1e-9) * plen


def _accent(c, vel):
    if c == "X":
        return vel + 22
    if c in "xdu":
        return vel
    if c == "o":
        return vel - 25
    if c.isdigit():
        return int(c) * 13 + 8
    return vel


# ---------------------------------------------------------------- MIDI writer
def _vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def write_midi(path, events, tempo_events):
    """events: [(tick, order, bytes)]"""
    evs = []
    for tick, uspq in tempo_events:
        evs.append((tick, -1, b"\xff\x51\x03" + struct.pack(">I", uspq)[1:]))
    evs += events
    evs.sort(key=lambda e: (e[0], e[1]))
    data = bytearray()
    last = 0
    for tick, _, b in evs:
        data += _vlq(tick - last) + b
        last = tick
    data += _vlq(0) + b"\xff\x2f\x00"
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, PPQ))
        f.write(b"MTrk" + struct.pack(">I", len(data)) + data)


def song_tempo(song):
    if song.tempo_map:
        return [(int(round(b * PPQ)), int(round(60e6 / bpm))) for b, bpm in song.tempo_map]
    return [(0, int(round(60e6 / song.bpm)))]


def beat_to_sec(song, beat):
    tm = song_tempo(song)
    tick = beat * PPQ
    sec = 0.0
    for i, (tk, us) in enumerate(tm):
        nxt = tm[i + 1][0] if i + 1 < len(tm) else float("inf")
        if tick <= tk:
            break
        seg = min(tick, nxt) - tk
        sec += seg / PPQ * us / 1e6
    return sec


def track_events(song, tr, copies, end_beat):
    rng = random.Random(f"{song.name}:{tr.name}:{song.seed}")
    L = song.length_beats
    spb = 60.0 / song.bpm
    notes = []
    for (t, d, p, v, hum) in tr.notes:
        if hum:
            t = t + rng.gauss(0, tr.ht) / spb
            v = int(max(1, min(127, v + rng.randint(-tr.hv, tr.hv))))
        notes.append((t, d, p, v))
    ccs = list(tr.ccs)
    if song.loop:
        notes = [((t % L), d, p, v) for (t, d, p, v) in notes]
        ccs = [((t % L), c, v) for (t, c, v) in ccs]
    ch = 9 if tr.drum else 0
    ev = []
    ev.append((0, 0, bytes([0xB0 | ch, 0, tr.bank if not tr.drum else 0])))
    ev.append((0, 0, bytes([0xB0 | ch, 32, 0])))
    ev.append((0, 1, bytes([0xC0 | ch, tr.prog])))
    ev.append((0, 2, bytes([0xB0 | ch, 7, tr.vol])))
    ev.append((0, 2, bytes([0xB0 | ch, 10, tr.pan])))
    ev.append((0, 2, bytes([0xB0 | ch, 91, 0])))
    ev.append((0, 2, bytes([0xB0 | ch, 93, tr.chorus])))
    has_cc11_at0 = any(abs(t) < 1e-6 and c == 11 for (t, c, v) in ccs)
    for k in range(copies):
        off = k * L if song.loop else 0
        if not has_cc11_at0:
            ev.append((int(round(off * PPQ)), 3, bytes([0xB0 | ch, 11, tr.expr])))
        for (t, c, v) in ccs:
            ev.append((int(round((t + off) * PPQ)), 3, bytes([0xB0 | ch, c, v])))
        # 同音の重なりを解消
        bypitch = {}
        for (t, d, p, v) in sorted(notes):
            bypitch.setdefault(p, []).append([t + off, d, v])
        for p, lst in bypitch.items():
            for i, (t, d, v) in enumerate(lst):
                if i + 1 < len(lst):
                    d = min(d, lst[i + 1][0] - t - 0.01)
                if d <= 0.005:
                    continue
                on = max(0, int(round(t * PPQ)))
                off_ = max(on + 1, int(round((t + d) * PPQ)))
                ev.append((on, 5, bytes([0x90 | ch, p, v])))
                ev.append((off_, 4, bytes([0x80 | ch, p, 0])))
        if not song.loop:
            break
    # 末尾ダミー（レンダリング長の確保）
    ev.append((int(round(end_beat * PPQ)), 9, bytes([0xB0 | ch, 110, 0])))
    return ev


def render_stem(midi, wav):
    cmd = [FLUIDSYNTH, "-q", "-n", "-i", "-R", "0", "-C", "1", "-g", "0.6", "-r", str(SR),
           "-O", "float", "-o", "synth.polyphony=512", "-o", "synth.chorus.level=1.2",
           "-o", "synth.chorus.depth=6", "-o", "synth.chorus.speed=0.35",
           "-F", wav, SF2, midi]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(wav):
        raise RuntimeError(f"fluidsynth failed: {r.stderr}")


# ---------------------------------------------------------------- DSP
def make_ir(decay=2.0, predelay=0.02, damp=0.55, early=0.25, seed=7):
    rng = np.random.default_rng(seed)
    n = int(SR * (decay * 1.6 + predelay + 0.1))
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    bands = [(None, 400, decay * 1.15), (400, 3000, decay), (3000, None, decay * damp)]
    for ch in range(2):
        noise = rng.standard_normal(n)
        acc = np.zeros(n)
        for lo, hi, rt in bands:
            if lo is None:
                sos = signal.butter(2, hi, "lowpass", fs=SR, output="sos")
            elif hi is None:
                sos = signal.butter(2, lo, "highpass", fs=SR, output="sos")
            else:
                sos = signal.butter(2, [lo, hi], "bandpass", fs=SR, output="sos")
            b = signal.sosfilt(sos, noise)
            acc += b * 10 ** (-3 * t / rt)
        # 立ち上がりを滑らかに（拡散音の密度上昇）
        env_in = np.clip(t / 0.06, 0, 1) ** 1.5
        acc *= env_in
        # 初期反射
        for _ in range(14):
            tt = rng.uniform(0.004, 0.07)
            idx = int(tt * SR)
            acc[idx] += rng.uniform(-1, 1) * early * 6 * (1 - tt / 0.08)
        shift = int(predelay * SR)
        ir[shift:, ch] = acc[: n - shift]
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    return ir


def reverb(x, rv):
    ir = make_ir(rv["decay"], rv["predelay"], rv["damp"], rv["early"])
    out = np.zeros((x.shape[0] + ir.shape[0] - 1, 2))
    for c in range(2):
        out[:, c] = signal.oaconvolve(x[:, c], ir[:, c])
    return out[: x.shape[0]] * rv["wet"] * 0.35


def filt(x, hp=None, lp=None, shelf_db=0.0, shelf_f=8000):
    if hp:
        x = signal.sosfilt(signal.butter(2, hp, "highpass", fs=SR, output="sos"), x, axis=0)
    if lp:
        x = signal.sosfilt(signal.butter(2, lp, "lowpass", fs=SR, output="sos"), x, axis=0)
    if shelf_db:
        b, a = _shelf(shelf_db, shelf_f, 0.707, high=True)
        x = signal.lfilter(b, a, x, axis=0)
    return x


def _shelf(G, fc, Q, high=True, fs=SR):
    A = 10 ** (G / 40)
    w0 = 2 * math.pi * fc / fs
    al = math.sin(w0) / (2 * Q)
    c = math.cos(w0)
    if high:
        b = [A * ((A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
             A * ((A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al)]
        a = [(A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c),
             (A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al]
    else:
        b = [A * ((A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al), 2 * A * ((A - 1) - (A + 1) * c),
             A * ((A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al)]
        a = [(A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al, -2 * ((A - 1) + (A + 1) * c),
             (A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al]
    return np.array(b) / a[0], np.array(a) / a[0]


def lufs(x, fs=SR):
    """ITU-R BS.1770-4 統合ラウドネス"""
    b1, a1 = _shelf(4.0, 1500.0, 1 / math.sqrt(2), True, fs)
    w0 = 2 * math.pi * 38.0 / fs
    al = math.sin(w0) / (2 * 0.5)
    c = math.cos(w0)
    b2 = np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2]) / (1 + al)
    a2 = np.array([1 + al, -2 * c, 1 - al]) / (1 + al)
    y = signal.lfilter(b1, a1, x, axis=0)
    y = signal.lfilter(b2, a2, y, axis=0)
    blk, hop = int(0.4 * fs), int(0.1 * fs)
    if y.shape[0] < blk:
        blk = y.shape[0]
    ms = []
    for i in range(0, y.shape[0] - blk + 1, hop):
        ms.append(np.mean(y[i:i + blk] ** 2, axis=0).sum())
    ms = np.array(ms)
    l = -0.691 + 10 * np.log10(ms + 1e-12)
    g = ms[l > -70]
    if len(g) == 0:
        return -99.0
    rel = -0.691 + 10 * np.log10(np.mean(g)) - 10
    g2 = ms[(l > -70) & (l > rel)]
    return float(-0.691 + 10 * np.log10(np.mean(g2)))


def true_peak_db(x):
    up = signal.resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.max(np.abs(up)) + 1e-12)


def limiter(x, ceiling_db=-1.0, la_ms=4.0, rel_ms=150.0):
    c = 10 ** (ceiling_db / 20)
    hop = 16
    a = np.max(np.abs(x), axis=1)
    nb = int(math.ceil(len(a) / hop))
    a = np.pad(a, (0, nb * hop - len(a)))
    pk = a.reshape(nb, hop).max(axis=1)
    req = np.minimum(1.0, c / np.maximum(pk, 1e-9))
    la = max(1, int(round(la_ms * SR / 1000 / hop)))
    req = minimum_filter1d(req, size=2 * la + 1)
    rc = math.exp(-hop / (rel_ms * SR / 1000))
    g = np.empty_like(req)
    cur = 1.0
    for i in range(nb):
        tgt = req[i]
        cur = tgt if tgt < cur else tgt + (cur - tgt) * rc
        g[i] = cur
    g = uniform_filter1d(g, size=la)
    gs = np.repeat(g, hop)[: x.shape[0]]
    y = x * gs[:, None]
    return np.clip(y, -c * 1.0, c * 1.0), float(20 * np.log10(g.min()))


# ---------------------------------------------------------------- render pipeline
def render_song(song, verbose=True):
    wd = os.path.join(WORK, song.name)
    os.makedirs(os.path.join(wd, "stems"), exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    L = song.length_beats
    copies = 2 if song.loop else 1
    tail_beats = song.tail * song.bpm / 60.0
    end_beat = (L * copies if song.loop else max(n[0] + n[1] for t in song.tracks for n in t.notes)) + tail_beats
    tempo = song_tempo(song)
    jobs = []
    for tr in song.tracks:
        mid = os.path.join(wd, "stems", f"{tr.name}.mid")
        wav = os.path.join(wd, "stems", f"{tr.name}.wav")
        write_midi(mid, track_events(song, tr, copies, end_beat), tempo)
        jobs.append((mid, wav))
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: render_stem(*j), jobs))
    stems = []
    for tr, (mid, wav) in zip(song.tracks, jobs):
        x, sr = sf.read(wav, dtype="float64", always_2d=True)
        assert sr == SR
        stems.append(x)
    n = max(s.shape[0] for s in stems)
    total_n = int(round(beat_to_sec(song, end_beat) * SR))
    n = max(n, total_n)
    dry = np.zeros((n, 2))
    send = np.zeros((n, 2))
    if song.loop:
        Ls = int(round(beat_to_sec(song, L) * SR))
    report = []
    for tr, x in zip(song.tracks, stems):
        x = np.pad(x, ((0, n - x.shape[0]), (0, 0)))
        x = filt(x, tr.hp, tr.lp)
        g = tr.gain
        if tr.lvl is not None:
            ref = x[Ls:2 * Ls] if song.loop else x
            sl = lufs(ref)
            g += (-20.0 + tr.lvl) - sl
        report.append((tr.name, round(g, 1)))
        x = x * 10 ** (g / 20)
        dry += x
        send += x * tr.rev
    if verbose:
        print("   stem gains:", report)
    wet = reverb(send, song.reverb)
    mix = dry + wet
    mix = filt(mix, hp=28, shelf_db=song.shelf, shelf_f=7500)
    if song.loop:
        Ls = int(round(beat_to_sec(song, L) * SR))
        a, b = Ls, 2 * Ls
        meas = mix[a:b]
    else:
        meas = mix[:total_n]
    g = 10 ** ((song.lufs - lufs(meas)) / 20)
    mix = mix * g
    mix, gr = limiter(mix, song.ceiling - 0.3)
    if song.loop:
        seg = mix[a:b].copy()
        N = int(0.02 * SR)
        w = np.linspace(0, 1, N)[:, None]
        seg[-N:] = seg[-N:] * (1 - w) + mix[a - N:a] * w
    else:
        seg = mix[:total_n]
        # 末尾の無音をトリム
        env = np.max(np.abs(seg), axis=1)
        thr = 10 ** (-66 / 20)
        idx = np.nonzero(env > thr)[0]
        end = min(len(seg), idx[-1] + int(0.05 * SR)) if len(idx) else len(seg)
        seg = seg[:end].copy()
        fo = int(min(0.25, len(seg) / SR * 0.1) * SR) if song.fade_out == 0 else int(song.fade_out * SR)
        seg[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
        fi = int(0.002 * SR)
        seg[:fi] *= np.linspace(0, 1, fi)[:, None]
    seg = np.clip(seg, -1, 1)
    sf.write(os.path.join(wd, f"{song.name}.wav"), seg.astype(np.float32), SR, subtype="FLOAT")
    return seg, gr
