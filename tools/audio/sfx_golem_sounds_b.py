"""Golem skill SFX part B (G28 - G50). See sfx_golem_build.py.

Timings in comments refer to the motion frames of docs/GOLEM_BIBLE.md (30 fps).
"""
from __future__ import annotations

from sfx_golem_lib import *  # noqa: F401,F403
from sfx_golem_lib import _debris, _chain_rattle, S  # noqa: F401  (underscored names are not star-exported)
import sfx_dsp as D

F = 1 / 30


# ------------------------------------------------------------------ G28 Star
@golem_sfx("golem_G28_shooting_star", "G28", 0, "attack_meteor_leap;shooting_star_trail;spawn_falling_star", L_COMBAT,
           note="t=0 が26f。流星化して後列へ急降下する『ヒューン』（右上→左下へパン）、38fに着地のきらめき")
def g28_star():
    seed(3280)
    d = 1.6
    dur = 12 * F + 0.04
    t = tt(dur)
    f = 3400 * (0.32) ** ((t / dur) ** 1.3) * (1 + 0.01 * np.sin(2 * np.pi * 7 * t))
    whistle = sine(f, dur) * 0.22 + svf(white(dur), f, 7, "bp") * 0.5
    streak = svf(pink(dur), f * 0.45, 1.2, "bp") * 0.3
    e = env_points(dur, [(0, 0), (0.05, 0.5), (dur * 0.85, 1), (dur, 0.3)])
    s = (whistle + streak) * e
    pan_ = np.linspace(0.8, -0.6, len(s))
    a = (pan_ + 1) * np.pi / 4
    s_st = np.stack([s * np.cos(a) * 1.414, s * np.sin(a) * 1.414], axis=1)
    trail = sparkle(dur + 0.3, 60, 4000, 13000, 0.05, amp_curve=[0.3, 1, 0.8, 0.2]) * 0.3
    land = S(chime(nf(96), 1.0, 0.4) * 0.12, chime(nf(91), 1.0, 0.4) * 0.1, chime(nf(103), 0.8, 0.3) * 0.06)
    poof = noise_burst(0.3, 2000, 10000, 0.05) * 0.3
    x = mix((s_st, 0), (trail, 0.03), (st_spread(S(land, poof)), dur - 0.02), length=d)
    return reverb(x, wet=0.25, rt=1.6, bright=10000)


# ------------------------------------------------------------------ G30 Dragon
@golem_sfx("golem_G30_young_dragon_roar", "G30", 0, "spawn;death;attack_sky_breath", -18.5,
           note="若竜の咆哮。spawn 32f／death 開始で使用。ジェネシスより高く鋭い")
def g30_roar():
    seed(3300)
    d = 1.8
    pts = [(0, 120), (0.12, 185), (0.45, 200), (0.9, 170), (1.4, 120), (d, 100)]
    vw = [(0, "o"), (0.12, "a"), (0.9, "a"), (1.4, "o"), (d, "o")]
    core = creature(pts, d, vw, scale=0.62, rasp=0.75, sub=0.45, breath=0.35, rasp_rate=60, drive=3.0)
    hi = creature([(t_, f * 2) for t_, f in pts], d, vw, scale=0.85, rasp=0.5, sub=0.2, breath=0.25, rasp_rate=70, drive=2.0) * 0.35
    n = n_of(d)
    air = svf(pink(d) + brown(d), 900 + 500 * np.clip(smooth_noise(n, 5), -1, 1.5), 1.0, "bp") * 0.7
    e = env_points(d, [(0, 0), (0.07, 1), (0.9, 0.8), (1.45, 0.3), (d, 0)])
    voice = (core + hi + air) * e
    sub = sine(sweep(70, 45, d), d) * env_points(d, [(0, 0), (0.08, 1), (1.2, 0.4), (d, 0)]) * 0.5
    crystal = st_spread(S(chime(nf(88), 1.2, 0.5) * 0.05, chime(nf(95), 1.0, 0.4) * 0.03))
    x = mix((chorus_st(voice), 0), (to_stereo(sub), 0), (crystal, 0.1))
    x = shelf(x, 150, 2, "low")
    return reverb(x, wet=0.26, rt=1.8, bright=5000)


@golem_var("golem_G30_wing_flap", 3, "G30", 1, "takeoff;fly_hover;land;wing_gust_dust", -21.5, stereo=True,
           note="力強い羽ばたき（ドンと空気を押す）。takeoff の2打・fly_hover の各打・land に")
def g30_wing(v):
    seed(3305 + v)
    r = rng()
    d = 0.9
    pre = whoosh(0.14, 300, 1200, 1.0, 0.85) * 0.45  # wing raising
    whump = lp(brown(0.4) * 1.2 + pink(0.4) * 0.5, 600) * env_points(0.4, [(0, 0), (0.012, 1), (0.1, 0.4), (0.4, 0)]) * 1.4
    press = thump(r.uniform(70, 85), 38, 0.35, tau=0.08, click=0.05, sweep_t=0.03) * 0.9
    flutter_d = 0.16
    flut = bp(white(flutter_d), 600, 3500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * r.uniform(28, 36) * tt(flutter_d)))) \
        * env_points(flutter_d, [(0, 0), (0.02, 1), (flutter_d, 0)]) * 0.35
    gust = whoosh(0.5, 1500, 400, 1.2, 0.15) * 0.4
    dust = noise_burst(0.4, 300, 2500, 0.08, "pink") * 0.2
    x = mix((to_stereo(pre, 0.2), 0), (to_stereo(whump), 0.12), (to_stereo(press), 0.12), (to_stereo(flut), 0.12),
            (st_spread(gust), 0.15), (st_spread(dust), 0.18), length=d)
    return reverb(x, wet=0.12, rt=0.9, bright=5000)


