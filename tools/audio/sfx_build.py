"""Arcana Digforge - SFX generator.

Usage:
  python tools/audio/sfx_build.py            # build all
  python tools/audio/sfx_build.py dig_hit ui  # build ids containing any of the words

Outputs: assets/audio/sfx/*.wav (44.1kHz/16bit)
Extra list: tools/audio/sfx_manifest.csv and _work/audio/sfx/extra_sfx.csv
Game SFX MCP: set DIGFORGE_SFX_MCP to the local dist/index.js if installed elsewhere.
Every sound is a deterministic function (fixed seeds) -> fully reproducible.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sfx_dsp import *  # noqa: F401,F403
import sfx_dsp as D

OUT = D.ROOT / "assets" / "audio" / "sfx"

# loudness targets (max 100ms K-weighted RMS, dBFS)
L_UI = -25.0        # UI clicks
L_UI2 = -23.0       # UI open/close/error
L_FREQ = -22.0      # high-frequency gameplay (dig, ore, normal attacks, hits)
L_COMBAT = -20.0    # spells, deaths, spawns
L_META = -19.0      # purchase, craft, upgrade, level up
L_SHOW = -16.5      # big moments (boss, gacha SSR/UR, victory, rebirth)

REG = []  # (asset_id, purpose, filename, fn, target, stereo, extra)


def sfx(asset_id, purpose, target, stereo=False, extra=True, fname=None):
    def deco(fn):
        REG.append((asset_id, purpose, fname or f"{asset_id}.wav", fn, target, stereo, extra))
        return fn
    return deco


def var(base, purpose, n, target, stereo=False, main=True, main_extra=False):
    """register base_01..base_n (+ base.wav = copy of _01 when main)."""
    def deco(fn):
        for i in range(1, n + 1):
            REG.append((f"{base}_{i:02d}", f"{purpose}（バリエーション{i}）", f"{base}_{i:02d}.wav",
                        (lambda i=i: fn(i)), target, stereo, True))
        if main:
            REG.append((base, purpose, f"{base}.wav", (lambda: fn(1)), target, stereo, main_extra))
        return fn
    return deco


def M(x):
    """stereo -> mono"""
    return x.mean(axis=1) if x.ndim == 2 else x


# =====================================================================
# MINING
# =====================================================================
def _debris(d, count, lo=1200, hi=6000, t0=0.04, t1=0.3, gain=0.12, dark=False):
    r = rng()
    out = np.zeros(n_of(d))
    for _ in range(count):
        tm = r.uniform(t0, t1)
        g = gain * r.uniform(0.3, 1.0)
        if dark:
            p = noise_burst(0.04, lo * 0.5, hi * 0.6, 0.006) * g
        else:
            f = r.uniform(lo, hi)
            p = (modal([f, f * 1.7, f * 2.9], [0.012, 0.008, 0.005], [1, 0.5, 0.3], 0.04) * 0.6
                 + noise_burst(0.04, lo, hi, 0.004)) * g
        o = n_of(tm)
        k = min(len(p), len(out) - o)
        if k > 0:
            out[o:o + k] += p[:k]
    return out


@var("dig_hit", "ツルハシが土を叩く", 5, L_FREQ)
def dig_hit(v):
    seed(100 + v)
    r = rng()
    d = 0.5
    t = tt(d)
    th = thump(r.uniform(120, 150), r.uniform(55, 72), d, tau=0.055, click=0.05, sweep_t=0.018)
    dirt = noise_burst(d, 120, 900, 0.03 + 0.01 * r.uniform(), "brown") * 2.2
    rate = 2600 * np.exp(-t / 0.035)
    grit = crackle(d, rate, 700, 4500, 0.0015) * 1.4
    crunch = bp(pink(d), 700, 3200) * env_exp(d, 0.018) * 0.9
    tink = lp(metal_hit(r.uniform(1700, 2500), d, bright=0.45, decay=0.05 + 0.03 * r.uniform(), n_modes=5), 6500) * (0.06 + 0.05 * r.uniform())
    deb = _debris(d, r.integers(2, 5), 1500, 5000, 0.05, 0.28, 0.06)
    x = th * 0.9 + dirt + grit + crunch + tink + deb
    x = shelf(lp(x, 9000), 3000, -2, "high")
    return x


def _ore_core(f1, f2, d=0.9, extra_notes=()):
    x = mix(
        (pluck_tone(f1, 0.5, 0.18, 0.35) * 0.5, 0.0),
        (chime(f1, d, 0.22) * 0.55, 0.0),
        (pluck_tone(f2, 0.5, 0.22, 0.35) * 0.5, 0.065),
        (chime(f2, d, 0.3) * 0.6, 0.065),
        *[(chime(f, d, 0.3) * 0.35, 0.13 + 0.06 * i) for i, f in enumerate(extra_notes)],
        length=d)
    pop = noise_burst(0.03, 2000, 7000, 0.003) * 0.25
    x[:len(pop)] += pop
    return x


@var("ore_get", "鉱石獲得", 3, L_FREQ)
def ore_get(v):
    seed(200 + v)
    pairs = {1: (88, 95), 2: (86, 93), 3: (91, 98)}  # E6-B6, D6-A6, G6-D7 (pentatonic)
    a, b = pairs[v]
    x = _ore_core(nf(a), nf(b))
    sp = M(sparkle(0.5, 10, 5000, 9000, 0.04)) * 0.12
    x = mix((x, 0), (sp, 0.08))
    x = M(reverb(lp(x, 10000), wet=0.14, rt=0.6, bright=7000))
    return x


@sfx("ore_get_rare", "高等級鉱石獲得", L_META, stereo=True, extra=False)
def ore_get_rare():
    seed(210)
    notes = [79, 83, 86, 91, 95]  # G5 B5 D6 G6 B6
    parts = []
    for i, m in enumerate(notes):
        pn = -0.5 + i * 0.25
        tone = bell(nf(m), 1.6, 0.6 + 0.1 * i, 0.6) * 0.45 + pad(pluck_tone(nf(m), 0.8, 0.3), 1.6) * 0.35
        parts.append((pan_sig(tone, pn), i * 0.07))
    arp = mix(*parts, length=2.0)
    shimmer = sparkle(1.4, 45, 4000, 12000, 0.06, rise=True, amp_curve=[0.3, 1, 0.6, 0]) * 0.22
    padc = pad_tone([nf(55), nf(62), nf(67), nf(71)], 1.6, 0.05, 1.2, bright=3000) * 0.5
    swell = whoosh(0.4, 1500, 9000, 1.0, 0.8) * 0.3
    x = mix((arp, 0.0), (shimmer, 0.05), (to_stereo(padc), 0.0), (to_stereo(swell), 0.0))
    return reverb(x, wet=0.28, rt=1.6, bright=8000)


# =====================================================================
# GOLEM / FORGE
# =====================================================================
@var("golem_spawn", "ゴーレム生成", 3, L_COMBAT)
def golem_spawn(v):
    seed(300 + v)
    r = rng()
    d = 1.3
    pre = whoosh(0.28, 400, 3500, 1.2, 0.85) * 0.6
    core = fm(sweep(nf(45 + v), nf(57 + v), 0.6), 2.0, 1.5, 0.6, index_env=env_exp(0.6, 0.2)) * env_ad(0.6, 0.05, 3)
    stone = thump(r.uniform(95, 110), 42, 0.8, tau=0.13, click=0.25, sweep_t=0.03) * 1.3
    rock = noise_burst(0.7, 120, 1800, 0.09, "brown") * 2.0
    grind = crackle(0.6, 900 * np.exp(-tt(0.6) / 0.12), 300, 3500, 0.003) * 1.6
    deb = _debris(1.0, 6, 800, 3500, 0.05, 0.45, 0.07, dark=True)
    eyes = chime(nf(84 + [0, 2, 4][v - 1]), 0.9, 0.35) * 0.18 + chime(nf(91 + [0, 2, 4][v - 1]), 0.9, 0.3) * 0.1
    x = mix((pre, 0.0), (core * 0.25, 0.08), (stone, 0.26), (rock, 0.26), (grind, 0.27), (deb, 0.27),
            (eyes, 0.42), length=d)
    x = M(reverb(x, wet=0.12, rt=0.8, bright=5000))
    return x


@sfx("forge_burst", "鍛造炉の炎（フイゴで噴き上がる）", L_COMBAT, stereo=True)
def forge_burst():
    seed(320)
    d = 1.6
    t = tt(d)
    whoomph = svf(brown(d) * 2 + pink(d), sweep(200, 2200, d, k=0.35), 0.9, "lp")
    e = env_points(d, [(0, 0), (0.06, 1.0), (0.35, 0.55), (d, 0)])
    roar = whoomph * e
    flutter = 1 + 0.35 * lp(rng().standard_normal(n_of(d)), 14)  * 3
    roar *= np.clip(flutter, 0.3, 1.8)
    crk = crackle(d, 140 * env_points(d, [(0, 0.2), (0.15, 1), (d, 0.2)]), 1800, 9000, 0.0012) * 0.7
    low = thump(90, 40, 0.6, tau=0.12, click=0.0, sweep_t=0.05) * 0.7
    bellow = whoosh(0.3, 300, 1200, 0.8, 0.7, "pink") * 0.5
    x = mix((to_stereo(bellow, -0.3), 0.0), (to_stereo(roar * 1.3), 0.18), (st_spread(crk), 0.2), (to_stereo(low), 0.18))
    return reverb(x, wet=0.15, rt=1.0, bright=5000)


def _chain_rattle(d, rate=30, f_lo=1800, f_hi=5200, gain=0.25):
    r = rng()
    out = np.zeros(n_of(d))
    tm = 0.0
    while tm < d - 0.05:
        f = r.uniform(f_lo, f_hi)
        p = metal_hit(f, 0.08, bright=0.6, decay=0.02, n_modes=4) * r.uniform(0.3, 1) * gain
        o = n_of(tm)
        k = min(len(p), len(out) - o)
        out[o:o + k] += p[:k]
        tm += r.exponential(1 / rate)
    return out


@sfx("gate_open", "自陣の出撃ゲートが開く", L_COMBAT, stereo=True)
def gate_open():
    seed(330)
    d = 1.7
    grind = svf(brown(d) * 1.5 + pink(d) * 0.5, sweep(250, 700, d), 2.5, "bp")
    grind *= env_points(d, [(0, 0), (0.12, 1), (1.25, 0.8), (1.45, 0), (d, 0)])
    grind *= 1 + 0.4 * np.sin(2 * np.pi * 7 * tt(d))
    chain = _chain_rattle(1.35, 28) * env_points(1.35, [(0, 0.4), (0.2, 1), (1.2, 0.8), (1.35, 0)])
    unlock = metal_hit(620, 0.5, 0.5, 0.15) * 0.4 + pad(thump(140, 60, 0.4, 0.05, 0.3), 0.5) * 0.6
    clunk = thump(110, 45, 0.7, 0.12, 0.4) * 0.9 + metal_hit(380, 0.7, 0.45, 0.25, n_modes=6) * 0.25 \
        + pad(noise_burst(0.5, 200, 2500, 0.05, "brown"), 0.7) * 1.2
    x = mix((to_stereo(unlock), 0.0), (to_stereo(grind * 0.9), 0.08), (st_spread(chain), 0.1),
            (to_stereo(clunk), 1.42), length=d + 0.3)
    return reverb(x, wet=0.18, rt=1.2, bright=5000)


@sfx("gate_close", "自陣の出撃ゲートが閉じる", L_COMBAT, stereo=True)
def gate_close():
    seed(331)
    d = 1.2
    grind = svf(brown(d) * 1.5 + pink(d) * 0.5, sweep(650, 260, d), 2.5, "bp")
    grind *= env_points(d, [(0, 0), (0.08, 1), (0.95, 1), (1.05, 0), (d, 0)])
    chain = _chain_rattle(1.0, 40) * env_points(1.0, [(0, 0.5), (0.1, 1), (0.95, 1), (1.0, 0)])
    slam = thump(95, 38, 1.0, 0.2, 0.5, 0.04) * 1.4 + pad(noise_burst(0.8, 80, 2200, 0.09, "brown"), 1.0) * 2 \
        + metal_hit(290, 1.0, 0.5, 0.35, n_modes=6) * 0.3 + _debris(1.0, 5, 900, 3000, 0.03, 0.3, 0.06, dark=True)
    x = mix((to_stereo(grind * 0.9), 0.0), (st_spread(chain), 0.0), (to_stereo(slam), 1.0))
    return reverb(x, wet=0.2, rt=1.3, bright=4500)


# =====================================================================
# MELEE / PHYSICAL ATTACKS
# =====================================================================
def _swish(d, f0, f1, q=2.0, peak=0.6, g=1.0):
    return whoosh(d, f0, f1, q, peak) * g


@var("attack_melee", "近接攻撃（汎用）", 3, L_FREQ)
def attack_melee(v):
    seed(400 + v)
    r = rng()
    sw = _swish(0.16, r.uniform(500, 700), r.uniform(2500, 3500), 1.6, 0.7, 0.9)
    imp = thump(r.uniform(160, 200), 70, 0.35, tau=0.05, click=0.4, sweep_t=0.012) * 1.0
    slap = noise_burst(0.12, 700, 4000, 0.012) * 1.4
    body = noise_burst(0.25, 150, 1200, 0.035, "brown") * 1.5
    x = mix((sw, 0.0), (imp, 0.13), (slap, 0.13), (body, 0.13))
    return lp(x, 9000)


@var("attack_slash", "斬撃（剣の攻撃：戦士・アサシン）", 3, L_FREQ, main=True, main_extra=True)
def attack_slash(v):
    seed(420 + v)
    r = rng()
    sw = whoosh(0.2, r.uniform(900, 1300), r.uniform(5000, 7000), 2.5, 0.75) * 1.1
    edge = metal_hit(r.uniform(3200, 4200), 0.5, bright=0.6, decay=0.12, ratios=[1, 1.51, 2.27, 3.1]) * 0.08
    cut = noise_burst(0.1, 2500, 9000, 0.015) * 0.9
    thud = thump(170, 80, 0.2, 0.035, 0.2, 0.01) * 0.6
    x = mix((sw, 0.0), (cut, 0.15), (thud, 0.15), (edge, 0.12))
    return shelf(lp(x, 11000), 5000, -2)


@var("attack_punch", "拳の打撃（格闘ゴーレム）", 3, L_FREQ, main=True, main_extra=True)
def attack_punch(v):
    seed(440 + v)
    r = rng()
    sw = whoosh(0.11, 300, 1500, 1.2, 0.8) * 0.7
    body = thump(r.uniform(110, 140), 48, 0.35, tau=0.07, click=0.5, sweep_t=0.015) * 1.4
    slap = noise_burst(0.08, 600, 3500, 0.008, "pink") * 1.8
    rock = crackle(0.2, 2000 * np.exp(-tt(0.2) / 0.03), 500, 3000, 0.002) * 0.9
    x = mix((sw, 0.0), (body, 0.09), (slap, 0.09), (rock, 0.095))
    return lp(x, 8000)


@var("attack_bash", "盾の打撃（タンク）", 3, L_FREQ, main=True, main_extra=True)
def attack_bash(v):
    seed(460 + v)
    r = rng()
    sw = whoosh(0.13, 250, 1100, 1.2, 0.8) * 0.6
    body = thump(r.uniform(95, 115), 45, 0.45, tau=0.09, click=0.4, sweep_t=0.02) * 1.3
    plate = modal([r.uniform(240, 300) * k for k in (1, 1.59, 2.14, 2.65, 3.6, 4.1)],
                  [0.22, 0.15, 0.12, 0.1, 0.07, 0.05], [1, 0.7, 0.5, 0.4, 0.25, 0.2], 0.5, jitter=0.01)
    plate = lp(plate, 4500) * 0.35
    clank = noise_burst(0.1, 900, 5000, 0.01) * 0.8
    x = mix((sw, 0.0), (body, 0.11), (plate, 0.11), (clank, 0.11))
    return lp(x, 9000)


@var("attack_arrow", "矢・投擲（射撃系）", 3, L_FREQ, main=True, main_extra=True)
def attack_arrow(v):
    seed(480 + v)
    r = rng()
    twang = karplus(r.uniform(150, 190), 0.35, 0.993, 0.5) * 0.7
    twang = hp(twang, 120) + pad(thump(220, 120, 0.06, 0.012, 0.3, 0.005), 0.35) * 0.3
    whiz = svf(white(0.32), sweep(r.uniform(4500, 5500), 1800, 0.32), 6, "bp") * env_points(0.32, [(0, 0), (0.05, 1), (0.32, 0)]) * 1.4
    x = mix((twang, 0.0), (whiz, 0.03))
    return lp(x, 11000)


@var("unit_hit", "被弾", 3, L_FREQ)
def unit_hit(v):
    seed(500 + v)
    r = rng()
    body = thump(r.uniform(130, 170), 60, 0.3, tau=0.05, click=0.3, sweep_t=0.012)
    crunch = noise_burst(0.18, 500, 3500, 0.02, "pink") * 1.5
    grit = crackle(0.15, 1800 * np.exp(-tt(0.15) / 0.025), 800, 4000, 0.0015) * 0.8
    ping = lp(metal_hit(r.uniform(900, 1300), 0.3, 0.4, 0.05, n_modes=4), 4000) * 0.05
    x = body * 1.1 + pad(crunch, 0.3) + pad(grit, 0.3) + ping
    return shelf(lp(x, 7500), 2500, -2)


@sfx("unit_die", "撃破（ユニットが崩れて消える）", L_COMBAT, extra=False)
def unit_die():
    seed(520)
    d = 1.2
    hit = thump(120, 45, 0.6, 0.1, 0.4, 0.02) * 1.2
    crumble = crackle(0.9, 1500 * np.exp(-tt(0.9) / 0.25), 400, 3500, 0.003) * 1.4
    rubble = noise_burst(0.8, 100, 1500, 0.15, "brown") * 1.6
    deb = _debris(1.0, 9, 700, 3500, 0.08, 0.6, 0.07)
    poof = whoosh(0.7, 3000, 700, 1.0, 0.15) * 0.4
    soul = (chime(nf(81), 0.8, 0.3) * 0.12 + chime(nf(76), 0.8, 0.3) * 0.08)
    soul = varispeed(soul, sweep(1.0, 0.75, 0.8))
    x = mix((hit, 0), (crumble, 0.02), (rubble, 0.0), (deb, 0.0), (poof, 0.1), (soul, 0.15), length=d)
    return M(reverb(x, wet=0.14, rt=0.9, bright=5000))


@sfx("base_hit", "拠点被弾", L_COMBAT, extra=False)
def base_hit():
    seed(540)
    d = 0.9
    boom = thump(85, 35, 0.8, 0.16, 0.5, 0.03) * 1.4
    wood_ = modal([180, 410, 690, 1130], [0.08, 0.05, 0.035, 0.02], [1, 0.6, 0.4, 0.25], 0.4) * 0.5
    stone = noise_burst(0.6, 100, 2500, 0.07, "brown") * 2.2
    rattle = _chain_rattle(0.35, 40, 1500, 3500, 0.12)
    deb = _debris(0.9, 8, 900, 4000, 0.06, 0.55, 0.07)
    x = mix((boom, 0), (wood_, 0), (stone, 0), (rattle, 0.03), (deb, 0), length=d)
    return M(reverb(x, wet=0.14, rt=1.0, bright=4500))


@sfx("base_destroy", "拠点破壊（大崩落）", L_SHOW, stereo=True, extra=False)
def base_destroy():
    seed(560)
    d = 3.2
    boom = thump(70, 28, 2.0, 0.5, 0.6, 0.06) * 1.6
    blast = svf(brown(2.5) * 2 + white(2.5), sweep(4000, 180, 2.5, k=0.4), 0.8, "lp") * env_exp(2.5, 0.35, 0.002) * 2.0
    rumble = lp(brown(d), 160, 4) * env_points(d, [(0, 0), (0.1, 1), (1.6, 0.6), (d, 0)]) * 2.5
    crumble = crackle(2.6, 900 * env_points(2.6, [(0, 1), (1.0, 0.7), (2.6, 0)]), 300, 3500, 0.004) * 1.6
    deb = mix(*[(st_spread(_debris(2.5, 14, 600, 3500, 0.1, 2.2, 0.08)), 0.05 * i) for i in range(2)])
    wood_ = mix(*[(modal([f, f * 2.3, f * 3.9], [0.07, 0.04, 0.02], [1, 0.5, 0.3], 0.3) * 0.4, t0)
                  for f, t0 in ((210, 0.25), (170, 0.55), (260, 0.9), (150, 1.3))])
    rev = reverse(reverb(noise_burst(0.3, 300, 4000, 0.06), 1.0, 0.6, dry=0)[:n_of(0.5)])[:, 0] * 0.6
    x = mix((to_stereo(rev), 0.0), (to_stereo(boom), 0.48), (to_stereo(blast), 0.48), (to_stereo(rumble), 0.45),
            (st_spread(crumble), 0.6), (deb, 0.6), (st_spread(wood_), 0.6))
    return reverb(x, wet=0.25, rt=2.2, bright=4000)


# =====================================================================
# MAGIC
# =====================================================================
def _circle(d, root, chord, bright=4000, g=1.0, sp_lo=3000, sp_hi=10000, sp_d=25):
    """magic-circle common layer: rising shimmer + soft chord swell (stereo)."""
    padc = pad_tone([nf(root + c) for c in chord], d, attack=d * 0.55, release=d * 0.4, bright=bright) * 0.9
    sh = sparkle(d, sp_d, sp_lo, sp_hi, 0.05, rise=True, amp_curve=[0.2, 0.6, 1, 0.5])
    sw = riser(d, 800, 7000, 3.0) * 0.25
    return (to_stereo(padc) + sh * 0.35 + st_spread(sw)) * g


@sfx("attack_magic", "魔法攻撃（汎用：魔力弾）", L_FREQ, extra=False)
def attack_magic():
    seed(600)
    d = 0.6
    charge = fm(sweep(nf(72), nf(84), 0.12), 1.5, 2.0, 0.12) * env_ad(0.12, 0.08, 1) * 0.3
    bolt = fm(sweep(nf(88), nf(64), 0.35, k=0.5), 2.01, 3.0, 0.35, index_env=env_exp(0.35, 0.1)) * env_exp(0.35, 0.12) * 0.5
    air = whoosh(0.35, 6000, 1500, 2.0, 0.15) * 0.6
    sp = M(sparkle(0.4, 18, 4000, 10000, 0.04)) * 0.25
    x = mix((charge, 0), (bolt, 0.1), (air, 0.1), (sp, 0.1))
    return M(reverb(lp(x, 11000), wet=0.15, rt=0.7, bright=7000))


@sfx("magic_cast_fire", "詠唱・魔法陣展開（炎）", L_COMBAT, stereo=True)
def magic_cast_fire():
    seed(610)
    d = 1.3
    circ = _circle(0.9, 50, [0, 7, 12, 15], 2500, 0.6, 2000, 7000, 15)
    roar = svf(brown(d) * 2 + pink(d), sweep(250, 3000, d, k=0.8), 0.8, "lp") * env_points(d, [(0, 0), (0.8, 0.6), (0.95, 1.0), (d, 0)])
    crk = crackle(d, 250 * np.linspace(0.2, 1, n_of(d)), 1500, 8000, 0.0012) * 0.6
    ign = thump(110, 50, 0.4, 0.08, 0.1) * 0.7 + whoosh(0.4, 400, 2500, 0.9, 0.1) * 0.8
    x = mix((circ, 0.0), (to_stereo(roar * 1.2), 0.0), (st_spread(crk), 0.0), (to_stereo(ign), 0.85))
    return reverb(x, wet=0.2, rt=1.2, bright=5000)


@sfx("magic_cast_ice", "詠唱・魔法陣展開（氷）", L_COMBAT, stereo=True)
def magic_cast_ice():
    seed(620)
    d = 1.3
    circ = _circle(1.0, 62, [0, 5, 12, 14], 4500, 0.5, 4000, 12000, 30)
    hiss = svf(white(d), sweep(3000, 9000, d), 1.5, "bp") * env_points(d, [(0, 0), (0.9, 0.7), (1.05, 0.3), (d, 0)]) * 0.6
    frost = crackle(d, 600 * np.linspace(0.1, 1, n_of(d)), 4000, 12000, 0.0006) * 0.6
    glass = mix(*[(chime(nf(m), 0.9, 0.35) * 0.25, 0.85 + 0.04 * i) for i, m in enumerate([86, 93, 98, 103])])
    x = mix((circ, 0.0), (to_stereo(hiss), 0.0), (st_spread(frost), 0.0), (st_spread(glass), 0.0))
    return reverb(x, wet=0.3, rt=1.6, bright=9000)


@sfx("magic_cast_lightning", "詠唱・魔法陣展開（雷）", L_COMBAT, stereo=True)
def magic_cast_lightning():
    seed(630)
    d = 1.2
    t = tt(d)
    circ = _circle(0.9, 57, [0, 6, 12, 13], 5000, 0.4, 3000, 9000, 12)
    hum = saw(sweep(55, 110, d), d) + 0.5 * square(sweep(110.5, 221, d), d)
    am = np.clip(1 + 1.5 * lp(rng().standard_normal(len(t)), 40) * 5, 0, 2)
    buzz = svf(distort(hum * am, 3), sweep(800, 5000, d), 1.2, "bp") * env_points(d, [(0, 0), (0.85, 0.8), (1.0, 0.2), (d, 0)]) * 0.35
    sparks = crackle(d, 300 * np.linspace(0.2, 1, len(t)) ** 2, 2500, 12000, 0.0008) * 1.2
    zap = noise_burst(0.25, 2000, 12000, 0.04) * 1.2 + distort(saw(sweep(1800, 200, 0.25), 0.25), 4) * env_exp(0.25, 0.05) * 0.15
    x = mix((circ, 0.0), (to_stereo(buzz), 0.0), (st_spread(sparks), 0.0), (to_stereo(zap), 0.88))
    return reverb(x, wet=0.18, rt=1.0, bright=8000)


@sfx("magic_cast_void", "詠唱・魔法陣展開（虚空・闇）", L_COMBAT, stereo=True)
def magic_cast_void():
    seed(640)
    d = 1.4
    drone = lp(supersaw(sweep(nf(33), nf(31), d), d, 7, 0.02), 900) * env_points(d, [(0, 0), (0.7, 1), (1.1, 0.8), (d, 0)]) * 0.5
    sub = sine(sweep(65, 38, d), d) * env_points(d, [(0, 0), (0.9, 1), (d, 0)]) * 0.7
    suck = reverse(reverb(noise_burst(0.5, 400, 3000, 0.08, "pink"), 1, 1.2, dry=0.3)[:n_of(1.0)])
    suck = suck * 0.6
    phase_ = whoosh(d, 3000, 300, 4, 0.75) * 0.4
    dis = (chime(nf(73), 1.0, 0.4) * 0.1 + chime(nf(79), 1.0, 0.4) * 0.08)
    x = mix((to_stereo(drone), 0), (to_stereo(sub), 0), (suck, 0.3), (st_spread(phase_), 0), (st_spread(dis), 0.95))
    return reverb(x, wet=0.3, rt=2.0, bright=3000)


@sfx("magic_cast_holy", "詠唱・魔法陣展開（聖・光）", L_COMBAT, stereo=True)
def magic_cast_holy():
    seed(650)
    d = 1.4
    choir = sum(formant_vox(nf(m), d, "a", voices=4) for m in (60, 64, 67, 72)) * env_points(d, [(0, 0), (0.7, 1), (1.1, 0.8), (d, 0)]) * 0.7
    circ = _circle(1.1, 72, [0, 4, 7, 11], 6000, 0.45, 4000, 11000, 30)
    bells = mix(*[(bell(nf(m), 1.2, 0.8, 0.5) * 0.18, 0.9 + 0.05 * i) for i, m in enumerate([84, 88, 91])])
    x = mix((chorus_st(choir), 0.0), (circ, 0.0), (st_spread(bells), 0.0))
    return reverb(x, wet=0.35, rt=2.0, bright=9000)


@sfx("magic_cast_earth", "詠唱・魔法陣展開（大地）", L_COMBAT, stereo=True)
def magic_cast_earth():
    seed(660)
    d = 1.3
    rumble = lp(brown(d), 200, 4) * env_points(d, [(0, 0), (0.9, 1), (d, 0)]) * 2.2
    grind = svf(brown(d), sweep(200, 900, d), 3, "bp") * env_points(d, [(0, 0), (0.85, 1), (d, 0)]) * 1.5
    grit = crackle(d, 500 * np.linspace(0.1, 1, n_of(d)), 400, 3000, 0.003)
    circ = _circle(0.95, 43, [0, 7, 12], 1500, 0.5, 1500, 5000, 10)
    rise = thump(80, 40, 0.6, 0.12, 0.3, 0.03) * 1.2 + pad(noise_burst(0.5, 100, 2000, 0.06, "brown"), 0.6) * 1.5
    x = mix((to_stereo(rumble + grind), 0), (st_spread(grit), 0), (circ, 0), (to_stereo(rise), 0.9))
    return reverb(x, wet=0.16, rt=1.2, bright=4000)


@sfx("magic_cast_star", "詠唱・魔法陣展開（星・天体）", L_COMBAT, stereo=True)
def magic_cast_star():
    seed(670)
    d = 1.4
    scale = [79, 83, 86, 88, 91, 95, 98, 100]
    tw = mix(*[(pan_sig(chime(nf(m), 0.9, 0.35) * 0.3 + pad(pluck_tone(nf(m), 0.6, 0.2, 0.2), 0.9) * 0.2, -0.7 + 0.2 * i), 0.09 * i)
               for i, m in enumerate(scale)])
    cos = fm(sweep(nf(55), nf(67), d), 3.5, 1.2, d, index_env=np.linspace(0.3, 1.5, n_of(d))) * env_points(d, [(0, 0), (0.6, 0.5), (1.0, 0.7), (d, 0)]) * 0.15
    circ = _circle(1.1, 67, [0, 7, 14, 16], 6000, 0.45, 5000, 13000, 35)
    x = mix((tw, 0), (chorus_st(cos), 0), (circ, 0))
    return reverb(x, wet=0.35, rt=2.2, bright=10000)


@sfx("magic_cast_nature", "詠唱・魔法陣展開（自然・風と緑）", L_COMBAT, stereo=True)
def magic_cast_nature():
    seed(680)
    d = 1.3
    wind = whoosh(d, 400, 1800, 1.5, 0.6) * 0.8 + whoosh(d, 900, 2600, 3, 0.7) * 0.4
    rustle = bp(crackle(d, 900 * env_points(d, [(0, 0.1), (0.8, 1), (d, 0.2)]), 1500, 6000, 0.002), 1500, 6000) * 0.5
    notes = [72, 74, 79, 81, 84, 86]
    woods = mix(*[(pan_sig(wood(nf(m), 0.6, 0.25) * 0.35, -0.5 + 0.2 * i), 0.12 * i) for i, m in enumerate(notes)])
    circ = _circle(1.0, 60, [0, 7, 14], 3000, 0.4, 3000, 8000, 12)
    x = mix((chorus_st(wind), 0), (st_spread(rustle), 0), (woods, 0.15), (circ, 0))
    return reverb(x, wet=0.25, rt=1.5, bright=7000)


# ---- magic hits
@sfx("magic_hit_fire", "魔法着弾（炎：小爆発）", L_COMBAT)
def magic_hit_fire():
    seed(710)
    d = 0.9
    boom = thump(120, 45, 0.6, 0.1, 0.5, 0.02) * 1.2
    blast = svf(brown(0.8) * 2 + white(0.8), sweep(5000, 300, 0.8, k=0.5), 0.8, "lp") * env_exp(0.8, 0.12) * 1.6
    crk = crackle(0.9, 400 * np.exp(-tt(0.9) / 0.3), 1500, 8000, 0.0012) * 0.8
    x = mix((boom, 0), (blast, 0), (crk, 0.02), length=d)
    return M(reverb(x, wet=0.12, rt=0.8, bright=5000))


@sfx("magic_hit_ice", "魔法着弾（氷：砕ける）", L_COMBAT)
def magic_hit_ice():
    seed(720)
    r = rng()
    d = 0.9
    thud = thump(160, 70, 0.3, 0.05, 0.4, 0.01) * 0.8
    shards = np.zeros(n_of(d))
    for _ in range(22):
        tm = r.exponential(0.04)
        if tm > 0.5:
            continue
        p = chime(r.uniform(2500, 8000), 0.4, r.uniform(0.05, 0.18)) * r.uniform(0.1, 0.35)
        o = n_of(tm)
        shards[o:o + len(p)] += p[:len(shards) - o]
    crash = noise_burst(0.4, 2500, 11000, 0.05) * 0.8
    x = mix((thud, 0), (shards, 0), (crash, 0), length=d)
    return M(reverb(x, wet=0.2, rt=1.0, bright=9000))


@sfx("magic_hit_lightning", "魔法着弾（雷：落雷）", L_COMBAT)
def magic_hit_lightning():
    seed(730)
    d = 1.1
    crack = noise_burst(0.15, 1500, 14000, 0.015) * 2.5
    buzz = distort(saw(sweep(140, 60, 0.25), 0.25) * (1 + rng().standard_normal(n_of(0.25)) * 0.8), 3) * env_exp(0.25, 0.06) * 0.25
    buzz = bp(buzz, 300, 6000)
    thunder = lp(brown(1.0), 300, 3) * env_points(1.0, [(0, 0), (0.05, 1), (1.0, 0)]) * 2.4
    thunder *= np.clip(1 + 2 * lp(rng().standard_normal(n_of(1.0)), 18) * 4, 0.2, 2)
    boom = thump(90, 40, 0.5, 0.1, 0.0) * 0.8
    x = mix((crack, 0), (buzz, 0), (thunder, 0.02), (boom, 0.01), length=d)
    return M(reverb(x, wet=0.14, rt=1.0, bright=6000))


@sfx("magic_hit_void", "魔法着弾（虚空：吸い込み爆縮）", L_COMBAT)
def magic_hit_void():
    seed(740)
    d = 1.0
    suck = reverse(M(reverb(noise_burst(0.3, 500, 4000, 0.05, "pink"), 1, 0.6, dry=0.3))[:n_of(0.35)]) * 0.7
    implode = thump(70, 30, 0.8, 0.18, 0.2, 0.08) * 1.5
    dark = lp(supersaw(sweep(nf(40), nf(28), 0.7), 0.7, 5, 0.03), 700) * env_exp(0.7, 0.2) * 0.35
    ring_ = fm(nf(52), 1.41, 2.0, 0.7, index_env=env_exp(0.7, 0.15)) * env_exp(0.7, 0.18) * 0.12
    x = mix((suck, 0), (implode, 0.33), (dark, 0.33), (ring_, 0.33), length=d)
    return M(reverb(x, wet=0.2, rt=1.3, bright=3000))


@sfx("magic_hit_holy", "魔法着弾（聖：光の炸裂）", L_COMBAT)
def magic_hit_holy():
    seed(750)
    d = 1.0
    strike = bell(nf(84), 1.0, 0.5, 0.6) * 0.45 + bell(nf(91), 1.0, 0.4, 0.6) * 0.25
    burst = M(sparkle(0.7, 45, 4000, 12000, 0.05, amp_curve=[1, 0.6, 0.2, 0])) * 0.3
    soft = thump(180, 90, 0.3, 0.05, 0.2) * 0.5 + noise_burst(0.3, 3000, 12000, 0.04) * 0.6
    x = mix((strike, 0), (burst, 0), (soft, 0), length=d)
    return M(reverb(x, wet=0.25, rt=1.3, bright=10000))


@sfx("magic_hit_earth", "魔法着弾（大地：岩の衝突）", L_COMBAT)
def magic_hit_earth():
    seed(760)
    d = 1.0
    boom = thump(90, 36, 0.7, 0.14, 0.5, 0.03) * 1.6
    rock = noise_burst(0.6, 100, 2200, 0.08, "brown") * 2.2
    crk = crackle(0.5, 1800 * np.exp(-tt(0.5) / 0.08), 600, 4000, 0.002) * 1.4
    deb = _debris(1.0, 10, 800, 3800, 0.06, 0.6, 0.08)
    x = mix((boom, 0), (rock, 0), (crk, 0), (deb, 0), length=d)
    return M(reverb(x, wet=0.12, rt=0.9, bright=4500))


@sfx("magic_hit_star", "魔法着弾（星：流星の衝突）", L_COMBAT)
def magic_hit_star():
    seed(770)
    d = 1.1
    fall = whoosh(0.3, 7000, 1500, 2, 0.9) * 0.6
    imp = thump(130, 50, 0.5, 0.1, 0.4) + pad(noise_burst(0.3, 1500, 9000, 0.03), 0.5) * 0.8
    tw = mix(*[(chime(nf(m), 0.8, 0.3) * 0.2, 0.03 * i) for i, m in enumerate([96, 100, 103, 108, 91])])
    sp = M(sparkle(0.8, 30, 5000, 13000, 0.05, amp_curve=[1, 0.5, 0])) * 0.3
    x = mix((fall, 0), (imp, 0.28), (tw, 0.28), (sp, 0.3), length=d)
    return M(reverb(x, wet=0.25, rt=1.4, bright=10000))


@sfx("magic_hit_nature", "魔法着弾（自然：つるの打撃と葉の舞い）", L_COMBAT)
def magic_hit_nature():
    seed(780)
    d = 0.9
    whip = whoosh(0.12, 800, 4000, 2, 0.85) * 0.8
    thwack = modal([300, 720, 1350], [0.05, 0.03, 0.015], [1, 0.5, 0.3], 0.3) * 0.7 + thump(170, 80, 0.3, 0.05, 0.4) * 0.8
    leaves = bp(crackle(0.6, 1500 * np.exp(-tt(0.6) / 0.15), 1500, 6000, 0.003), 1500, 6000) * 0.8
    chimes = wood(nf(84), 0.5, 0.2) * 0.2 + wood(nf(91), 0.5, 0.2) * 0.15
    x = mix((whip, 0), (thwack, 0.1), (leaves, 0.1), (chimes, 0.14), length=d)
    return M(reverb(x, wet=0.15, rt=0.9, bright=7000))


# ---- breath
@sfx("breath_fire", "ブレス（炎）", L_COMBAT, stereo=True)
def breath_fire():
    seed(800)
    d = 1.9
    t = tt(d)
    e = env_points(d, [(0, 0), (0.12, 1), (1.4, 0.85), (d, 0)])
    roar = svf(brown(d) * 2 + pink(d) * 1.2, 900 + 700 * np.sin(2 * np.pi * 0.7 * t) ** 2, 0.7, "lp") * e * 1.6
    flutter = np.clip(1 + 3 * lp(rng().standard_normal(len(t)), 22), 0.4, 1.8)
    roar *= flutter
    growl = lp(saw(sweep(70, 55, d) * (1 + 0.03 * np.sin(2 * np.pi * 9 * t)), d), 400) * e * 0.35
    hiss = bp(white(d), 3000, 9000) * e * 0.25
    crk = crackle(d, 250 * e, 1800, 9000, 0.0012) * 0.7
    x = mix((chorus_st(roar), 0), (to_stereo(growl), 0), (st_spread(hiss), 0), (st_spread(crk), 0))
    return reverb(x, wet=0.18, rt=1.2, bright=5000)


@sfx("breath_ice", "ブレス（氷）", L_COMBAT, stereo=True)
def breath_ice():
    seed(810)
    d = 1.9
    t = tt(d)
    e = env_points(d, [(0, 0), (0.15, 1), (1.4, 0.85), (d, 0)])
    gust = svf(white(d) + pink(d), 2500 + 1500 * np.sin(2 * np.pi * 0.9 * t) ** 2, 1.2, "bp") * e * 1.5
    gust *= np.clip(1 + 2 * lp(rng().standard_normal(len(t)), 15), 0.4, 1.7)
    body = lp(pink(d), 900) * e * 0.8
    frost = crackle(d, 700 * e, 4000, 12000, 0.0006) * 0.6
    sp = sparkle(d, 30, 3000, 11000, 0.06, amp_curve=[0.2, 1, 1, 0.3]) * 0.3
    x = mix((chorus_st(gust), 0), (to_stereo(body), 0), (st_spread(frost), 0), (sp, 0))
    return reverb(x, wet=0.28, rt=1.6, bright=9000)


# ---- heal / buff
@sfx("attack_heal", "回復（ヒーラーの通常回復）", L_FREQ, extra=False)
def attack_heal():
    seed(820)
    notes = [79, 84, 88, 91]  # G5 C6 E6 G6
    arp = mix(*[(pluck_tone(nf(m), 0.7, 0.3, 0.3) * 0.4 + chime(nf(m), 0.7, 0.25) * 0.2, 0.06 * i) for i, m in enumerate(notes)])
    sp = M(sparkle(0.6, 18, 5000, 11000, 0.05, rise=True)) * 0.15
    glow = pad_tone([nf(72), nf(76), nf(79)], 0.7, 0.1, 0.5, bright=3500, shape="tri") * 0.5
    x = mix((arp, 0), (sp, 0.05), (glow, 0))
    return M(reverb(lp(x, 11000), wet=0.22, rt=1.0, bright=8000))


@sfx("heal_cast", "回復魔法の詠唱（大回復・範囲回復）", L_COMBAT, stereo=True)
def heal_cast():
    seed(830)
    d = 1.6
    choir = sum(formant_vox(nf(m), d, "o", voices=4, vib_depth=0.008) for m in (65, 69, 72, 77)) * env_points(d, [(0, 0), (0.5, 1), (1.2, 0.7), (d, 0)]) * 0.6
    harp = mix(*[(pan_sig(pluck_tone(nf(m), 0.9, 0.4, 0.35) * 0.35, -0.6 + 0.15 * i), 0.07 * i)
                 for i, m in enumerate([65, 69, 72, 77, 81, 84, 89, 93])])
    sp = sparkle(1.4, 40, 4000, 12000, 0.06, rise=True, amp_curve=[0.2, 0.8, 1, 0.3]) * 0.3
    bells = st_spread(bell(nf(89), 1.5, 0.8, 0.5) * 0.15 + bell(nf(96), 1.5, 0.6, 0.5) * 0.08)
    x = mix((chorus_st(choir), 0), (harp, 0.05), (sp, 0.1), (bells, 0.7))
    return reverb(x, wet=0.35, rt=2.0, bright=9000)


@sfx("buff_cast", "強化魔法（攻撃力・防御アップ）", L_COMBAT, stereo=True)
def buff_cast():
    seed(840)
    d = 1.2
    rise = supersaw(sweep(nf(48), nf(60), 0.6, k=0.7), 0.6, 5, 0.015)
    rise = svf(rise, sweep(400, 4000, 0.6), 1.5, "lp") * env_points(0.6, [(0, 0), (0.55, 1), (0.6, 0.6)]) * 0.35
    hit = pad_tone([nf(60), nf(67), nf(72), nf(76)], 0.7, 0.005, 0.6, bright=5000) * 1.2
    brass = M(gm(61, [(0, 0.5, 60, 110), (0, 0.5, 67, 110), (0, 0.5, 72, 105)]))[:n_of(0.8)]
    brass = fade(brass, 0, 0.3) * 0.7
    sp = sparkle(0.8, 30, 4000, 11000, 0.05, rise=True) * 0.25
    whsh = riser(0.6, 500, 8000, 2) * 0.35
    x = mix((to_stereo(rise), 0), (st_spread(whsh), 0), (chorus_st(hit), 0.58), (chorus_st(brass), 0.58), (sp, 0.55))
    return reverb(x, wet=0.25, rt=1.4, bright=8000)


# =====================================================================
# ENEMY / BOSS
# =====================================================================
@sfx("enemy_spawn", "敵出現（闇のゲートから現れる）", L_COMBAT, extra=False)
def enemy_spawn():
    seed(900)
    d = 1.0
    pre = reverse(M(reverb(noise_burst(0.25, 300, 2500, 0.05, "pink"), 1, 0.7, dry=0.2))[:n_of(0.45)]) * 0.7
    pop = thump(110, 45, 0.5, 0.1, 0.3, 0.02) * 1.2
    growl = fm(sweep(nf(38), nf(34), 0.6), 0.5, 3.0, 0.6, index_env=env_exp(0.6, 0.2)) * env_exp(0.6, 0.2) * 0.35
    growl = lp(distort(growl, 2), 1500)
    smoke = whoosh(0.6, 2000, 300, 1.2, 0.1) * 0.5
    x = mix((pre, 0), (pop, 0.42), (growl, 0.42), (smoke, 0.42), length=d)
    return M(reverb(x, wet=0.18, rt=1.2, bright=3500))


@sfx("boss_appear", "ボス出現", L_SHOW, stereo=True, extra=False)
def boss_appear():
    seed(910)
    # timpani roll crescendo (0-1.2s) then brass stab + gong + sub
    roll = [(0.06 * i, 0.08, 41, min(127, 40 + i * 4)) for i in range(20)]
    timp = gm(47, roll, stereo=True) * 0.9
    stab_notes = [(0, 1.6, 36, 127), (0, 1.6, 43, 120), (0, 1.6, 48, 120), (0, 1.6, 51, 115), (0, 1.6, 55, 110)]
    brass = gm(61, stab_notes, stereo=True)[:n_of(2.2)]
    tuba = gm(58, [(0, 1.6, 31, 127), (0, 1.6, 43, 120)], stereo=True)[:n_of(2.2)]
    ohit = gm(55, [(0, 0.5, 48, 127), (0, 0.5, 51, 120), (0, 0.5, 55, 120)], stereo=True)[:n_of(1.5)]
    choir = gm(52, [(0, 2.0, 48, 120), (0, 2.0, 51, 115), (0, 2.0, 54, 110), (0, 2.0, 60, 110)], stereo=True)[:n_of(2.6)]
    brass = fade(brass, 0, 0.6)
    tuba = fade(tuba, 0, 0.6)
    choir = fade(choir, 0.05, 0.8)
    gong = metal_hit(55, 3.5, bright=0.85, decay=1.6, ratios=[1, 1.47, 2.09, 2.56, 3.21, 3.9, 4.63, 5.34, 6.1, 7.4], jitter=0.01)
    gong = svf(gong, sweep(600, 6000, 3.5, k=0.3), 0.7, "lp") * 0.35
    sub = thump(60, 30, 2.5, 0.7, 0.3, 0.1) * 1.4
    rise = riser(1.2, 200, 3000, 1.5, "pink") * 0.6
    revc = gm(119, [(0, 1.6, 60, 110)])[:n_of(1.6)] * 0.0  # placeholder (not used)
    hit_t = 1.25
    x = mix((timp, 0.0), (st_spread(rise), 0.05),
            (brass * 1.0, hit_t), (tuba * 0.9, hit_t), (ohit * 0.9, hit_t), (choir * 0.6, hit_t),
            (st_spread(gong), hit_t), (to_stereo(sub), hit_t))
    x = shelf(x, 150, 3, "low")
    return reverb(x, wet=0.28, rt=2.4, bright=5000)


# =====================================================================
# MOLE / REST
# =====================================================================
@sfx("tea_deliver", "差し入れ（お茶を届ける）", L_META, stereo=True, extra=False)
def tea_deliver():
    seed(950)
    cup = modal([2350, 3900, 5600, 7400], [0.18, 0.1, 0.06, 0.04], [1, 0.5, 0.3, 0.15], 0.6) * 0.35
    saucer = modal([1600, 2900, 4300], [0.12, 0.07, 0.04], [1, 0.5, 0.25], 0.5) * 0.25
    # pouring: bubbly filtered noise w/ random resonances
    d = 0.5
    t = tt(d)
    pour = svf(white(d), 900 + 500 * np.abs(lp(rng().standard_normal(len(t)), 30)) * 8, 6, "bp") * env_points(d, [(0, 0), (0.05, 1), (0.4, 0.8), (d, 0)]) * 0.5
    jingle = mix((gm(8, [(0, 0.4, 84, 90)]) * 0.5, 0), (gm(8, [(0, 0.6, 91, 90)]) * 0.5, 0.11))[:n_of(1.0)]
    jingle = fade(jingle, 0, 0.3)
    x = mix((to_stereo(cup, -0.2), 0), (to_stereo(saucer, 0.2), 0.08), (to_stereo(pour, 0.1), 0.18), (st_spread(jingle), 0.55))
    return reverb(x, wet=0.18, rt=1.0, bright=8000)


@sfx("mole_levelup", "モグラ Lvアップ", L_META, stereo=True, extra=False)
def mole_levelup():
    seed(960)
    seq = [72, 76, 79, 84]
    glk = mix(*[(gm(9, [(0, 0.3, m, 100)]) * 0.6, 0.075 * i) for i, m in enumerate(seq)])
    harp = mix(*[(gm(46, [(0, 0.5, m - 12, 100)]) * 0.5, 0.075 * i) for i, m in enumerate(seq)])
    chord_t = 0.32
    chord = gm(61, [(0, 0.6, 60, 105), (0, 0.6, 64, 100), (0, 0.6, 67, 100), (0, 0.6, 72, 105)])[:n_of(1.1)]
    chord = fade(chord, 0, 0.4) * 0.45
    bellc = bell(nf(96), 1.2, 0.7, 0.5) * 0.12
    sp = sparkle(1.0, 30, 4000, 12000, 0.05, rise=True, amp_curve=[0.3, 1, 0.4, 0]) * 0.3
    x = mix((st_spread(glk), 0), (st_spread(harp), 0), (chorus_st(chord), chord_t), (st_spread(bellc), chord_t), (sp, 0.1))
    return reverb(x, wet=0.22, rt=1.3, bright=9000)


@sfx("mine_switch", "採掘所切替", L_UI2, stereo=True, extra=False)
def mine_switch():
    seed(970)
    sw = whoosh(0.35, 400, 2500, 1.2, 0.6) * 0.8
    cart = _chain_rattle(0.3, 35, 1200, 3000, 0.12)
    thud = thump(140, 60, 0.3, 0.06, 0.2) * 0.5 + pad(noise_burst(0.2, 150, 1500, 0.03, "brown"), 0.3) * 0.8
    ch = wood(nf(79), 0.5, 0.2) * 0.25 + wood(nf(86), 0.5, 0.2) * 0.2
    x = mix((chorus_st(sw), 0), (st_spread(cart), 0.05), (to_stereo(thud), 0.3), (st_spread(ch), 0.33))
    return reverb(x, wet=0.12, rt=0.8, bright=7000)


# =====================================================================
# UI
# =====================================================================
@sfx("ui_click", "ボタン", L_UI, extra=False)
def ui_click():
    seed(1000)
    tick = D.mcp_voice("digforge_ui_click", {
        "waveform": "noise",
        "startFreq": 440,
        "attack": 0.0006,
        "sustain": 0,
        "decay": 0.012,
        "highPassFreq": 2500,
        "lowPassFreq": 9000,
        "volume": 0.16,
        "seed": 1000,
    })
    body = wood(nf(84), 0.12, 0.03) * 0.35 + wood(nf(91), 0.12, 0.02) * 0.1
    return mix((tick, 0), (body, 0))


@sfx("ui_open", "画面を開く", L_UI2, stereo=True, extra=False)
def ui_open():
    seed(1010)
    sw = whoosh(0.22, 700, 4500, 1.3, 0.7) * 0.6
    n1 = pluck_tone(nf(79), 0.4, 0.15, 0.3) * 0.3 + chime(nf(79), 0.4, 0.12) * 0.12
    n2 = pluck_tone(nf(86), 0.5, 0.2, 0.3) * 0.3 + chime(nf(86), 0.5, 0.15) * 0.12
    x = mix((chorus_st(sw), 0), (to_stereo(n1, -0.15), 0.08), (to_stereo(n2, 0.15), 0.14))
    return reverb(x, wet=0.12, rt=0.6, bright=8000)


@sfx("ui_close", "画面を閉じる", L_UI2, stereo=True, extra=False)
def ui_close():
    seed(1020)
    sw = whoosh(0.2, 4000, 700, 1.3, 0.35) * 0.55
    n1 = pluck_tone(nf(84), 0.35, 0.12, 0.3) * 0.3 + chime(nf(84), 0.35, 0.1) * 0.1
    n2 = pluck_tone(nf(77), 0.4, 0.15, 0.3) * 0.3 + chime(nf(77), 0.4, 0.12) * 0.1
    x = mix((chorus_st(sw), 0), (to_stereo(n1, 0.15), 0.02), (to_stereo(n2, -0.15), 0.08))
    return reverb(x, wet=0.1, rt=0.5, bright=8000)


@sfx("ui_error", "不可（操作できない）", L_UI2, extra=False)
def ui_error():
    seed(1030)
    def bup(f):
        d = 0.12
        x = lp(square(f, d, 0.35), 1600) * env_ad(d, 0.004, 5) * 0.4 + sine(f, d) * env_ad(d, 0.004, 5) * 0.4
        return x
    x = mix((bup(nf(55)), 0), (bup(nf(54)), 0.12))
    x = mix((x, 0), (noise_burst(0.02, 400, 2000, 0.003) * 0.2, 0))
    return x


# =====================================================================
# SHOP / CRAFT / GROWTH
# =====================================================================
def _coin(f=None, g=1.0):
    r = rng()
    f = f or r.uniform(3200, 4600)
    return modal([f, f * 1.36, f * 2.05, f * 2.64], [0.25, 0.18, 0.1, 0.06], [1, 0.6, 0.4, 0.2], 0.6, jitter=0.01) * g


@sfx("purchase", "購入（コインと決済の鈴）", L_META, stereo=True, extra=False)
def purchase():
    seed(1100)
    r = rng()
    coins = []
    for i in range(6):
        coins.append((pan_sig(_coin(g=0.25 * r.uniform(0.5, 1)), r.uniform(-0.6, 0.6)), 0.03 * i + r.uniform(0, 0.02)))
    coinmix = mix(*coins)
    ching = bell(nf(93), 1.0, 0.45, 0.6) * 0.25 + bell(nf(100), 1.0, 0.35, 0.5) * 0.18
    tok = thump(300, 150, 0.1, 0.02, 0.4) * 0.3
    sp = sparkle(0.6, 20, 5000, 12000, 0.04) * 0.15
    x = mix((coinmix, 0), (to_stereo(tok), 0.22), (st_spread(ching), 0.24), (sp, 0.26))
    return reverb(x, wet=0.15, rt=0.9, bright=9000)


def _anvil(g=1.0, f=None):
    r = rng()
    f = f or r.uniform(980, 1100)
    ring_ = metal_hit(f, 1.2, bright=0.7, decay=0.55, ratios=[1, 2.71, 3.95, 5.4, 6.85, 8.9], jitter=0.005) * 0.4
    hit = pad(noise_burst(0.05, 2000, 9000, 0.004), 0.15) + thump(250, 120, 0.15, 0.025, 0.5) * 0.4
    return mix((ring_, 0), (hit, 0)) * g


@sfx("craft", "製作（金床で鍛える→完成）", L_META, stereo=True, extra=False)
def craft():
    seed(1200)
    h1 = _anvil(0.7)
    h2 = _anvil(0.75)
    h3 = _anvil(1.0, 1050)
    sizzle = bp(white(0.6), 3000, 10000) * env_points(0.6, [(0, 0), (0.03, 1), (0.6, 0)]) * 0.15
    done = mix(*[(chime(nf(m), 1.0, 0.4) * 0.25 + pad(pluck_tone(nf(m), 0.8, 0.3), 1.0) * 0.25, 0.06 * i) for i, m in enumerate([79, 84, 88, 91])])
    sp = sparkle(0.8, 30, 5000, 12000, 0.05) * 0.2
    x = mix((to_stereo(h1, -0.2), 0), (to_stereo(h2, 0.2), 0.22), (to_stereo(h3), 0.46), (st_spread(sizzle), 0.48),
            (st_spread(done), 0.62), (sp, 0.62))
    return reverb(x, wet=0.18, rt=1.2, bright=8000)


@sfx("upgrade", "強化（ツルハシ・装備の強化成功）", L_META, stereo=True, extra=False)
def upgrade():
    seed(1300)
    hit = _anvil(1.0, 1000)
    rise = riser(0.45, 600, 9000, 2.5) * 0.4
    tone = supersaw(sweep(nf(60), nf(72), 0.45, k=0.6), 0.45, 5, 0.01)
    tone = svf(tone, sweep(500, 5000, 0.45), 1.2, "lp") * env_points(0.45, [(0, 0), (0.4, 1), (0.45, 0.5)]) * 0.25
    chord = sum(bell(nf(m), 1.4, 0.7, 0.55) * 0.18 for m in (84, 88, 91, 96))
    padc = pad_tone([nf(60), nf(67), nf(72), nf(76)], 1.0, 0.01, 0.8, bright=5000) * 0.6
    sp = sparkle(1.0, 40, 4000, 12000, 0.05, amp_curve=[1, 0.6, 0.2, 0]) * 0.3
    x = mix((to_stereo(hit), 0), (st_spread(rise), 0.1), (to_stereo(tone), 0.1), (st_spread(chord), 0.55),
            (chorus_st(padc), 0.55), (sp, 0.55))
    return reverb(x, wet=0.22, rt=1.5, bright=9000)


@sfx("equip", "装備変更", L_UI2, stereo=True, extra=False)
def equip():
    seed(1400)
    r = rng()
    clank = metal_hit(r.uniform(700, 800), 0.5, 0.6, 0.12, ratios=[1, 1.8, 2.9, 4.2, 5.5]) * 0.35
    clank2 = metal_hit(1350, 0.4, 0.5, 0.08, ratios=[1, 1.6, 2.4, 3.3]) * 0.2
    leather = pad(noise_burst(0.12, 300, 2500, 0.02, "pink"), 0.15) * 0.9 + thump(160, 80, 0.15, 0.03, 0.2) * 0.4
    sw = whoosh(0.12, 600, 2500, 1.5, 0.8) * 0.4
    x = mix((sw, 0), (leather, 0.1), (clank, 0.1), (clank2, 0.16))
    return reverb(x, wet=0.12, rt=0.6, bright=7000)


@sfx("fusion", "合成（素材が融合して新しい個体に）", L_SHOW, stereo=True, extra=False)
def fusion():
    seed(1500)
    d = 1.4
    t = tt(d)
    # two energies orbiting and converging
    a = fm(sweep(nf(60), nf(72), d, k=1.5), 2, 1.2, d) * (0.5 + 0.5 * np.sin(2 * np.pi * sweep(2, 14, d) * t))
    b = fm(sweep(nf(67), nf(72), d, k=1.5), 2, 1.2, d) * (0.5 + 0.5 * np.cos(2 * np.pi * sweep(2, 14, d) * t))
    e = env_points(d, [(0, 0), (0.3, 0.6), (d, 1)])
    swirl = np.stack([a * 0.7 + b * 0.3, a * 0.3 + b * 0.7], axis=1) * e[:, None] * 0.25
    suck = riser(d, 300, 8000, 3) * 0.5
    sp = sparkle(d, 40, 3000, 11000, 0.04, rise=True, amp_curve=[0.2, 0.6, 1]) * 0.3
    flash_t = d
    boom = thump(80, 35, 1.0, 0.25, 0.5, 0.04) * 1.4
    burst = noise_burst(0.8, 1500, 12000, 0.12) * 0.7
    chord = sum(bell(nf(m), 2.0, 1.0, 0.55) * 0.18 for m in (72, 79, 84, 88, 91))
    padc = pad_tone([nf(48), nf(60), nf(64), nf(67), nf(72)], 1.6, 0.01, 1.3, bright=5000) * 0.9
    choir = gm(52, [(0, 1.4, 60, 110), (0, 1.4, 64, 105), (0, 1.4, 67, 105), (0, 1.4, 72, 105)], stereo=True)[:n_of(1.9)]
    choir = fade(choir, 0, 0.6) * 0.5
    sp2 = sparkle(1.4, 50, 4000, 13000, 0.06, amp_curve=[1, 0.6, 0.2, 0]) * 0.35
    x = mix((swirl, 0), (st_spread(suck), 0), (sp, 0),
            (to_stereo(boom), flash_t), (st_spread(burst), flash_t), (st_spread(chord), flash_t),
            (chorus_st(padc), flash_t), (choir, flash_t), (sp2, flash_t))
    return reverb(x, wet=0.28, rt=2.0, bright=8000)


@sfx("rebirth", "転生（モグラの転生演出）", L_SHOW, stereo=True)
def rebirth():
    seed(1600)
    d1 = 1.6
    chime_swell = bell(nf(72), 1.5, 0.8, 0.6) * 0.5
    noise_swell = pad(noise_burst(0.5, 2000, 10000, 0.1), 1.5) * 0.5
    swell = reverse(reverb(chime_swell + noise_swell, 1.0, 2.0, dry=0.3)[:n_of(d1)])
    riser_ = riser(d1, 200, 8000, 2, "pink") * 0.5
    choir = gm(52, [(0, 2.6, 60, 115), (0, 2.6, 64, 110), (0, 2.6, 67, 110), (0, 2.6, 72, 112), (0, 2.6, 76, 105)], stereo=True)[:n_of(3.2)]
    choir = fade(choir, 0.02, 1.2) * 0.7
    strings = gm(48, [(0, 2.6, 48, 110), (0, 2.6, 55, 105), (0, 2.6, 64, 100)], stereo=True)[:n_of(3.2)]
    strings = fade(strings, 0.02, 1.2) * 0.6
    tub = gm(14, [(0, 2.0, 72, 120), (0, 2.0, 79, 110)], stereo=True)[:n_of(3.0)] * 0.5
    sub = thump(55, 30, 2.0, 0.6, 0.2, 0.1) * 1.2
    sp = sparkle(2.8, 60, 3000, 13000, 0.07, amp_curve=[1, 0.8, 0.5, 0.2, 0]) * 0.35
    asc = mix(*[(pan_sig(chime(nf(m), 1.2, 0.5) * 0.18, -0.6 + 0.12 * i), 0.05 * i)
                for i, m in enumerate([84, 86, 88, 91, 93, 96, 98, 100, 103, 108])])
    x = mix((swell, 0), (st_spread(riser_), 0), (choir, d1), (strings, d1), (tub, d1), (to_stereo(sub), d1),
            (sp, d1), (asc, d1 + 0.05))
    return reverb(x, wet=0.3, rt=2.6, bright=8000)


# =====================================================================
# GACHA
# =====================================================================
@sfx("gacha_roll", "ガチャ回転（ハンドルを回してカプセルが落ちる一連）", L_META, stereo=True, extra=False)
def gacha_roll():
    seed(1700)
    cr1 = gacha_crank_core(0)
    cr2 = gacha_crank_core(1)
    drop = gacha_capsule_drop_core()
    x = mix((cr1, 0), (cr2, 0.42), (drop, 0.9))
    return reverb(x, wet=0.12, rt=0.9, bright=7000)


@sfx("gacha_reveal", "ガチャ結果（汎用の結果表示）", L_META, stereo=True, extra=False)
def gacha_reveal():
    seed(1710)
    return _gacha_open(2)


@sfx("gacha_insert", "ガチャ：コイン投入", L_UI2, stereo=True)
def gacha_insert():
    seed(1720)
    c = _coin(3800, 0.3)
    slide = svf(white(0.25), sweep(3000, 1500, 0.25), 4, "bp") * env_points(0.25, [(0, 0), (0.03, 1), (0.25, 0)]) * 0.35
    drop_ = mix(*[(_coin(r_, g) * 0.6, t0) for r_, g, t0 in ((3300, 0.2, 0.0), (3500, 0.12, 0.07), (3400, 0.06, 0.12))])
    clunk = pad(thump(260, 120, 0.2, 0.03, 0.5), 0.3) * 0.5 + metal_hit(900, 0.3, 0.5, 0.06, n_modes=4) * 0.2
    x = mix((c, 0), (slide, 0.05), (drop_, 0.3), (clunk, 0.48))
    return reverb(to_stereo(x), wet=0.12, rt=0.7, bright=7000)


def gacha_crank_core(v):
    r = rng()
    d = 0.42
    clicks = np.zeros(n_of(d))
    n = 5
    for i in range(n):
        tm = 0.02 + i * (0.07 + 0.004 * i) + r.uniform(-0.004, 0.004)
        f = r.uniform(1800, 2300)
        p = modal([f, f * 1.9, f * 3.1], [0.02, 0.012, 0.006], [1, 0.5, 0.3], 0.06) * 0.4
        p += pad(noise_burst(0.03, 2000, 8000, 0.002), 0.06) * 0.5
        o = n_of(tm)
        clicks[o:o + len(p)] += p[:len(clicks) - o]
    gear = svf(brown(d) + white(d) * 0.3, 700 + v * 80, 3, "bp") * env_points(d, [(0, 0), (0.04, 1), (0.35, 0.8), (d, 0)]) * 0.6
    spring = karplus(r.uniform(90, 110), 0.3, 0.99, 0.3) * 0.1
    thunk = thump(180, 90, 0.15, 0.03, 0.4) * 0.5
    x = mix((clicks, 0), (gear, 0), (spring, 0.3), (thunk, 0.36))
    return to_stereo(x, -0.1 + 0.2 * v)


@var("gacha_crank", "ガチャ：ハンドルを回す（1回転分）", 3, L_UI2, stereo=True, main=False)
def gacha_crank(v):
    seed(1730 + v)
    return reverb(gacha_crank_core(v % 2), wet=0.1, rt=0.6, bright=6000)


def _plastic(f, g=1.0):
    return modal([f, f * 1.62, f * 2.43, f * 3.7], [0.05, 0.03, 0.02, 0.012], [1, 0.6, 0.4, 0.2], 0.2, jitter=0.02) * g


def gacha_capsule_drop_core():
    r = rng()
    parts = []
    tm = 0.0
    gap = 0.2
    g = 0.5
    chute = svf(pink(0.25), sweep(800, 1600, 0.25), 3, "bp") * env_points(0.25, [(0, 0), (0.05, 1), (0.25, 0.3)]) * 0.4
    parts.append((to_stereo(chute), 0))
    tm = 0.22
    for i in range(5):
        f = r.uniform(650, 800)
        hit = _plastic(f, g) + pad(thump(220, 120, 0.08, 0.015, 0.3), 0.2) * g * 0.4
        parts.append((to_stereo(hit, 0.1 * i - 0.2), tm))
        tm += gap
        gap *= 0.6
        g *= 0.55
    roll = svf(pink(0.4), 1200, 2, "bp") * env_points(0.4, [(0, 0.3), (0.3, 0.2), (0.4, 0)]) * 0.12
    parts.append((to_stereo(roll), tm))
    return mix(*parts)


@sfx("gacha_capsule_drop", "ガチャ：カプセルが落ちて転がる", L_UI2, stereo=True)
def gacha_capsule_drop():
    seed(1740)
    return reverb(gacha_capsule_drop_core(), wet=0.12, rt=0.7, bright=7000)


@sfx("gacha_capsule_shake", "ガチャ：カプセルが揺れる（期待の溜め）", L_META, stereo=True)
def gacha_capsule_shake():
    seed(1750)
    r = rng()
    d = 1.6
    rattle = np.zeros((n_of(d), 2))
    tm = 0.0
    k = 0
    while tm < d - 0.1:
        f = r.uniform(900, 1400)
        p = _plastic(f, r.uniform(0.15, 0.35) * (0.5 + 0.5 * tm / d))
        o = n_of(tm)
        sp_ = to_stereo(p, 0.35 if k % 2 else -0.35)
        rattle[o:o + len(sp_)] += sp_[:len(rattle) - o]
        tm += 0.14 * (1 - 0.55 * tm / d) + r.uniform(0, 0.015)
        k += 1
    t = tt(d)
    tens = sine(sweep(nf(60), nf(72), d, k=1.3), d) * 0.5 + sine(sweep(nf(67), nf(79), d, k=1.3), d) * 0.3
    tens *= (0.7 + 0.3 * np.sin(2 * np.pi * sweep(4, 16, d) * t)) * env_points(d, [(0, 0), (0.3, 0.3), (d, 1)]) * 0.25
    rise = riser(d, 300, 7000, 2.5) * 0.5
    sp = sparkle(d, 25, 4000, 11000, 0.04, rise=True, amp_curve=[0, 0.3, 1]) * 0.2
    x = mix((rattle, 0), (chorus_st(tens), 0), (st_spread(rise), 0), (sp, 0))
    return reverb(x, wet=0.15, rt=0.9, bright=8000)


def _gacha_open(level):
    """level 0..4 = N R SR SSR UR"""
    r = rng()
    pop = mix((_plastic(780, 0.6), 0), (noise_burst(0.08, 1500, 9000, 0.01) * 0.6, 0),
              (thump(240, 120, 0.12, 0.02, 0.3) * 0.4, 0))
    parts = [(to_stereo(pop), 0)]
    t0 = 0.08
    if level == 0:
        ch = wood(nf(79), 0.6, 0.2) * 0.3 + chime(nf(84), 0.6, 0.2) * 0.15
        parts.append((st_spread(ch), t0))
        x = mix(*parts)
        return reverb(x, wet=0.12, rt=0.7, bright=7000)
    if level == 1:
        seq = [79, 84, 88]
        arp = mix(*[(chime(nf(m), 0.8, 0.3) * 0.25 + pad(pluck_tone(nf(m), 0.6, 0.25), 0.8) * 0.25, 0.06 * i) for i, m in enumerate(seq)])
        sp = sparkle(0.6, 18, 5000, 11000, 0.04) * 0.15
        parts += [(st_spread(arp), t0), (sp, t0)]
        x = mix(*parts)
        return reverb(x, wet=0.18, rt=1.0, bright=8000)
    if level == 2:
        seq = [72, 76, 79, 84, 88, 91]
        arp = mix(*[(pan_sig(bell(nf(m), 1.2, 0.5, 0.55) * 0.2 + pad(pluck_tone(nf(m), 0.7, 0.3), 1.2) * 0.2, -0.5 + 0.2 * i), 0.05 * i)
                    for i, m in enumerate(seq)])
        whsh = whoosh(0.4, 800, 7000, 1.2, 0.3) * 0.4
        glow = pad_tone([nf(60), nf(64), nf(67), nf(72)], 1.1, 0.05, 0.9, bright=4500) * 0.8
        sp = sparkle(1.0, 35, 4000, 12000, 0.05, amp_curve=[1, 0.6, 0.2, 0]) * 0.25
        parts += [(st_spread(whsh), 0), (arp, t0), (chorus_st(glow), t0), (sp, t0)]
        x = mix(*parts)
        return reverb(x, wet=0.22, rt=1.4, bright=9000)
    # SSR / UR
    big = level == 4
    boom = thump(70 if big else 85, 32, 1.4, 0.35 if big else 0.25, 0.5, 0.05) * 1.3
    burst = noise_burst(1.0, 1200, 13000, 0.2 if big else 0.12) * 0.8
    ohit = gm(55, [(0, 0.6, 60, 127), (0, 0.6, 64, 120), (0, 0.6, 67, 120), (0, 0.6, 72, 125)], stereo=True)[:n_of(1.4)]
    ohit = fade(ohit, 0, 0.5) * 0.8
    brass = gm(61, [(0, 1.3, 48, 120), (0, 1.3, 60, 120), (0, 1.3, 64, 115), (0, 1.3, 67, 115), (0, 1.3, 72, 120)], stereo=True)[:n_of(2.0)]
    brass = fade(brass, 0, 0.7) * 0.7
    choir = gm(52, [(0, 2.0, 60, 115), (0, 2.0, 64, 110), (0, 2.0, 67, 110), (0, 2.0, 72, 115)] + ([(0, 2.0, 79, 105)] if big else []), stereo=True)[:n_of(2.8)]
    choir = fade(choir, 0.02, 1.0) * 0.55
    seq = [72, 76, 79, 84, 88, 91, 96] + ([100, 103, 108] if big else [])
    casc = mix(*[(pan_sig(bell(nf(m), 1.6, 0.8, 0.55) * 0.16, -0.7 + 0.14 * i), 0.045 * i) for i, m in enumerate(seq)])
    sp = sparkle(2.2 if big else 1.6, 70 if big else 45, 3500, 13000, 0.07, amp_curve=[1, 0.8, 0.5, 0.2, 0]) * 0.35
    cym = gm(57, [(0, 1.0, 49, 120)], channel=9, stereo=True)[:n_of(2.5)] * 0.5
    parts += [(to_stereo(boom), t0), (st_spread(burst), t0), (ohit, t0), (brass, t0), (choir, t0 + 0.05),
              (casc, t0 + 0.1), (sp, t0), (cym, t0)]
    if big:
        sub = sine(sweep(45, 30, 2.0), 2.0) * env_exp(2.0, 0.6) * 0.8
        tim = gm(47, [(0, 0.3, 36, 127), (0.25, 0.3, 43, 120), (0.5, 0.6, 36, 127)], stereo=True)[:n_of(2.0)] * 0.7
        shimmerpad = chorus_st(pad_tone([nf(84), nf(88), nf(91), nf(96)], 2.2, 0.3, 1.5, bright=8000)) * 0.4
        parts += [(to_stereo(sub), t0), (tim, t0 + 0.6), (shimmerpad, t0 + 0.2)]
    x = mix(*parts)
    x = shelf(x, 120, 2, "low")
    return reverb(x, wet=0.28, rt=2.4 if big else 1.9, bright=8000)


for _lv, _nm, _tgt, _desc in ((0, "N", L_META, "地味な開封"), (1, "R", L_META, "軽いきらめき"), (2, "SR", -18.0, "金色の和音"),
                              (3, "SSR", L_SHOW, "オーケストラヒット＋合唱"), (4, "UR", -15.5, "最上級：重低音・合唱・鐘の滝")):
    def _mk(lv=_lv):
        seed(1800 + lv)
        return _gacha_open(lv)
    sfx(f"gacha_open_{_nm}", f"ガチャ：カプセル開封（{_nm}・{_desc}）", _tgt, stereo=True)(_mk)


@sfx("gacha_card_flip", "ガチャ：カードをめくる", L_UI2, stereo=True)
def gacha_card_flip():
    seed(1850)
    sw = whoosh(0.16, 1500, 6000, 1.5, 0.6) * 0.7
    snap = noise_burst(0.05, 1500, 8000, 0.006) * 0.9 + thump(400, 200, 0.05, 0.01, 0.3) * 0.2
    flick = noise_burst(0.02, 3000, 10000, 0.002) * 0.4
    x = mix((flick, 0), (sw, 0.01), (snap, 0.15))
    return reverb(chorus_st(x), wet=0.1, rt=0.5, bright=8000)


@sfx("gacha_rainbow", "ガチャ：最高レア確定の虹演出", L_SHOW, stereo=True)
def gacha_rainbow():
    seed(1860)
    d = 2.8
    # rainbow glissando through 3 octaves of a lydian scale
    scale = [0, 2, 4, 6, 7, 9, 11]
    notes = [60 + 12 * o + s for o in range(3) for s in scale] + [96]
    gl = mix(*[(pan_sig(chime(nf(m), 1.3, 0.5) * 0.17 + pad(pluck_tone(nf(m), 0.9, 0.35, 0.35), 1.3) * 0.15,
                        np.sin(i * 0.6) * 0.7), 0.045 * i) for i, m in enumerate(notes)])
    padc = chorus_st(pad_tone([nf(m) for m in (60, 67, 74, 78, 84)], d, 0.6, 1.4, 0.009, bright=7000)) * 0.6
    ss = svf(supersaw(nf(72), d, 7, 0.015), sweep(500, 9000, d, k=0.4), 1.0, "lp") * env_points(d, [(0, 0), (0.8, 0.6), (1.4, 0.4), (d, 0)]) * 0.25
    choir = gm(52, [(0, 2.0, 60, 105), (0, 2.0, 67, 105), (0, 2.0, 74, 100), (0, 2.0, 78, 100)], stereo=True)[:n_of(2.6)]
    choir = fade(choir, 0.3, 1.0) * 0.45
    revc = gm(119, [(0, 2.0, 60, 115)], stereo=True)
    revc = fade(revc[:n_of(1.0)], 0, 0.05) * 0.5
    sp = sparkle(d, 80, 3000, 14000, 0.07, rise=True, amp_curve=[0.2, 0.8, 1, 0.6, 0]) * 0.32
    flash = bell(nf(96), 2.0, 1.0, 0.55) * 0.2 + bell(nf(103), 2.0, 0.8, 0.5) * 0.12
    x = mix((revc, 0), (gl, 0.1), (padc, 0), (chorus_st(ss), 0), (choir, 0.25), (sp, 0), (st_spread(flash), 1.1))
    return reverb(x, wet=0.33, rt=2.6, bright=10000)


# =====================================================================
# VICTORY
# =====================================================================
@sfx("victory_cheer", "勝利の歓声（ファンファーレ＋歓声）", L_SHOW, stereo=True, extra=False)
def victory_cheer():
    seed(1900)
    # fanfare: G C E G ... C (C major)
    tr = [(0.0, 0.12, 67, 115), (0.13, 0.12, 67, 110), (0.26, 0.12, 67, 110), (0.39, 0.5, 72, 125),
          (0.9, 0.2, 70, 110), (1.1, 1.2, 72, 127)]
    trp = gm(56, tr, stereo=True) * 0.6
    low = [(0.39, 0.5, 48, 115), (0.9, 0.2, 46, 105), (1.1, 1.2, 48, 120)]
    bra = gm(61, [(s, d_, n, v) for s, d_, n, v in low] + [(s, d_, n + 7, v - 10) for s, d_, n, v in low]
             + [(s, d_, n + 16, v - 10) for s, d_, n, v in low], stereo=True) * 0.5
    tim = gm(47, [(0.39, 0.3, 36, 120), (0.9, 0.2, 34, 100), (1.1, 0.3, 36, 127)], stereo=True) * 0.6
    cym = gm(57, [(1.1, 1.0, 49, 115)], channel=9, stereo=True) * 0.35
    applause = gm(126, [(0, 2.2, 60, 120)], stereo=True)
    applause = fade(applause[:n_of(2.6)], 0.4, 1.0) * 0.6
    # synthetic crowd "hooray": many voices gliding up
    r = rng()
    crowd = np.zeros((n_of(1.8), 2))
    for k in range(14):
        f0 = r.uniform(170, 330)
        dur = r.uniform(0.9, 1.5)
        v = formant_vox(1.0, dur, r.choice(["a", "e", "o"]), voices=1, vib_depth=0.02) if False else None
        g = sweep(f0, f0 * r.uniform(1.3, 1.6), dur, k=0.4)
        vv = formant_vox(1.0, dur, str(r.choice(["a", "e"])), voices=1, vib_depth=0.0)
        # build with glide: use saw source at glide then formants
        src = saw(g * (1 + 0.02 * np.sin(2 * np.pi * r.uniform(5, 7) * tt(dur))), dur)
        F = [(800, 80), (1150, 90), (2900, 120)] if r.uniform() < 0.5 else [(500, 60), (1700, 80), (2600, 120)]
        vo = sum(svf(src, fc, fc / bw, "bp") * gg for (fc, bw), gg in zip(F, (1, 0.5, 0.25)))
        vo *= env_points(dur, [(0, 0), (0.12, 1), (dur * 0.6, 0.8), (dur, 0)])
        o = n_of(r.uniform(0, 0.25))
        s_ = to_stereo(vo, r.uniform(-0.8, 0.8))
        crowd[o:o + len(s_)] += s_[:len(crowd) - o] * r.uniform(0.5, 1)
    crowd = lp(crowd, 5000) * 0.18
    x = mix((trp, 0), (bra, 0), (tim, 0), (cym, 0), (applause, 1.0), (crowd, 1.15))
    return reverb(x, wet=0.25, rt=2.0, bright=7000)


# =====================================================================
def build(filters=None):
    OUT.mkdir(parents=True, exist_ok=True)
    for asset_id, purpose, fname, fn, target, stereo, extra in REG:
        if filters and not any(f in asset_id for f in filters):
            continue
        x = fn()
        y = finish(x, target, stereo=stereo)
        write_wav(OUT / fname, y)
        print(f"{asset_id:28s} {len(y)/SR:5.2f}s  {'st' if y.ndim == 2 else 'mo'}")
    rows = [
        (f"sfx_{asset_id}", purpose, f"assets/audio/sfx/{fname}")
        for asset_id, purpose, fname, _, _, _, extra in REG
        if extra
    ]
    for manifest in (Path(__file__).with_name("sfx_manifest.csv"), D.WORK / "extra_sfx.csv"):
        manifest.parent.mkdir(parents=True, exist_ok=True)
        with manifest.open("w", newline="", encoding="utf-8-sig") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(["asset_id", "用途", "path"])
            writer.writerows(rows)
    print(f"{len(REG)} registered, {len(rows)} extra")


if __name__ == "__main__":
    build(sys.argv[1:] or None)