# ------------------------------------------------------------------ G32 Steel
@golem_var("golem_G32_armor_step", 3, "G32", 0, "walk;spawn", L_STEP, stereo=False,
           note="重装鎧の足音『ガシャン』（walk の接地ごとに交互に）")
def g32_step(v):
    seed(3320 + v)
    r = rng()
    d = 0.6
    thud = thump(r.uniform(85, 100), 42, 0.35, tau=0.07, click=0.15, sweep_t=0.02) * 1.1
    ground = noise_burst(0.2, 120, 1200, 0.03, "brown") * 1.0
    plate = modal([r.uniform(380, 460) * k for k in (1, 1.53, 2.21, 2.9, 3.7)], [0.1, 0.07, 0.05, 0.035, 0.025],
                  [1, 0.6, 0.45, 0.3, 0.2], 0.4, jitter=0.02) * 0.32
    plate2 = modal([r.uniform(700, 820) * k for k in (1, 1.6, 2.5)], [0.06, 0.04, 0.025], [1, 0.5, 0.3], 0.3) * 0.18
    mail = _chain_rattle(0.18, 90, 2200, 5200, 0.12) * env_points(0.18, [(0, 1), (0.18, 0)])
    x = mix((thud, 0), (ground, 0), (plate, 0.006), (plate2, 0.045 + 0.01 * v), (mail, 0.02), length=d)
    return lp(x, 8000)


# ------------------------------------------------------------------ G34 Blood
@golem_var("golem_G34_life_drain", 2, "G34", 0, "attack_crimson_slash;life_drain_stream;lifesteal_heal_glow", L_FREQ,
           stereo=True, note="t=0 が24f。紅いきらめきが剣士へ吸い込まれる『シュワァ』→34fで傷が癒える")
def g34_drain(v):
    seed(3340 + v)
    d = 1.3
    suck_d = 10 * F + 0.05
    src = noise_burst(0.35, 900, 6000, 0.08, "pink") + chime(nf(74 + v), 0.35, 0.15) * 0.3
    swell = reverse(M(reverb(src, wet=1.0, rt=0.9, dry=0.0))[:n_of(suck_d)]) * 0.8
    sw = svf(white(suck_d), sweep(5500, 1300, suck_d), 3.5, "bp") * env_points(suck_d, [(0, 0), (suck_d * 0.85, 1), (suck_d, 0.2)]) * 0.45
    glitter = sparkle(suck_d, 35, 3000, 9000, 0.05, rise=False, amp_curve=[0.2, 0.7, 1]) * 0.25
    notes = [[74, 77, 81], [72, 76, 79]][v - 1]  # minor, elegant
    glow = S(sum(chime(nf(m + 12), 0.9, 0.35) * 0.08 for m in notes), pad_tone([nf(m) for m in notes], 0.8, 0.02, 0.6, bright=3000, shape="tri") * 0.35)
    beat = thump(75, 45, 0.25, 0.06, 0.0, 0.02) * 0.35
    x = mix((to_stereo(swell), 0), (st_spread(sw), 0), (glitter, 0), (chorus_st(glow), suck_d - 0.03), (to_stereo(beat), suck_d - 0.03),
            (to_stereo(beat * 0.6), suck_d + 0.17), length=d)
    return reverb(x, wet=0.2, rt=1.2, bright=7000)


# ------------------------------------------------------------------ G35 Prism
@golem_sfx("golem_G35_sparkle_cheer_synth", "G35", 0, "buff_spotlight;rainbow_spotlight;resist_film_aura", L_COMBAT,
           note="t=0 が24f（ペンライトを空へ）。キラキラしたアイドル風シンセ＋『わぁっ』という歓声風の声和音")
def g35_cheer():
    seed(3350)
    d = 2.0
    step = 0.065
    arp_notes = [84, 88, 91, 96, 91, 95, 98, 103, 98, 100, 103, 108]
    arp = np.zeros((n_of(d), 2))
    for i, m in enumerate(arp_notes):
        s = square(nf(m), 0.25, 0.25) * 0.5 + sine(nf(m) * 2, 0.25) * 0.3
        s = lp(s, 9000) * env_exp(0.25, 0.07)
        place(arp, to_stereo(s * 0.12, np.sin(i * 1.3) * 0.7), i * step)
    # vocal "waa" chord sliding up (formant voices = idol cheer)
    vd = 1.2
    wa = np.zeros(n_of(vd))
    for m in (72, 76, 79, 84):
        f = sweep(nf(m - 2), nf(m), 0.12)
        f = np.concatenate([f, np.full(n_of(vd) - len(f), nf(m))])
        wa += vox(f, vd, [(0, "u"), (0.08, "a"), (vd, "a")], breath=0.05, scale=1.25, tilt=0.4)
    wa *= env_points(vd, [(0, 0), (0.06, 1), (0.6, 0.7), (vd, 0)]) * 0.35
    shine = sparkle(1.6, 70, 5000, 14000, 0.05, rise=True, amp_curve=[0.4, 1, 0.7, 0.2]) * 0.3
    padc = chorus_st(pad_tone([nf(m) for m in (60, 67, 72, 76, 79)], 1.6, 0.05, 1.0, bright=7000)) * 0.35
    sweep_up = riser(0.4, 1000, 9000, 2.5) * 0.3
    chip = D.mcp_voice("golem_G35_chip", {  # game-sfx MCP: bright square power-up arpeggio (idol "kira")
        "waveform": "square", "startFreq": 1046.5, "endFreq": 2093, "attack": 0.002, "sustain": 0.18, "decay": 0.25,
        "dutyCycle": 0.25, "arpeggioMultiplier": 1.5, "arpeggioTime": 0.12, "vibratoDepth": 0.02, "vibratoRate": 9,
        "lowPassFreq": 9000, "volume": 0.5, "seed": 3350})
    x = mix((st_spread(sweep_up), 0), (arp, 0.0), (to_stereo(chip * 0.18, 0.3), 0.2), (chorus_st(wa), 0.25), (padc, 0.25), (shine, 0.1), length=d)
    return reverb(x, wet=0.26, rt=1.6, bright=10000)


# ------------------------------------------------------------------ G36 Forest
@golem_var("golem_G36_watering_can", 2, "G36", 0, "heal_bloom_shower;watering_arc_stream", L_COMBAT, stereo=True,
           note="t=0 が20f。じょうろのハス口から光る水が弧を描いて注ぐ水音（20〜34f）")
def g36_water(v):
    seed(3360 + v)
    d = 1.1
    pour_d = 14 * F + 0.1
    e = env_points(pour_d, [(0, 0), (0.06, 1), (pour_d * 0.75, 0.9), (pour_d, 0)])
    spray = splash_grains(pour_d, 320 * e + 5, 900, 3600, 0.16)
    hiss = bp(white(pour_d), 3000, 9000) * e * 0.1
    stream = svf(white(pour_d), 1600 + 400 * smooth_noise(n_of(pour_d), 15).clip(-1.5, 1.5), 3, "bp") * e * 0.25
    patter = splash_grains(0.4, np.linspace(250, 10, n_of(0.4)), 500, 1800, 0.12)
    glint = M(sparkle(0.6, 14, 5000, 11000, 0.05)) * 0.12
    x = mix((st_spread(spray + hiss), 0), (to_stereo(stream, -0.2), 0), (st_spread(patter), pour_d - 0.18), (st_spread(glint), 0.1), length=d)
    return reverb(x, wet=0.16, rt=0.9, bright=8000)


# ------------------------------------------------------------------ G37 Glacier
@golem_sfx("golem_G37_mammoth_trumpet", "G37", 0, "attack_tusk_upheave;spawn;frost_retaliation", L_COMBAT,
           note="t=0 が31f。マンモスの鳴き声『パオォ』（鼻を上げて鳴らす）＋冷気の残響")
def g37_trumpet():
    seed(3370)
    d = 1.5
    pts = [(0, 300), (0.06, 520), (0.3, 575), (0.65, 520), (1.0, 400), (d, 330)]
    vw = [(0, "a"), (0.4, "a"), (0.9, "o"), (d, "o")]
    n = n_of(d)
    t = np.arange(n) / SR
    f0 = np.interp(t, [p[0] for p in pts], [p[1] for p in pts]) * (1 + 0.018 * np.sin(2 * np.pi * 6.5 * t))
    src = saw(f0 * (1 + 0.006 * smooth_noise(n, 40)), d) + 0.6 * saw(f0 * 1.004, d)
    rasp = np.clip(1 + 0.6 * smooth_noise(n, 85) + 0.35 * np.sin(2 * np.pi * np.cumsum(f0 / 2) / SR), 0, 3)
    src = src * rasp
    trunk = vox(None, d, vw, breath=0.12, scale=1.25, source=src)
    trunk = peak_eq(trunk, 1300, 8, 2.5)  # nasal brassy honk
    trunk = distort(trunk * 2.0, 3.0) * 0.5
    trunk = lp(trunk, 7000)
    e = env_points(d, [(0, 0), (0.025, 1), (0.6, 0.9), (1.05, 0.45), (d, 0)])
    pa = noise_burst(0.04, 300, 3000, 0.008, "pink") * 1.5
    breath = bp(pink(d), 800, 4000) * e * 0.15
    snort_d = 0.2
    snort = svf(pink(snort_d), 600, 1.5, "bp") * env_points(snort_d, [(0, 0), (0.03, 1), (snort_d, 0)]) * 0.5
    frost = sparkle(1.0, 18, 5000, 12000, 0.06, amp_curve=[0.2, 0.8, 0.4]) * 0.15
    x = mix((to_stereo(pa), 0), (chorus_st(trunk * e), 0.01), (st_spread(breath), 0.01), (to_stereo(snort), d - 0.05), (frost, 0.3))
    return reverb(x, wet=0.3, rt=1.8, bright=8000)


# ------------------------------------------------------------------ G38 Phoenix
def _bird_cry(d, f_pts, rough=0.25, bright=1.0):
    n = n_of(d)
    t = np.arange(n) / SR
    f = np.interp(t, [p[0] for p in f_pts], [p[1] for p in f_pts]) * (1 + 0.01 * smooth_noise(n, 25))
    idx = (1.6 + 0.8 * np.clip(smooth_noise(n, 6), -1, 1)) * bright
    y = fm(f, 1.0, idx, d) * 0.6 + fm(f * 2.0, 1.0, idx * 0.5, d) * 0.25
    y *= np.clip(1 + rough * smooth_noise(n, 140), 0, 2)
    y = bp(y, 1200, 9000)
    return y


@golem_sfx("golem_G38_phoenix_cry", "G38", 0, "spawn;rebirth;death_to_ashes;attack_flame_dive", -18.0,
           note="不死鳥の鳴き声『キュィアァー』（鷹のような張りのある高音＋炎の羽ばたき）。rebirth 48f／spawn 開始で使用")
def g38_cry():
    seed(3380)
    d = 2.2
    c1d = 0.95
    cry1 = _bird_cry(c1d, [(0, 1500), (0.06, 2500), (0.35, 2700), (0.7, 2200), (c1d, 1700)], 0.3)
    cry1 *= env_points(c1d, [(0, 0), (0.02, 1), (0.5, 0.85), (c1d, 0)])
    c2d = 0.55
    cry2 = _bird_cry(c2d, [(0, 1900), (0.05, 2800), (0.3, 2500), (c2d, 1900)], 0.35) * env_points(c2d, [(0, 0), (0.02, 1), (c2d, 0)]) * 0.6
    body = vox(sweep(560, 420, c1d), c1d, [(0, "i"), (0.15, "a"), (c1d, "a")], breath=0.1, scale=1.9) * env_points(c1d, [(0, 0), (0.03, 1), (c1d, 0)]) * 0.35
    flap = lp(brown(0.4), 700) * env_points(0.4, [(0, 0), (0.015, 1), (0.4, 0)]) * 1.0
    flame = svf(brown(1.6) * 1.5 + pink(1.6), sweep(500, 2500, 1.6, k=0.4), 0.8, "lp") * env_points(1.6, [(0, 0), (0.1, 1), (1.6, 0)]) * 0.55
    flame *= np.clip(1 + 0.5 * smooth_noise(n_of(1.6), 18), 0.3, 2)
    sp = sparkle(1.6, 30, 3000, 10000, 0.05, amp_curve=[1, 0.6, 0.2]) * 0.18
    x = mix((chorus_st(cry1), 0), (chorus_st(body), 0), (to_stereo(cry2, 0.25), 0.95), (to_stereo(flap), 0.0),
            (chorus_st(flame), 0.02), (sp, 0.05), length=d)
    return reverb(x, wet=0.3, rt=2.2, bright=8000)


# ------------------------------------------------------------------ G39 Luna Sage
@golem_sfx("golem_G39_candle_bell", "G39", 0, "heal_moon_sanctum;candelabra_light_up;moon_sanctum_field", L_COMBAT,
           note="0〜24fでろうそくが1本ずつ灯る澄んだベル×3→30fで杖を床に打つ→36fで結界")
def g39_bell():
    seed(3390)
    d = 3.0
    x = np.zeros((n_of(d), 2))
    notes = [81, 85, 88]  # A, C#, E (bright, moonlit)
    for i, m in enumerate(notes):
        tm = 2 * F + i * 8 * F
        ign = S(whoosh(0.18, 800, 3500, 1.2, 0.3) * 0.25, noise_burst(0.05, 2000, 8000, 0.01) * 0.1)
        b = S(bell(nf(m), 2.2, 1.3, 0.55) * 0.3, chime(nf(m + 12), 1.5, 0.5) * 0.06)
        place(x, to_stereo(ign, -0.4 + 0.4 * i), tm)
        place(x, to_stereo(b, -0.4 + 0.4 * i), tm + 0.04)
    tap = S(wood(nf(57), 0.3, 0.06) * 0.35, thump(200, 100, 0.15, 0.03, 0.4) * 0.3)
    place(x, to_stereo(tap), 30 * F)
    field = pad_tone([nf(57), nf(64), nf(69), nf(73)], 1.6, 0.25, 1.1, bright=3000, shape="tri") * 0.45
    place(x, chorus_st(field), 32 * F)
    place(x, sparkle(1.3, 25, 4000, 11000, 0.07, rise=True, amp_curve=[0.3, 1, 0.5, 0]) * 0.2, 36 * F)
    return reverb(x, wet=0.3, rt=2.2, bright=8000)


# ------------------------------------------------------------------ G42 Eclipse
@golem_sfx("golem_G42_iai_flash", "G42", 0, "attack_eclipse_iai;eclipse_ring_charge;afterimage_vanish;iai_flash_line;defense_ignore_shatter",
           -17.0, note="t=0 が0f。鯉口を切る『チャキ』→無音の溜め（日蝕の気配だけ）→34f 消える→40f 金の一閃→59f 納刀『チン』")
def g42_iai():
    seed(3420)
    d = 3.0
    x = np.zeros((n_of(d), 2))
    # chaki: tsuba / koiguchi click (two metal contacts)
    c1 = S(metal_hit(2900, 0.25, 0.55, 0.035, ratios=[1, 1.53, 2.4, 3.3], n_modes=4) * 0.5, noise_burst(0.015, 3000, 11000, 0.002) * 0.4)
    c2 = metal_hit(4100, 0.3, 0.5, 0.05, ratios=[1, 1.47, 2.2], n_modes=3) * 0.35
    place(x, to_stereo(c1, 0.05), 0)
    place(x, to_stereo(c2, 0.05), 0.028)
    # silent charge: only a near-subliminal eclipse pressure
    hold = 1.25
    press = sine(41, hold, 0) * env_points(hold, [(0, 0), (0.9, 1), (hold, 0)]) * 0.025
    press += lp(brown(hold), 120) * env_points(hold, [(0, 0), (1.0, 1), (hold, 0)]) * 0.035
    place(x, to_stereo(press), 0.05)
    # vanish
    van = whoosh(0.08, 4000, 1200, 2, 0.3) * 0.12
    place(x, st_spread(van), 34 * F)
    # the flash
    t_cut = 40 * F
    cut = noise_burst(0.045, 3000, 15000, 0.008) * 1.0
    shing = metal_hit(3150, 1.6, bright=0.6, decay=0.6, ratios=[1, 1.41, 2.0, 2.76, 3.5], n_modes=5) * 0.18
    gold = S(bell(nf(91), 1.6, 0.9, 0.45) * 0.1, chime(nf(103), 1.0, 0.4) * 0.05)
    boom = thump(90, 32, 1.0, 0.25, 0.3, 0.03) * 1.1
    air = whoosh(0.35, 6000, 800, 1.5, 0.05) * 0.4
    place(x, to_stereo(cut), t_cut)
    place(x, chorus_st(shing, depth=0.001), t_cut)
    place(x, st_spread(gold), t_cut + 0.01)
    place(x, to_stereo(boom), t_cut)
    place(x, st_spread(air), t_cut)
    # defence shell shatters along the cut
    r = rng()
    for _ in range(14):
        tm = t_cut + 0.06 + r.exponential(0.07)
        place(x, to_stereo(glass(r.uniform(2500, 6000), 0.3, r.uniform(0.04, 0.09), 0.6) * r.uniform(0.04, 0.12), r.uniform(-0.8, 0.8)), tm)
    # resheathe "chin"
    chin = S(metal_hit(3600, 0.8, 0.5, 0.25, ratios=[1, 1.5, 2.3], n_modes=3) * 0.18, noise_burst(0.012, 3000, 9000, 0.002) * 0.2)
    place(x, to_stereo(chin, -0.2), 59 * F)
    return reverb(x, wet=0.25, rt=2.2, bright=7000)


# ------------------------------------------------------------------ G43 Titan
@golem_sfx("golem_G43_barrier_hum_loop", "G43", 0, "giant_barrier_dome", L_LOOP, loop=4.0,
           note="4秒シームレスループ。巨大半球バリアの低いうなり（全周波数を0.25Hzの倍数にして位相が途切れない）")
def g43_hum():
    seed(3430)
    d = 4.0 + LOOP_XF + 0.02
    t = tt(d)
    def s(f, ph=0.0):
        return np.sin(2 * np.pi * f * t + ph)
    drone = (s(55.0) * 0.8 + s(55.25, 1.0) * 0.6 + s(82.5, 0.5) * 0.35 + s(110.0, 2.0) * 0.4 + s(110.5, 0.3) * 0.25
             + s(165.0, 1.3) * 0.12 + s(220.25, 0.7) * 0.06)
    drone = distort(drone * 0.5, 1.4)
    breathe = 0.85 + 0.15 * s(0.25)
    shimmer = svf(white(d), 3500 + 800 * s(0.5), 4, "bp") * (0.5 + 0.5 * s(0.75, 1.0)) * 0.05
    ghost = (s(783.75) * 0.5 + s(1175.5, 1.2) * 0.3) * (0.5 + 0.5 * s(0.25, 2.0)) * 0.025
    L_ = drone * breathe + shimmer + ghost
    R_ = drone * breathe + svf(white(d), 3500 + 800 * s(0.5, 1.5), 4, "bp") * (0.5 + 0.5 * s(0.75, 2.5)) * 0.05 + ghost
    return np.stack([L_, R_], axis=1)


# ------------------------------------------------------------------ G44 Chronos
@golem_sfx("golem_G44_tick_accel", "G44", 0, "buff_time_accel;giant_clock_face;time_accel_aura", L_COMBAT,
           note="t=0 が18f（竜頭を回す）。チクタクが加速して歯車の唸りに変わる（24〜44fで時計盤の針が高速回転）")
def g44_ticks():
    seed(3440)
    r = rng()
    d = 2.3
    x = np.zeros((n_of(d), 2))
    for i in range(6):  # crown winding ratchet
        c = modal([4200, 6100], [0.008, 0.005], [1, 0.4], 0.03) * 0.12
        place(x, to_stereo(c, 0.3), i * 0.035)
    tm = 0.3
    k = 0
    interval = 0.24
    end = 1.45
    while tm < end:
        prog = (tm - 0.3) / (end - 0.3)
        f = 3300 if k % 2 == 0 else 2350
        tick = modal([f, f * 1.47, f * 2.3], [0.025, 0.015, 0.008], [1, 0.5, 0.3], 0.08, jitter=0.01) * 0.3
        tick = S(tick, noise_burst(0.012, 2500, 9000, 0.0015) * 0.25)
        place(x, to_stereo(tick * (0.7 + 0.5 * prog), -0.25 if k % 2 else 0.25), tm)
        tm += interval
        interval = max(0.022, interval * 0.84)
        k += 1
    wd = 0.9
    whirr_f = sweep(18, 60, wd)
    gear = svf(white(wd) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(whirr_f) / SR))), sweep(2000, 4500, wd), 3, "bp")
    gear *= env_points(wd, [(0, 0), (0.4, 0.8), (0.75, 1), (wd, 0)]) * 0.4
    place(x, st_spread(gear), 0.9)
    tone = fm(sweep(nf(72), nf(84), 1.2, k=1.5), 2, 0.8, 1.2) * env_points(1.2, [(0, 0), (1.0, 0.7), (1.2, 0)]) * 0.06
    place(x, chorus_st(tone), 0.4)
    arr = mix(*[(pan_sig(chime(nf(m), 1.0, 0.4) * 0.12, -0.5 + 0.25 * i), 0.04 * i) for i, m in enumerate([84, 88, 91, 96, 100])])
    place(x, arr, 22 * F)  # 40f: acceleration granted
    place(x, sparkle(0.8, 30, 4000, 12000, 0.05, amp_curve=[1, 0.5, 0]) * 0.2, 22 * F)
    return reverb(x, wet=0.2, rt=1.4, bright=8000)


@golem_sfx("golem_G44_watch_close", "G44", 1, "buff_time_accel;attack_clockhand_throw", L_FREQ, stereo=False,
           note="40fで懐中時計の蓋を閉じる『カチリ』")
def g44_watch():
    seed(3445)
    d = 0.6
    ka = S(metal_hit(3500, 0.2, 0.5, 0.03, ratios=[1, 1.6, 2.3, 3.1], n_modes=4) * 0.4, noise_burst(0.01, 3000, 11000, 0.0015) * 0.3)
    lid = modal([1300, 2200, 3100], [0.03, 0.02, 0.012], [1, 0.5, 0.3], 0.12) * 0.25
    chiri = metal_hit(5200, 0.3, 0.45, 0.06, ratios=[1, 1.5], n_modes=2) * 0.18
    spring = karplus(1450, 0.2, 0.99, 0.8) * 0.04
    snap = D.mcp_voice("golem_G44_snap", {  # game-sfx MCP: crisp latch transient
        "waveform": "noise", "startFreq": 440, "attack": 0.0004, "sustain": 0, "decay": 0.01,
        "highPassFreq": 3000, "lowPassFreq": 12000, "volume": 0.35, "punch": 0.6, "seed": 3445})
    x = mix((ka, 0), (snap * 0.5, 0), (lid, 0.002), (chiri, 0.038), (snap * 0.25, 0.038), (spring, 0.04), length=d)
    return M(reverb(x, wet=0.12, rt=0.6, bright=9000))


# ------------------------------------------------------------------ G45 Abyss
@golem_sfx("golem_G45_demon_laugh", "G45", 0, "attack_abyss_gate;death;spawn", -18.0,
           note="t=0 が57f。魔王の低い高笑い『フッ…ハハハハハ…ハァーッハッハ』")
def g45_laugh():
    seed(3450)
    d = 3.4
    spec = [(0.0, 0.16, 105, 95, "u", "f", 0.6)]
    t0 = 0.36
    gap = 0.17
    for i in range(5):
        f = 118 - 3 * i
        spec.append((t0, 0.13, f, f * 0.86, "a", "h", 0.85))
        t0 += gap
        gap *= 0.96
    spec.append((t0 + 0.12, 0.62, 132, 96, "a", "h", 1.0))
    spec.append((t0 + 0.9, 0.14, 110, 92, "a", "h", 0.7))
    spec.append((t0 + 1.08, 0.3, 104, 80, "a", "h", 0.6))
    main = syllables(spec, d, scale=0.78, base_breath=0.12, tilt=0.45, jitter=0.01)
    low = syllables([(a, b, c * 0.5, e * 0.5, vw, "", g * 0.8) for a, b, c, e, vw, _, g in spec], d, scale=0.68,
                    base_breath=0.05, tilt=0.3, jitter=0.015)
    v = distort((main + low * 0.8) * 1.6, 1.8)
    v = chorus_st(lp(v, 6000), depth=0.003, rate=0.4)
    drone = lp(supersaw(nf(29), d, 5, 0.02), 400) * env_points(d, [(0, 0), (0.5, 1), (2.6, 0.7), (d, 0)]) * 0.1
    miasma = whoosh(d, 300, 900, 1.2, 0.5) * 0.15
    x = mix((v, 0), (to_stereo(drone), 0), (st_spread(miasma), 0))
    return reverb(x, wet=0.32, rt=2.4, bright=3500)


# ------------------------------------------------------------------ G46 Seraphim
@golem_sfx("golem_G46_heavenly_choir", "G46", 0, "resurrection_aria;resurrection_light_pillar;revive_halo_ring;revived_ally_glow;spawn",
           L_SHOW, note="t=0 が30f（翼を全開）。天上の合唱：36fで光の柱→48f天使の輪→64fで復活の和音が開く")
def g46_choir():
    seed(3460)
    d = 3.6
    t_pillar = 6 * F
    t_ring = 18 * F
    t_rev = 34 * F
    # chord progression: F(add9)/C -> Gsus -> C major (brightest at the revival)
    ch1 = [(0, t_rev, 53, 100), (0, t_rev, 60, 105), (0, t_rev, 65, 105), (0, t_rev, 69, 100), (0, t_rev, 74, 95)]
    ch2 = [(t_rev, 2.4, 48, 115), (t_rev, 2.4, 60, 118), (t_rev, 2.4, 64, 112), (t_rev, 2.4, 67, 112), (t_rev, 2.4, 72, 118), (t_rev, 2.4, 79, 108)]
    choir = gm(52, ch1 + ch2, stereo=True)[:n_of(d + 0.5)]
    choir = fade(choir, 0.15, 1.4) * 0.8
    oohs = gm(53, [(0, t_rev, 77, 90), (t_rev, 2.4, 84, 105)], stereo=True)[:n_of(d + 0.5)]
    oohs = fade(oohs, 0.2, 1.2) * 0.45
    syn = sum(formant_vox(nf(m), 2.4, "a", voices=4, vib_depth=0.01) for m in (60, 64, 67, 72)) * env_points(2.4, [(0, 0), (0.15, 1), (1.6, 0.7), (2.4, 0)]) * 0.35
    soprano = vox(nf(84) * (1 + 0.01 * np.sin(2 * np.pi * 5.5 * tt(2.2))), 2.2, [(0, "a"), (2.2, "a")], breath=0.03, scale=1.25, tilt=0.4)
    soprano *= env_points(2.2, [(0, 0), (0.12, 1), (1.4, 0.7), (2.2, 0)]) * 0.18
    harp = mix(*[(pan_sig(pluck_tone(nf(m), 1.2, 0.5, 0.35) * 0.22, -0.7 + 0.12 * i), 0.045 * i)
                 for i, m in enumerate([60, 64, 67, 72, 76, 79, 84, 88, 91, 96])])
    pillar = riser(t_pillar + 0.3, 500, 9000, 2) * 0.35
    ring = mix(*[(pan_sig(bell(nf(m), 1.8, 1.0, 0.5) * 0.14, -0.4 + 0.4 * i), 0.06 * i) for i, m in enumerate([84, 88, 91])])
    rev_boom = thump(70, 35, 1.2, 0.35, 0.1, 0.05) * 0.6
    sp = sparkle(2.4, 70, 3500, 13000, 0.07, rise=True, amp_curve=[1, 0.8, 0.5, 0.2, 0]) * 0.3
    x = mix((choir, 0), (oohs, 0), (st_spread(pillar), 0), (harp, t_pillar), (ring, t_ring),
            (chorus_st(syn), t_rev), (chorus_st(soprano), t_rev + 0.05), (to_stereo(rev_boom), t_rev), (sp, t_rev), length=d)
    return reverb(x, wet=0.34, rt=2.8, bright=9000)


# ------------------------------------------------------------------ G47 Ragnarok
@golem_sfx("golem_G47_flame_blade_roar", "G47", 0, "attack_twilight_cleave;attack_ragnarok_siege;cleave_flame_arc;ragnarok_flame_blade",
           -18.0, note="大剣が炎をまとう『ゴオォ』。通常斬りの振り下ろし（0〜28f）／奥義で刃が伸びる30〜44fに")
def g47_flame():
    seed(3470)
    d = 2.2
    n = n_of(d)
    e = env_points(d, [(0, 0), (0.1, 0.5), (0.35, 1), (1.1, 0.85), (d, 0)])
    roar = svf(brown(d) * 2.2 + pink(d) * 0.9, 500 + 900 * e, 0.8, "lp") * e * 1.3
    roar *= np.clip(1 + 0.5 * smooth_noise(n, 16), 0.3, 2)
    growl = lp(saw(sweep(52, 44, d) * (1 + 0.04 * smooth_noise(n, 9)), d), 300) * e * 0.35
    swing = whoosh(0.45, 200, 1800, 1.0, 0.75) * 0.8
    ignite = S(noise_burst(0.25, 250, 3000, 0.06, "pink") * 0.5, thump(120, 60, 0.2, 0.05, 0.1, 0.02) * 0.4)  # blade catches fire
    crk = crackle(d, 220 * e + 10, 1800, 9000, 0.0012) * 0.8
    hiss = bp(white(d), 2500, 8000) * e * 0.15
    x = mix((to_stereo(ignite), 0), (to_stereo(swing), 0), (chorus_st(roar), 0.1), (to_stereo(growl), 0.1), (st_spread(crk), 0.1), (st_spread(hiss), 0.1))
    x = shelf(x, 120, 2.5, "low")
    return reverb(x, wet=0.2, rt=1.5, bright=5000)


# ------------------------------------------------------------------ G48 Nebula
@golem_sfx("golem_G48_nebula_call", "G48", 0, "spawn;attack_nebula_mist;nebula_inhale;death", -18.0,
           note="宙竜の残響する鳴き声（クジラのように伸びる声＋星の残響）。spawn 20f／attack 0f で使用")
def g48_call():
    seed(3480)
    d = 2.6
    n = n_of(d)
    t = np.arange(n) / SR
    pts = [(0, 230), (0.35, 360), (0.9, 470), (1.5, 420), (2.1, 300), (d, 260)]
    f0 = np.interp(t, [p[0] for p in pts], [p[1] for p in pts]) * (1 + 0.008 * np.sin(2 * np.pi * 4.5 * t))
    src = glottal(f0, d, jitter=0.003, shimmer=0.04, tilt=0.7)
    call = vox(None, d, [(0, "u"), (0.5, "o"), (1.1, "a"), (1.8, "o"), (d, "u")], breath=0.06, scale=0.9, source=src)
    call *= env_points(d, [(0, 0), (0.18, 1), (1.6, 0.8), (d, 0)])
    over = sine(f0 * 3, d) * env_points(d, [(0, 0), (0.6, 0.6), (1.4, 0.8), (d, 0)]) * 0.06  # glassy overtone
    st = chorus_st(lp(call, 5000) + over, depth=0.006, rate=0.3)
    st = delay(st, 0.31, fb=0.45, wet=0.35, lp_f=3500, taps=5)
    stars = sparkle(3.5, 40, 4000, 13000, 0.08, amp_curve=[0.3, 1, 0.8, 0.5, 0.2]) * 0.22
    nebula = whoosh(3.0, 400, 2500, 1.0, 0.4) * 0.25
    padc = pad_tone([nf(50), nf(57), nf(62), nf(66)], 3.2, 0.8, 1.6, bright=2500) * 0.4
    x = mix((st, 0), (stars, 0.2), (st_spread(nebula), 0), (chorus_st(padc), 0.1))
    return reverb(x, wet=0.38, rt=3.2, bright=6000)


# ------------------------------------------------------------------ G49 Eternal
@golem_sfx("golem_G49_turtle_groan", "G49", 0, "spawn;regen_bloom;death", -19.0,
           note="大亀の低いうなり（岩が軋むような重低音の声）。spawn 36f／regen_bloom で使用")
def g49_groan():
    seed(3490)
    d = 2.6
    pts = [(0, 44), (0.35, 56), (1.2, 52), (2.0, 42), (d, 36)]
    vw = [(0, "u"), (0.4, "o"), (1.6, "o"), (d, "u")]
    v = creature(pts, d, vw, scale=0.4, rasp=0.7, sub=0.3, breath=0.25, rasp_rate=22, drive=2.2)
    v *= env_points(d, [(0, 0), (0.25, 1), (1.6, 0.8), (d, 0)])
    rumble = lp(brown(d), 110, 4) * env_points(d, [(0, 0), (0.3, 1), (2.0, 0.6), (d, 0)]) * 2.2
    creak = svf(brown(d), sweep(260, 190, d), 6, "bp") * env_points(d, [(0, 0), (0.5, 0.6), (1.5, 1), (d, 0)]) * 0.6
    stones = _debris(d, 6, 600, 2500, 0.3, 2.0, 0.05, dark=True)
    sub = sine(sweep(42, 34, d), d) * env_points(d, [(0, 0), (0.3, 1), (d, 0)]) * 0.45
    x = mix((chorus_st(v * 1.1), 0), (to_stereo(rumble + sub), 0), (to_stereo(creak, -0.2), 0), (st_spread(stones), 0))
    x = shelf(x, 120, 3, "low")
    return reverb(x, wet=0.24, rt=2.0, bright=3500)


# ------------------------------------------------------------------ G50 Omega
@golem_sfx("golem_G50_aurora_charge", "G50", 0, "attack_omega_cannon;fin_ring_charge", -19.0,
           note="0〜32f 翼片が円環を組み極光が収束する充填音（36fの発射直前で止まる）")
def g50_charge():
    seed(3500)
    d = 32 * F + 0.05
    n = n_of(d)
    t = np.arange(n) / SR
    whine = sine(sweep(300, 3200, d, k=1.4), d) * 0.12 + sine(sweep(450, 4800, d, k=1.4), d) * 0.05
    body = svf(supersaw(sweep(nf(36), nf(55), d, k=1.3), d, 7, 0.015), sweep(300, 5000, d, k=1.2), 1.2, "lp") * 0.25
    rot = sweep(6, 32, d)  # six fins spinning up
    pulse = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(rot) / SR)
    e = env_points(d, [(0, 0), (0.15, 0.4), (d - 0.06, 1), (d, 0.85)])
    elec = crackle(d, 60 + 900 * (t / d) ** 2, 2500, 12000, 0.0008) * 0.7
    conv = sparkle(d, 50, 3000, 12000, 0.04, rise=True, amp_curve=[0.2, 0.6, 1]) * 0.25
    zap = D.mcp_voice("golem_G50_charge", {  # game-sfx MCP: duty-swept square riser (energy gathering)
        "waveform": "square", "startFreq": 160, "endFreq": 1280, "attack": 0.6, "sustain": 0.4, "decay": 0.05,
        "dutyCycle": 0.15, "dutySweep": 0.3, "vibratoDepth": 0.05, "vibratoRate": 14, "lowPassFreq": 6000,
        "volume": 0.5, "seed": 3500})
    zap = pad(zap, d) * env_points(d, [(0, 0), (0.3, 0.5), (d - 0.06, 1), (d, 0.8)]) * 0.12
    x = mix((chorus_st((whine + body) * pulse * e), 0), (chorus_st(zap), 0), (st_spread(elec), 0), (conv, 0))
    x[-n_of(0.012):] *= np.linspace(1, 0, n_of(0.012))[:, None]  # hard stop before the shot
    return reverb(x, wet=0.16, rt=1.0, bright=8000)


@golem_sfx("golem_G50_aurora_beam", "G50", 1, "attack_omega_cannon;omega_beam;beam_sweep_explosions", L_SHOW,
           note="t=0 が36f。発射の衝撃→太い極光ビームの持続音（〜60f）→48〜60f地面の連続爆発→放熱")
def g50_beam():
    seed(3505)
    r = rng()
    d = 3.0
    bd = 26 * F
    n = n_of(bd)
    t = np.arange(n) / SR
    fire = S(thump(72, 30, 1.4, tau=0.3, click=0.6, sweep_t=0.03) * 1.5, noise_burst(0.5, 800, 12000, 0.05) * 0.8)
    e = env_points(bd, [(0, 0), (0.01, 1), (bd * 0.8, 0.85), (bd, 0)])
    warble = 1 + 0.01 * np.sin(2 * np.pi * 6 * t)
    chord = sum(supersaw(nf(m) * warble, bd, 7, 0.018) for m in (38, 45, 50, 57)) * 0.25
    chord = svf(chord, 2600 + 600 * np.sin(2 * np.pi * 3 * t), 1.0, "lp")
    plasma = bp(white(bd), 900, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 92 * t)) * 0.35
    core = (sine(nf(84) * warble, bd) * 0.08 + sine(nf(91) * warble, bd) * 0.05)
    beam = (chord + plasma + core) * e
    expl = np.zeros((n_of(d), 2))
    for i in range(7):
        tm = 12 * F + i * 0.075 + r.uniform(-0.01, 0.01)
        b = S(thump(r.uniform(90, 120), 40, 0.5, 0.1, 0.4, 0.02) * 0.55, noise_burst(0.35, 200, 6000, 0.05, "pink") * 0.5)
        place(expl, to_stereo(b, 0.7 - 0.2 * i), tm)
    shimmer = sparkle(1.4, 50, 4000, 13000, 0.06, amp_curve=[1, 0.7, 0.3, 0]) * 0.25
    vent = svf(white(1.2), 3200, 0.9, "bp") * env_points(1.2, [(0, 0), (0.1, 0.6), (1.2, 0)]) * 0.3
    x = mix((to_stereo(fire), 0), (chorus_st(beam), 0.005), (expl, 0), (shimmer, 0.05), (st_spread(vent), 25 * F), length=d)
    x = shelf(x, 120, 2.5, "low")
    return reverb(x, wet=0.22, rt=2.0, bright=7000)
