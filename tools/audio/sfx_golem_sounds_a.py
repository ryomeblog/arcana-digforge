"""Golem skill SFX part A (G03 - G27). See sfx_golem_build.py.

Each function is deterministic (fixed seed). Timings in comments refer to the motion frames
of docs/GOLEM_BIBLE.md (30 fps): the sound file starts at the frame noted as 't=0'.
"""
from __future__ import annotations

from sfx_golem_lib import *  # noqa: F401,F403
from sfx_golem_lib import _debris, _chain_rattle, S  # noqa: F401  (underscored names are not star-exported)
import sfx_dsp as D

F = 1 / 30  # one animation frame in seconds


# ------------------------------------------------------------------ G03 Coal
@golem_sfx("golem_G03_coal_roll_loop", "G03", 0, "attack_rollrock;rolling_coal_boulder", L_LOOP_MOVE,
           stereo=False, loop=0.3, note="0.3秒シームレスループ。転がる石炭岩の重い回転（1周2コツン）＋砂利＋火の粉")
def g03_coal_roll():
    seed(3001)
    d = 0.3 + LOOP_XF + 0.02
    rumble = lp(brown(d), 170, 4) * 2.6
    grind = svf(brown(d) * 1.5, 320, 2.2, "bp") * 1.2
    x = rumble + grind
    # faceted boulder: two knocks per 0.3 s turn (periodic so the loop seam is invisible)
    for k in range(4):
        tm = k * 0.15
        knock = thump(95 if k % 2 == 0 else 82, 46, 0.14, tau=0.045, click=0.12, sweep_t=0.012) * (0.9 if k % 2 == 0 else 0.7)
        knock += pad(noise_burst(0.1, 200, 1600, 0.02, "brown"), 0.14) * 1.4
        place(x, knock, tm)
    gravel_rate = 500 + 1500 * np.abs(np.sin(np.pi * tt(d) / 0.15)) ** 6
    x += crackle(d, gravel_rate, 400, 3000, 0.002) * 0.9
    x += crackle(d, 35, 2500, 8000, 0.0012) * 0.35  # ember sparks
    return lp(x, 7000)


# ------------------------------------------------------------------ G04 Iron
def _chain_jangle(d, rate, gain=0.3, lo=1700, hi=4800):
    return _chain_rattle(d, rate, lo, hi, gain)


@golem_sfx("golem_G04_chain_link", "G04", 0, "guard_link;guardian_chain_link", L_COMBAT,
           note="t=0 が guard_link 4f。振り回し→14f 光の鎖が飛ぶ→22f ジャラッと張って接続")
def g04_chain_link():
    seed(3011)
    d = 1.9
    swing = _chain_jangle(0.42, 34, 0.22) * env_points(0.42, [(0, 0.3), (0.2, 1), (0.42, 0.6)])
    swoosh = whoosh(0.4, 300, 1400, 1.2, 0.6) * 0.5
    t_fire = 10 * F
    t_link = 18 * F
    burst = _chain_jangle(0.22, 120, 0.35, 1900, 5200) * env_points(0.22, [(0, 1), (0.22, 0.2)])
    zing = sine(sweep(900, 3800, 0.25, k=0.7), 0.25) * env_points(0.25, [(0, 0), (0.03, 1), (0.25, 0)]) * 0.12
    zing = pad(zing, 0.3) + M(sparkle(0.3, 30, 4000, 10000, 0.04, rise=True)) * 0.15
    # taut "jara-GAKIN": fast rattle into a stretched iron clank + string tension
    taut = _chain_jangle(0.12, 200, 0.4, 2000, 5000)
    clank = S(metal_hit(410, 0.9, bright=0.55, decay=0.32, n_modes=7) * 0.35, thump(150, 70, 0.3, 0.05, 0.4, 0.01) * 0.6)
    strain = karplus(196, 0.9, 0.997, 0.4) * 0.25
    light = chime(nf(83), 1.2, 0.5) * 0.12 + chime(nf(90), 1.2, 0.45) * 0.08
    x = mix((to_stereo(swing, -0.3), 0), (to_stereo(swoosh, -0.2), 0.05),
            (to_stereo(burst, 0.0), t_fire), (to_stereo(zing, 0.3), t_fire),
            (to_stereo(taut, 0.4), t_link - 0.06), (to_stereo(clank, 0.3), t_link), (to_stereo(strain, 0.2), t_link),
            (st_spread(light), t_link + 0.01), length=d)
    return reverb(x, wet=0.16, rt=1.1, bright=6000)


@golem_sfx("golem_G04_chain_absorb", "G04", 0, "absorb_hit;chain_absorb_pulse", L_FREQ, stereo=False,
           note="味方被弾0fで鎖が光りジャラッ→6fで火花がアイアンに到達・身震い")
def g04_chain_absorb():
    seed(3012)
    d = 0.8
    jang = _chain_jangle(0.16, 150, 0.3, 2000, 5200) * env_points(0.16, [(0, 1), (0.16, 0.1)])
    zip_ = svf(white(0.2), sweep(2500, 7000, 0.2), 5, "bp") * env_points(0.2, [(0, 0), (0.15, 1), (0.2, 0)]) * 0.5
    spark = crackle(0.15, 900 * np.exp(-tt(0.15) / 0.04), 2500, 9000, 0.001) * 1.2
    shudder = S(thump(120, 55, 0.35, 0.07, 0.3, 0.015) * 0.9, modal([260, 415, 560], [0.12, 0.08, 0.05], [1, 0.6, 0.4], 0.4) * 0.25)
    ping = chime(nf(86), 0.5, 0.2) * 0.1
    x = mix((jang, 0), (zip_, 0.0), (spark, 6 * F), (ping, 6 * F), (shudder, 6 * F + 0.01), length=d)
    return M(reverb(x, wet=0.12, rt=0.7, bright=6000))


# ------------------------------------------------------------------ G05 Tin
@golem_var("golem_G05_oil_squeeze_drop", 3, "G05", 0, "heal_oilshot;repair_droplet;repair_splash_heal", L_FREQ,
           stereo=False, note="t=0 が20f（胴を押す）。キュッ→22f 雫発射→約32f ポトン")
def g05_oil(v):
    seed(3050 + v)
    r = rng()
    d = 1.0
    # "kyu": tin can body flexing + rubbery squeak
    fs = r.uniform(950, 1150)
    sq_f = np.concatenate([sweep(fs, fs * 1.55, 0.045), sweep(fs * 1.55, fs * 1.35, 0.04)])
    sq = vox(sq_f, len(sq_f) / SR, [(0, "i"), (0.085, "u")], breath=0.02, scale=2.6, tilt=0.2)
    sq *= env_points(len(sq_f) / SR, [(0, 0), (0.008, 1), (0.06, 0.8), (len(sq_f) / SR, 0)])
    tin = modal([fs * 0.9, fs * 2.1, fs * 3.3], [0.05, 0.03, 0.02], [1, 0.5, 0.3], 0.2) * 0.18
    # spout "pyu" as the droplet launches
    pyu = sine(sweep(1400, 2600, 0.06), 0.06) * env_points(0.06, [(0, 0), (0.01, 1), (0.06, 0)]) * 0.12
    # landing "potan": honey-thick drop + small splash + tiny healing glint
    f_drop = [520, 470, 580][v - 1]
    pot = S(droplet(f_drop, 0.3, 2.3, 0.04) * 0.55, droplet(f_drop * 1.9, 0.2, 1.8, 0.02) * 0.15)
    tan = splash_grains(0.18, 70, 900, 2600, 0.12)
    glint = chime(nf([88, 86, 91][v - 1]), 0.6, 0.22) * 0.1 + chime(nf([95, 93, 98][v - 1]), 0.6, 0.18) * 0.05
    t_land = 0.38 + 0.03 * (v - 2)
    x = mix((sq, 0), (tin, 0), (pyu, 2 * F), (pot, t_land), (tan, t_land + 0.03), (glint, t_land + 0.05), length=d)
    return M(reverb(lp(x, 11000), wet=0.14, rt=0.7, bright=8000))


# ------------------------------------------------------------------ G06 Silver
@golem_var("golem_G06_blade_shing", 2, "G06", 0, "first_strike_ready_glint;attack_first_dash", L_FREQ, stereo=False,
           note="初撃予兆。刃に光点が走る『シャキン』（16fごとに繰り返し得る）")
def g06_shing(v):
    seed(3060 + v)
    r = rng()
    d = 0.9
    scrape = svf(white(0.14), sweep(2500, 9000, 0.14, k=0.6), 3.0, "bp") * env_points(0.14, [(0, 0), (0.02, 1), (0.1, 0.7), (0.14, 0)]) * 0.9
    f0 = r.uniform(2650, 2900)
    ring = metal_hit(f0, 0.85, bright=0.55, decay=0.3, ratios=[1, 1.41, 2.03, 2.71, 3.5], n_modes=5) * 0.22
    ring2 = metal_hit(f0 * 1.5, 0.6, bright=0.5, decay=0.18, ratios=[1, 1.62, 2.4], n_modes=3) * 0.1
    star = S(chime(nf(100 + v), 0.6, 0.2) * 0.07, chime(nf(107 + v), 0.5, 0.15) * 0.04)
    x = mix((scrape, 0), (ring, 0.07), (ring2, 0.075), (star, 0.1), length=d)
    x = shelf(lp(x, 12000), 6000, -3)
    return M(reverb(x, wet=0.16, rt=0.8, bright=9000))


# ------------------------------------------------------------------ G07 Gold
def _belly_drum(f0, g=1.0, slap=1.0):
    body = thump(f0 * 1.9, f0, 0.7, tau=0.2, click=0.15, sweep_t=0.02)
    mem = modal([f0 * 1.0, f0 * 1.59, f0 * 2.14, f0 * 2.3, f0 * 2.65], [0.28, 0.16, 0.11, 0.09, 0.07],
                [1, 0.45, 0.3, 0.25, 0.15], 0.7, jitter=0.01) * 0.45
    sk = noise_burst(0.06, 400, 3000, 0.008, "pink") * 0.9 * slap
    return (body + mem + pad(sk, 0.7)) * g


@golem_var("golem_G07_belly_drum", 3, "G07", 0, "attack_drum_shot;sound_ring_projectile", L_FREQ, stereo=False,
           note="t=0 が16f。腹太鼓『ド・ドン』2連打（16f/20f）＋20fで金色の音の輪が飛ぶ")
def g07_drum(v):
    seed(3070 + v)
    f0 = [72, 68, 76][v - 1]
    d = 1.1
    taiko1 = M(gm(116, [(0, 0.35, 45 + v, 96)]))[:n_of(0.6)]
    taiko2 = M(gm(116, [(0, 0.5, 43 + v, 120)]))[:n_of(0.8)]
    h1 = _belly_drum(f0 * 1.08, 0.65, 0.8) + pad(fade(taiko1, 0, 0.2), 0.7) * 0.5
    h2 = _belly_drum(f0, 1.0, 1.0) + pad(fade(taiko2, 0, 0.3), 0.7) * 0.6
    ring = mix((chime(nf(84 + 2 * v), 0.8, 0.3) * 0.12, 0), (chime(nf(91 + 2 * v), 0.8, 0.25) * 0.08, 0.015),
               (whoosh(0.3, 1500, 5000, 2.0, 0.25) * 0.3, 0))
    x = mix((h1, 0), (h2, 4 * F), (ring, 4 * F + 0.01), length=d)
    return M(reverb(lp(x, 10000), wet=0.14, rt=0.9, bright=6000))


@golem_sfx("golem_G07_drumroll", "G07", 1, "buff_drumroll;haste_aura_pulse", L_COMBAT,
           note="t=0 が8f。1.07秒の連打（16/28/40fで金の輪）→最後に大きな2連打")
def g07_drumroll():
    seed(3075)
    r = rng()
    d = 2.3
    x = np.zeros((n_of(d), 2))
    t_end = 32 * F  # 40f relative to 8f
    tm = 0.0
    k = 0
    while tm < t_end - 0.02:
        prog = tm / t_end
        g = 0.35 + 0.55 * prog ** 1.5
        h = thump(r.uniform(150, 175), 82, 0.18, tau=0.05, click=0.1, sweep_t=0.01) * 0.8
        h += modal([88, 140, 189], [0.08, 0.05, 0.035], [1, 0.4, 0.25], 0.18, jitter=0.03) * 0.3
        h += pad(noise_burst(0.04, 600, 4000, 0.006, "pink"), 0.18) * 0.6
        place(x, to_stereo(h * g * r.uniform(0.85, 1.0), -0.35 if k % 2 else 0.35), tm)
        tm += 0.058 - 0.012 * prog + r.uniform(-0.003, 0.003)
        k += 1
    for i, tr in enumerate((8 * F, 20 * F, 32 * F)):
        rg = mix((chime(nf(79 + 4 * i), 1.0, 0.4) * 0.16, 0), (chime(nf(86 + 4 * i), 1.0, 0.35) * 0.1, 0.02),
                 (bell(nf(91 + 4 * i), 1.0, 0.5, 0.5) * 0.07, 0.01))
        place(x, st_spread(S(rg, whoosh(0.5, 800, 4000, 1.5, 0.2) * 0.25)), tr)
    fin = mix((_belly_drum(74, 0.8), 0), (_belly_drum(66, 1.25), 0.13))
    tai = M(gm(116, [(0, 0.3, 45, 110), (0.13, 0.6, 41, 127)]))[:n_of(1.0)]
    place(x, to_stereo(fin + pad(fade(tai, 0, 0.3), len(fin) / SR) * 0.6), t_end)
    sp = sparkle(1.0, 40, 4000, 12000, 0.06, amp_curve=[1, 0.6, 0.2, 0]) * 0.3
    place(x, sp, t_end + 0.13)
    return reverb(x, wet=0.18, rt=1.2, bright=7000)


# ------------------------------------------------------------------ G08 Obsidian
@golem_var("golem_G08_obsidian_ring", 2, "G08", 0, "counter_slash;counter_spike_flash", L_FREQ, stereo=False,
           note="被弾0fで棘が赤く閃く黒曜石のガラス音『キィン』（反撃予兆）")
def g08_glass(v):
    seed(3080 + v)
    d = 1.0
    f0 = [2350, 2620][v - 1]
    zing = sine(sweep(1800, 5200, 0.05), 0.05) * env_points(0.05, [(0, 0), (0.005, 1), (0.05, 0)]) * 0.15
    g1 = glass(f0, 0.95, decay=0.42, bright=0.75) * 0.32
    g2 = glass(f0 * 1.335, 0.7, decay=0.25, bright=0.6) * 0.16
    snap = noise_burst(0.03, 3000, 11000, 0.004) * 0.35
    heat = sine(sweep(110, 70, 0.25), 0.25) * env_exp(0.25, 0.06) * 0.35  # magma thrum under the glass
    x = mix((snap, 0), (zing, 0), (g1, 0.004), (g2, 0.006), (heat, 0), length=d)
    x = lp(x, 12500)
    return M(reverb(x, wet=0.2, rt=1.0, bright=9000))


# ------------------------------------------------------------------ G10 Ruby
@golem_sfx("golem_G10_burn_crackle_loop", "G10", 0, "burning_debuff", L_LOOP, loop=2.0,
           note="2秒シームレスループ。紅い炎がまとわりつく継続燃焼のパチパチ")
def g10_burn():
    seed(3100)
    r = rng()
    d = 2.0 + LOOP_XF + 0.02
    n = n_of(d)
    flut = np.clip(1 + 0.6 * smooth_noise(n, 9), 0.3, 2.0)
    bed = svf(brown(d) * 1.5 + pink(d) * 0.6, 650 + 250 * np.clip(smooth_noise(n, 2), -1.5, 1.5), 0.8, "lp") * flut * 0.9
    hiss = bp(white(d), 2500, 7000) * flut * 0.05
    crk = crackle(d, 28, 1500, 9000, 0.0014) * 1.4
    pops = np.zeros(n)
    tm = 0.03
    while tm < d - 0.05:
        f = r.uniform(900, 2200)
        p = modal([f, f * 1.8, f * 2.9], [0.012, 0.008, 0.005], [1, 0.5, 0.3], 0.05) * 0.5
        p = S(p, noise_burst(0.04, 1200, 7000, 0.004) * 0.6)
        place(pops, p * r.uniform(0.3, 1.0), tm)
        tm += r.exponential(1 / 4.5)
    x = mix((chorus_st(bed), 0), (st_spread(hiss), 0), (st_spread(crk), 0), (to_stereo(pops, r.uniform(-0.3, 0.3)), 0))
    return x


# ------------------------------------------------------------------ G11 Sapphire
@golem_var("golem_G11_urn_pour", 2, "G11", 0, "heal_rain_call;urn_water_spiral", L_COMBAT, stereo=True,
           note="t=0 が18f。水瓶から流れ出る『サァー』→水が螺旋状に上昇し32fで雨雲")
def g11_pour(v):
    seed(3110 + v)
    r = rng()
    d = 1.5
    n = n_of(d)
    e = env_points(d, [(0, 0), (0.08, 1), (0.42, 0.9), (0.6, 0.5), (1.1, 0)])
    fc = 1300 + 600 * np.clip(smooth_noise(n, 12), -1.5, 1.5)
    stream = svf(white(d), fc, 3.5, "bp") * 0.9 + svf(pink(d), fc * 0.5, 2.0, "bp") * 0.6
    saa = bp(white(d), 3200, 9000) * 0.35  # the airy "saa"
    bubbles = splash_grains(d, 45 * e + 2, 500, 1600, 0.18)
    stream = (stream + saa) * e + bubbles * e
    spiral = sparkle(1.0, 32, 2500, 11000, 0.05, rise=True, amp_curve=[0.2, 0.7, 1, 0.4]) * 0.35
    rise = riser(0.45, 600, 4500, 2.5) * 0.4
    up = mix(*[(pan_sig(chime(nf(m), 0.8, 0.3) * 0.1, -0.6 + 0.24 * i), 0.07 * i)
               for i, m in enumerate([76, 79, 83, 86, 88, 91][::1] if v == 1 else [74, 79, 81, 86, 88, 93])])
    x = mix((chorus_st(stream), 0), (spiral, 0.0), (st_spread(rise), 0.0), (up, 0.03), length=d)
    return reverb(lp(x, 11000), wet=0.22, rt=1.3, bright=8000)


# ------------------------------------------------------------------ G12 Emerald
@golem_sfx("golem_G12_barrier_build", "G12", 0, "barrier_raise;barrier_hex_spread;ally_barrier_bubble", L_COMBAT,
           note="t=0 が20f（盾が接地）。24〜40fに六角結晶板が『キンキン』と並び、40fでバリア付与の和音")
def g12_barrier_build():
    seed(3120)
    r = rng()
    d = 2.4
    plant = thump(110, 48, 0.5, 0.09, 0.4, 0.015) * 1.0 + pad(noise_burst(0.3, 150, 2000, 0.04, "brown"), 0.5) * 1.3
    plant += metal_hit(520, 0.5, 0.45, 0.12, n_modes=5) * 0.15
    seq = [76, 78, 81, 83, 85, 88, 90, 93, 95, 97]  # E lydian-pentatonic, rising and spreading
    tinks = np.zeros((n_of(d), 2))
    for i, m in enumerate(seq):
        tm = 4 * F + i * (16 * F / len(seq)) + r.uniform(-0.006, 0.006)
        s = S(glass(nf(m), 0.7, decay=0.22, bright=0.55) * 0.22, noise_burst(0.02, 3000, 10000, 0.003) * 0.12)
        place(tinks, to_stereo(s, (-1) ** i * (0.15 + 0.07 * i)), tm)
    t_set = 20 * F
    chord = sum(bell(nf(m), 1.8, 0.9, 0.5) * 0.12 for m in (76, 83, 88, 92))
    padc = pad_tone([nf(64), nf(71), nf(76), nf(80)], 1.4, 0.04, 1.1, bright=4500, shape="tri") * 0.7
    shimmer = sparkle(1.2, 35, 4000, 12000, 0.06, amp_curve=[1, 0.6, 0.3, 0]) * 0.25
    x = mix((to_stereo(plant), 0), (tinks, 0), (st_spread(chord), t_set), (chorus_st(padc), t_set), (shimmer, t_set), length=d)
    return reverb(x, wet=0.24, rt=1.5, bright=9000)


@golem_sfx("golem_G12_barrier_break", "G12", 1, "barrier_break_shatter", L_COMBAT,
           note="翠玉の六角バリアが割れて六角の破片が散る")
def g12_barrier_break():
    seed(3125)
    r = rng()
    d = 1.3
    crack = S(noise_burst(0.05, 2000, 11000, 0.008) * 0.8, glass(1900, 0.5, 0.15, 0.8) * 0.25)
    body = thump(170, 80, 0.3, 0.05, 0.3, 0.01) * 0.5
    shards = np.zeros((n_of(d), 2))
    for i in range(22):
        tm = 0.02 + r.exponential(0.12)
        if tm > d - 0.3:
            continue
        f = r.uniform(2200, 6500)
        s = glass(f, 0.3, decay=r.uniform(0.04, 0.1), bright=0.6) * r.uniform(0.05, 0.2)
        place(shards, to_stereo(s, r.uniform(-0.9, 0.9)), tm)
    swoosh = whoosh(0.5, 4000, 900, 1.2, 0.1) * 0.35
    fall = chime(nf(88), 0.9, 0.35) * 0.08
    fall = varispeed(fall, sweep(1.0, 0.8, 0.9))
    x = mix((to_stereo(crack), 0), (to_stereo(body), 0), (shards, 0), (st_spread(swoosh), 0.01), (st_spread(fall), 0.08), length=d)
    return reverb(x, wet=0.2, rt=1.1, bright=9000)


# ------------------------------------------------------------------ G13 Mana
@golem_var("golem_G13_rune_spin", 2, "G13", 0, "attack_rune_bolt;rune_ring_converge;float_idle", L_FREQ, stereo=True,
           note="0〜20fで3つのルーン環が加速して重なる『シュンシュン』→20fで一点に収束")
def g13_rune(v):
    seed(3130 + v)
    r = rng()
    d = 1.15
    t_conv = 20 * F
    x = np.zeros((n_of(d), 2))
    tm = 0.0
    k = 0
    while tm < t_conv - 0.02:
        prog = tm / t_conv
        dur = 0.11 - 0.05 * prog
        sw = whoosh(dur, 900 + 1500 * prog, 2600 + 3500 * prog, 2.2, 0.5) * (0.35 + 0.5 * prog)
        place(x, to_stereo(sw, np.sin(k * 2.1) * 0.7), tm)
        tm += 0.13 * (1 - 0.72 * prog) + r.uniform(-0.004, 0.004)
        k += 1
    base = [nf(57 + v), nf(61 + v), nf(64 + v)]
    tone = np.zeros(n_of(t_conv + 0.05))
    for i, f in enumerate(base):
        tgt = nf(69 + v)
        fr = sweep(f, tgt, t_conv + 0.05, k=1.6)
        tone += fm(fr, 2.0, 0.8, t_conv + 0.05) * 0.33
    tone *= env_points(t_conv + 0.05, [(0, 0), (t_conv * 0.8, 0.8), (t_conv + 0.05, 0.3)]) * 0.3
    conv = S(chime(nf(81 + v), 0.6, 0.25) * 0.2, chime(nf(88 + v), 0.6, 0.2) * 0.1, noise_burst(0.08, 2000, 9000, 0.01) * 0.25)
    place(x, chorus_st(tone), 0)
    place(x, st_spread(conv), t_conv)
    return reverb(x, wet=0.2, rt=1.0, bright=8000)


# ------------------------------------------------------------------ G14 Mithril
@golem_var("golem_G14_pierce", 3, "G14", 0, "attack_pierce_thrust;thrust_tip_glint;thrust_pierce_line;armor_pierce_crack",
           L_FREQ, stereo=False, note="t=0 が6f。剣先の光点『キィン』→20fの突きで装甲を貫く『ズッ』")
def g14_pierce(v):
    seed(3140 + v)
    r = rng()
    d = 1.15
    kiin = S(chime(nf(98 + v), 0.7, 0.28) * 0.14, metal_hit(r.uniform(4200, 4600), 0.6, 0.5, 0.2, ratios=[1, 1.41, 2.1], n_modes=3) * 0.07)
    kiin = S(kiin, M(sparkle(0.2, 20, 7000, 12000, 0.03)) * 0.08)
    t_hit = 14 * F
    lunge = whoosh(0.16, 700, 3800, 2.0, 0.85) * 0.6
    zu = thump(r.uniform(210, 240), 85, 0.25, tau=0.04, click=0.25, sweep_t=0.01) * 0.9
    zu = S(zu, noise_burst(0.09, 350, 2200, 0.018, "pink") * 1.3)  # the dull "zu" of the blade going through
    plate = metal_hit(r.uniform(820, 980), 0.35, 0.45, 0.06, n_modes=5) * 0.18
    crack = crackle(0.2, 2400 * np.exp(-tt(0.2) / 0.03), 1500, 7000, 0.0012) * 0.8
    line = sine(sweep(5200, 2400, 0.12), 0.12) * env_exp(0.12, 0.04) * 0.06
    x = mix((kiin, 0), (lunge, t_hit - 0.14), (zu, t_hit), (plate, t_hit + 0.003), (crack, t_hit + 0.01), (line, t_hit), length=d)
    return M(reverb(lp(x, 12000), wet=0.12, rt=0.8, bright=8000))


# ------------------------------------------------------------------ G15 High Mithril
@golem_sfx("golem_G15_dash_wind_loop", "G15", 0, "dash_run;speed_wind_trail", L_LOOP_MOVE, loop=0.8,
           note="0.8秒（dash_run 24f）シームレスループ。高速移動の風切り")
def g15_wind():
    seed(3150)
    d = 0.8 + LOOP_XF + 0.02
    n = n_of(d)
    t = tt(d)
    stride = 0.75 + 0.25 * np.cos(2 * np.pi * t / 0.4)  # two strides per loop -> periodic gust
    fc = 1500 + 500 * np.clip(smooth_noise(n, 3), -1.5, 1.5)
    rush = svf(pink(d) * 1.2 + white(d) * 0.4, fc, 1.2, "bp") * stride
    whistle = svf(white(d), 2600 + 300 * np.cos(2 * np.pi * t / 0.4), 10, "bp") * 0.25 * stride
    low = lp(brown(d), 250) * 0.6 * stride
    x = np.stack([rush * 0.9 + whistle * 0.7 + low, rush * 0.7 + whistle + low * 0.9], axis=1)
    return x


# ------------------------------------------------------------------ G16 Spirit
def _suzu(f0, g=1.0, n_hits=3, spread=0.028):
    """small round spirit bell (suzu): a few rattled strikes of a bright bell."""
    r = rng()
    out = np.zeros(n_of(0.9))
    for k in range(n_hits):
        b = modal([f0, f0 * 1.52, f0 * 2.41, f0 * 3.3], [0.22, 0.12, 0.07, 0.04], [1, 0.5, 0.3, 0.15], 0.9, jitter=0.004)
        place(out, b * (1.0 if k == 0 else r.uniform(0.35, 0.6)), k * spread + r.uniform(0, 0.006))
    return out * g


@golem_var("golem_G16_spirit_bell", 2, "G16", 0, "heal_wisp_release;wisp_heal_projectile;wisp_heal_bloom", L_FREQ,
           stereo=True, note="t=0 が18f（胸の扉が開く）。小精霊が飛び出すチリリンという鈴")
def g16_bell(v):
    seed(3160 + v)
    d = 1.4
    mel = [[88, 93, 91], [86, 91, 95]][v - 1]
    x = np.zeros((n_of(d), 2))
    door = modal([380, 820, 1300], [0.05, 0.03, 0.02], [1, 0.4, 0.2], 0.2) * 0.15  # lantern hatch
    place(x, to_stereo(door, -0.2), 0)
    for i, m in enumerate(mel):
        place(x, to_stereo(_suzu(nf(m), 0.22, 3 if i < 2 else 4), -0.4 + 0.4 * i), 0.08 + 0.11 * i)
    fuwa = whoosh(0.5, 600, 2500, 1.2, 0.4) * 0.25
    place(x, st_spread(fuwa), 0.15)
    pyon = D.mcp_voice(f"golem_G16_pyon_{v}", {  # game-sfx MCP: soft sine hop as the wisp pops out
        "waveform": "sine", "startFreq": [620, 700][v - 1], "endFreq": [1250, 1400][v - 1], "attack": 0.004,
        "sustain": 0.03, "decay": 0.12, "vibratoDepth": 0.04, "vibratoRate": 18, "volume": 0.4, "seed": 3160 + v})
    place(x, to_stereo(pyon * 0.12, -0.1), 0.05)
    place(x, sparkle(0.8, 25, 5000, 12000, 0.05, amp_curve=[0.6, 1, 0.3]) * 0.2, 0.1)
    return reverb(x, wet=0.22, rt=1.2, bright=9000)


@golem_sfx("golem_G16_spirit_bell_amplified", "G16", 0, "heal_wisp_release_amplified;wisp_amplified_bloom", L_COMBAT,
           note="増幅版：t=0 が22f。3匹の精霊が鈴を鳴らして飛び、42fで大輪の光の花")
def g16_bell_amp():
    seed(3165)
    d = 2.4
    x = np.zeros((n_of(d), 2))
    flare = riser(0.3, 800, 6000, 2) * 0.4
    door = modal([360, 780, 1250], [0.07, 0.04, 0.025], [1, 0.45, 0.2], 0.25) * 0.2  # chest opened wide
    place(x, to_stereo(door, -0.15), 0)
    place(x, st_spread(flare), 0)
    seqs = [[86, 90, 93], [88, 93, 97], [91, 95, 100]]
    for w, seq in enumerate(seqs):
        for i, m in enumerate(seq):
            place(x, to_stereo(_suzu(nf(m), 0.18, 3), [-0.6, 0.0, 0.6][w]), 8 * F + 0.05 * w + 0.1 * i)
    t_bloom = 20 * F
    bloom = sum(bell(nf(m), 2.0, 1.0, 0.5) * 0.1 for m in (79, 83, 86, 91))
    padc = pad_tone([nf(67), nf(71), nf(74), nf(79)], 1.5, 0.08, 1.1, bright=5000, shape="tri") * 0.7
    place(x, st_spread(bloom), t_bloom)
    place(x, chorus_st(padc), t_bloom - 0.05)
    place(x, sparkle(1.4, 50, 4000, 13000, 0.06, rise=True, amp_curve=[1, 0.8, 0.4, 0]) * 0.3, t_bloom)
    return reverb(x, wet=0.28, rt=1.8, bright=9000)


# ------------------------------------------------------------------ G17 Adaman
@golem_sfx("golem_G17_anchor_drive", "G17", 0, "anchor_brace;anchor_spike_sparks;knockback_resist_ripple", L_COMBAT,
           note="0f 杭が出る→4f 地面に打ち込む『ガシン』＋火花→8f 押し返す波紋")
def g17_anchor():
    seed(3170)
    d = 1.4
    shink = svf(white(0.1), sweep(1500, 5000, 0.1), 3, "bp") * env_points(0.1, [(0, 0), (0.02, 1), (0.1, 0)]) * 0.5
    t_hit = 4 * F
    boom = thump(95, 38, 0.8, tau=0.14, click=0.5, sweep_t=0.02) * 1.3
    iron = metal_hit(230, 1.1, bright=0.55, decay=0.38, ratios=[1, 2.32, 3.1, 4.25, 5.4, 6.63], n_modes=6) * 0.35
    iron2 = metal_hit(560, 0.7, bright=0.5, decay=0.18, n_modes=5) * 0.18
    dirt = S(noise_burst(0.5, 100, 2200, 0.06, "brown") * 1.6, _debris(0.7, 5, 800, 3000, 0.03, 0.35, 0.06, dark=True))
    sparks = crackle(0.35, 2200 * np.exp(-tt(0.35) / 0.07), 2500, 10000, 0.0009) * 0.9
    t_rip = 8 * F
    wom = sine(sweep(180, 85, 0.5, k=0.6), 0.5) * env_points(0.5, [(0, 0), (0.03, 1), (0.5, 0)]) * 0.35
    ripple = whoosh(0.45, 2500, 600, 2.5, 0.12) * 0.3
    x = mix((to_stereo(shink, 0.1), 0), (to_stereo(boom), t_hit), (to_stereo(iron, -0.1), t_hit), (to_stereo(iron2, 0.15), t_hit + 0.005),
            (to_stereo(dirt), t_hit), (st_spread(sparks), t_hit), (to_stereo(wom), t_rip), (st_spread(ripple), t_rip), length=d)
    return reverb(x, wet=0.15, rt=1.1, bright=5000)


# ------------------------------------------------------------------ G18 Orichalcum
@golem_sfx("golem_G18_steam_piston", "G18", 0, "attack_siege_ram;siege_steam_charge;siege_ram_shockwave;steam_vent_puff",
           -18.5, note="t=0 が12f。蒸気充填の『プシュー』→36f ピストン発射→40f 城壁へ『ドガン』→放熱")
def g18_piston():
    seed(3180)
    r = rng()
    d = 3.2
    n = n_of(d)
    t_fire = 24 * F
    t_hit = 28 * F
    # charge: pressure hiss rising + pipe creaks + whistle
    ch_d = t_fire
    hiss = svf(white(ch_d), sweep(1500, 5000, ch_d, k=0.7), 1.3, "bp") * env_points(ch_d, [(0, 0), (0.012, 0.3), (ch_d * 0.8, 0.7), (ch_d, 1.0)]) * 0.55
    valve = S(metal_hit(900, 0.3, 0.5, 0.05, n_modes=4) * 0.2, thump(220, 110, 0.12, 0.025, 0.4, 0.01) * 0.3)
    whistle = sine(sweep(nf(74), nf(86), ch_d, k=1.3), ch_d) * env_points(ch_d, [(0, 0), (ch_d * 0.5, 0.1), (ch_d, 0.5)]) * 0.07
    creaks = np.zeros(n_of(ch_d))
    for tm in (0.12, 0.33, 0.55):
        place(creaks, modal([310, 520, 780], [0.06, 0.04, 0.03], [1, 0.5, 0.3], 0.15) * 0.2, tm)
    # fire: piston clack + violent steam jet
    clack = S(metal_hit(650, 0.5, 0.5, 0.1, n_modes=6) * 0.35, thump(160, 70, 0.25, 0.04, 0.6, 0.01) * 0.8)
    jet_d = 1.6
    jet = svf(white(jet_d) + pink(jet_d) * 0.6, sweep(5000, 1800, jet_d, k=0.5), 0.8, "bp") * env_points(jet_d, [(0, 0), (0.015, 1), (0.25, 0.6), (jet_d, 0)]) * 1.0
    # impact on the fortress wall
    boom = thump(78, 30, 1.6, tau=0.32, click=0.6, sweep_t=0.03) * 1.6
    blast = svf(brown(1.2) * 2 + white(1.2), sweep(3500, 200, 1.2, k=0.4), 0.8, "lp") * env_exp(1.2, 0.2, 0.002) * 1.3
    wall = S(_debris(1.6, 12, 600, 3200, 0.04, 1.0, 0.08, dark=True), noise_burst(1.0, 100, 2500, 0.12, "brown") * 1.6)
    gold = S(bell(nf(79), 1.6, 0.8, 0.5) * 0.12, chime(nf(91), 1.2, 0.45) * 0.08)
    vent = svf(white(1.4), 3500, 0.9, "bp") * env_points(1.4, [(0, 0), (0.1, 0.5), (0.4, 0.35), (1.4, 0)]) * 0.35
    x = mix((to_stereo(valve, 0.2), 0), (st_spread(hiss), 0), (to_stereo(whistle), 0), (to_stereo(creaks, -0.3), 0),
            (to_stereo(clack), t_fire), (chorus_st(jet), t_fire),
            (to_stereo(boom), t_hit), (st_spread(blast), t_hit), (st_spread(wall), t_hit), (st_spread(gold), t_hit + 0.01),
            (chorus_st(vent), t_hit + 0.45), length=d)
    x = shelf(x, 140, 2.5, "low")
    return reverb(x, wet=0.2, rt=1.6, bright=5000)


# ------------------------------------------------------------------ G19 Hihiiro
@golem_sfx("golem_G19_fire_rain_whistle", "G19", 0, "attack_scarlet_rain;scarlet_fire_rain;fire_rain_impacts", L_COMBAT,
           note="t=0 が34f（火球が上空で反転）。5発の火の雨が『ヒュルヒュル』と降り、44〜56fに着弾")
def g19_fire_rain():
    seed(3190)
    r = rng()
    d = 2.0
    x = np.zeros((n_of(d), 2))
    for i in range(5):
        t0 = i * 0.085 + r.uniform(-0.01, 0.01)
        dur = 0.33 + 0.02 * i + r.uniform(0, 0.03)  # lands at 44f..56f
        tt_ = tt(dur)
        f0 = r.uniform(2300, 2700)
        f = f0 * (0.42 / 1) ** (tt_ / dur) * (1 + 0.035 * np.sin(2 * np.pi * r.uniform(11, 15) * tt_))  # "hyuru-hyuru" warble
        wh = sine(f, dur) * 0.16 + svf(white(dur), f * 0.95, 9, "bp") * 0.35
        flame = svf(pink(dur), f * 0.35, 1.0, "bp") * 0.25
        e = env_points(dur, [(0, 0), (0.06, 0.5), (dur * 0.85, 1), (dur, 0.2)])
        s = (wh + flame) * e
        pan_ = -0.7 + 0.35 * i
        place(x, to_stereo(s, pan_), t0)
        land = S(thump(r.uniform(140, 170), 60, 0.3, 0.05, 0.2) * 0.35, noise_burst(0.25, 300, 3500, 0.04, "pink") * 0.5)
        land = S(land, crackle(0.25, 600 * np.exp(-tt(0.25) / 0.06), 1500, 7000, 0.0012) * 0.5)
        place(x, to_stereo(land, pan_), t0 + dur)
    return reverb(x, wet=0.2, rt=1.2, bright=6000)


# ------------------------------------------------------------------ G20 Genesis (UR dragon emperor)
@golem_sfx("golem_G20_emperor_roar", "G20", 0, "buff_emperor_roar;emperor_roar_rings;spawn;death", L_SHOW,
           note="t=0 が24f（咆哮）。重低音の竜帝の咆哮＋金管の重み＋28/36/44fの虹の光輪、長い残響")
def g20_roar():
    seed(3200)
    d = 3.0
    pts = [(0, 62), (0.18, 92), (0.6, 98), (1.3, 86), (2.0, 66), (2.6, 52), (d, 48)]
    vw = [(0, "o"), (0.2, "a"), (1.5, "a"), (2.3, "o"), (d, "u")]
    core = creature(pts, d, vw, scale=0.42, rasp=0.8, sub=0.55, breath=0.35, rasp_rate=45, drive=3.0)
    pres = creature([(t_, f * 2.01) for t_, f in pts], d, vw, scale=0.62, rasp=0.6, sub=0.3, breath=0.3, rasp_rate=60, drive=2.2) * 0.45
    e = env_points(d, [(0, 0), (0.12, 1), (1.6, 0.85), (2.5, 0.35), (d, 0)])
    n = n_of(d)
    air = svf(brown(d) * 1.5 + pink(d), 500 + 350 * np.clip(smooth_noise(n, 4), -1, 1.5), 1.0, "bp") * 0.9
    voice = (core + pres + air) * e
    sub = sine(sweep(55, 36, d), d) * env_points(d, [(0, 0), (0.15, 1), (2.2, 0.6), (d, 0)]) * 0.8
    inhale = reverse(noise_burst(0.35, 300, 2500, 0.12, "pink")) * 0.45
    brass = gm(61, [(0, 2.2, 31, 120), (0, 2.2, 38, 115), (0, 2.2, 43, 110), (0, 2.2, 47, 105)], stereo=True)[:n_of(2.8)]
    brass = fade(brass, 0.08, 1.0) * 0.45
    timp = gm(47, [(0, 0.6, 31, 127)], stereo=True)[:n_of(1.5)] * 0.6
    rings = np.zeros((n_of(d), 2))
    for i, tr in enumerate((4 * F, 12 * F, 20 * F)):
        rg = mix(*[(pan_sig(chime(nf(m), 1.4, 0.55) * 0.09, -0.6 + 0.3 * j), 0.035 * j)
                   for j, m in enumerate([84 + 2 * i, 88 + 2 * i, 91 + 2 * i, 96 + 2 * i])])
        place(rings, rg, tr)
    x = mix((to_stereo(inhale), 0), (chorus_st(voice * 0.9), 0.3), (to_stereo(sub), 0.3), (brass, 0.3), (timp, 0.3), (rings, 0.3),
            length=d + 0.3)
    x = shelf(x, 120, 3, "low")
    return reverb(x, wet=0.33, rt=2.8, bright=4500)


# ------------------------------------------------------------------ G21 Quartz
@golem_var("golem_G21_tuning_fork", 3, "G21", 0, "attack_resonance_wave;cleanse_chime;resonance_wave_projectile;cleanse_ring",
           L_FREQ, stereo=False, note="16f（解除は20f）で音叉を打つ澄んだ『キィーン』と共鳴のうなり")
def g21_fork(v):
    seed(3210 + v)
    d = 2.0
    f0 = nf([81, 84, 79][v - 1])
    t = tt(d)
    e = np.exp(-t / 0.75)
    tone = (np.sin(2 * np.pi * f0 * t) + 0.9 * np.sin(2 * np.pi * (f0 + 1.3) * t + 1.0)) * 0.5 * e  # slow shimmer beat
    clang = sine(f0 * 6.27, d) * np.exp(-t / 0.05) * 0.18
    octv = sine(f0 * 2, d) * np.exp(-t / 0.25) * 0.08
    tick = S(wood(nf(96), 0.08, 0.012) * 0.25, noise_burst(0.015, 3000, 10000, 0.002) * 0.15)
    trem = 1 + 0.08 * np.sin(2 * np.pi * 5.5 * t)
    x = mix((tick, 0), ((tone * trem + clang + octv) * 0.4, 0.002))
    a = n_of(0.003)
    x[:a] *= np.linspace(0, 1, a)
    return M(reverb(x, wet=0.2, rt=1.2, bright=9000))


# ------------------------------------------------------------------ G23 Frost
@golem_var("golem_G23_teacup_clink", 3, "G23", 0, "attack_frost_teacup;teacup_projectile", L_FREQ, stereo=False,
           note="氷晶のティーカップがソーサーに触れる『カチャリ』＋ひんやりした煌めき（t=0 が投げる直前の20f）")
def g23_teacup(v):
    seed(3230 + v)
    r = rng()
    d = 1.0
    fc = [2380, 2250, 2520][v - 1]
    kacha = S(porcelain(fc, 0.6, 0.16) * 0.4, noise_burst(0.02, 2500, 10000, 0.003) * 0.25)
    saucer = porcelain(fc * 0.68, 0.5, 0.12) * 0.28
    ri = S(porcelain(fc * 1.32, 0.5, 0.09) * 0.14, porcelain(fc * 1.05, 0.4, 0.06) * 0.07)
    icy = M(sparkle(0.45, 18, 6000, 12000, 0.04, amp_curve=[0.3, 1, 0.3])) * 0.12
    chill = svf(white(0.4), sweep(6000, 9000, 0.4), 2, "bp") * env_points(0.4, [(0, 0), (0.1, 1), (0.4, 0)]) * 0.12
    flick = whoosh(0.14, 1200, 4500, 1.8, 0.8) * 0.3
    x = mix((kacha, 0), (saucer, 0.032 + 0.004 * v), (ri, 0.085 + 0.01 * v), (icy, 0.1), (chill, 0.06), (flick, 2 * F), length=d)
    return M(reverb(x, wet=0.16, rt=0.9, bright=9000))


# ------------------------------------------------------------------ G24 Sand
@golem_sfx("golem_G24_sand_evade", "G24", 0, "evade_sandshift;sand_dodge_swirl;sand_trail", L_COMBAT,
           note="0〜6f 体が砂に崩れる『サラサラ』→8〜14f 渦→15〜20f 再構成")
def g24_sand():
    seed(3240)
    d = 1.1
    n = n_of(d)
    crumble_e = env_points(d, [(0, 0), (0.015, 1), (0.22, 0.45), (0.5, 0.25), (0.7, 0.4), (0.75, 0)])
    grains = crackle(d, 4500 * crumble_e + 50, 2500, 11000, 0.0005) * 1.1
    pour = svf(white(d), 4200 + 1500 * smooth_noise(n, 6).clip(-1, 1), 1.5, "bp") * crumble_e * 0.35
    swirl_d = 0.42
    swirl = whoosh(swirl_d, 700, 2600, 1.6, 0.5) * 0.45
    pan_lfo = np.sin(2 * np.pi * 3.2 * tt(swirl_d))
    swirl_st = np.stack([swirl * (1 - 0.5 * pan_lfo), swirl * (1 + 0.5 * pan_lfo)], axis=1)
    reform = reverse(crackle(0.25, 3000 * np.linspace(1, 0, n_of(0.25)), 2500, 9000, 0.0006)) * 0.8
    settle = noise_burst(0.15, 200, 1500, 0.03, "brown") * 0.5
    x = mix((st_spread(grains + pour), 0), (swirl_st, 8 * F), (st_spread(reform), 15 * F - 0.08), (to_stereo(settle), 20 * F - 0.04), length=d)
    return reverb(x, wet=0.14, rt=0.9, bright=7000)


# ------------------------------------------------------------------ G25 Magma
@golem_sfx("golem_G25_lava_bubble_loop", "G25", 0, "lava_pool_floor;spawn_lava_puddle", L_LOOP, loop=2.4,
           note="2.4秒シームレスループ。溶岩溜まりがボコボコ泡立つ")
def g25_lava():
    seed(3250)
    r = rng()
    d = 2.4 + LOOP_XF + 0.02
    n = n_of(d)
    simmer = lp(brown(d), 260, 4) * (1 + 0.4 * smooth_noise(n, 1.5).clip(-1.5, 1.5)) * 2.0
    hiss = bp(white(d), 2000, 6000) * 0.03
    blubs = np.zeros(n)
    tm = 0.02
    while tm < d - 0.1:
        big = r.uniform() < 0.25
        f = r.uniform(90, 150) if big else r.uniform(160, 340)
        b = droplet(f, 0.22 if big else 0.12, r.uniform(1.6, 2.2), 0.05 if big else 0.025) * (0.7 if big else 0.35)
        b += pad(noise_burst(0.04, 300, 2500, 0.006, "pink"), len(b) / SR) * (0.25 if big else 0.12)
        place(blubs, b * r.uniform(0.5, 1.0), tm)
        tm += r.exponential(1 / 6.0)
    crk = crackle(d, 12, 1500, 6000, 0.0012) * 0.4
    x = mix((to_stereo(simmer), 0), (st_spread(hiss), 0), (to_stereo(blubs, r.uniform(-0.2, 0.2)), 0), (st_spread(crk), 0))
    return x


@golem_sfx("golem_G25_imp_giggle", "G25", 1, "attack_lava_fork;spawn", L_COMBAT,
           note="t=0 が40f。小悪魔の『くすくす…きひひっ』")
def g25_giggle():
    seed(3255)
    d = 1.4
    spec = [
        (0.00, 0.075, 610, 560, "u", "k", 0.55),
        (0.09, 0.07, 580, 540, "u", "s", 0.45),
        (0.20, 0.075, 640, 580, "u", "k", 0.6),
        (0.29, 0.07, 600, 550, "u", "s", 0.5),
        (0.46, 0.09, 760, 690, "i", "k", 0.8),
        (0.58, 0.08, 720, 650, "i", "h", 0.7),
        (0.69, 0.08, 700, 620, "i", "h", 0.65),
        (0.80, 0.16, 740, 560, "i", "h", 0.6),
    ]
    v = syllables(spec, d, scale=1.35, base_breath=0.18, tilt=0.45, jitter=0.012)
    v2 = syllables([(t0 + 0.004, du, fa * 1.006, fb * 1.006, vw, "", a * 0.5) for t0, du, fa, fb, vw, _, a in spec], d,
                   scale=1.4, base_breath=0.1, tilt=0.5)
    x = lp(v + v2, 9000)
    x = chorus_st(x, depth=0.002, rate=1.2)
    return reverb(x, wet=0.16, rt=0.9, bright=7000)


# ------------------------------------------------------------------ G26 Moon
def _hum_line(notes, t_note, d, octave_shift=-12):
    """soft closed-mouth hum following a melody (glides between notes)."""
    pts_t, pts_f = [], []
    for i, m in enumerate(notes):
        pts_t += [i * t_note, i * t_note + t_note * 0.8]
        pts_f += [nf(m + octave_shift)] * 2
    n = n_of(d)
    t = np.arange(n) / SR
    f = np.interp(t, pts_t, pts_f) * (1 + 0.012 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.4, 0, 1))
    v = vox(f, d, [(0, "m"), (d * 0.5, "u"), (d, "m")], breath=0.05, scale=1.15, tilt=0.65)
    return lp(v, 3500)


@golem_var("golem_G26_musicbox_hum", 2, "G26", 0, "heal_lullaby;song_waves;moon_note_projectile", L_COMBAT, stereo=True,
           note="0〜28fで歌う子守歌：オルゴールの音色と柔らかいハミング")
def g26_hum(v):
    seed(3260 + v)
    phrase = [[76, 79, 83, 81, 79, 76], [83, 81, 79, 81, 76, 79]][v - 1]
    t_note = 0.19
    d = len(phrase) * t_note + 0.9
    mbox = gm(10, [(i * t_note, 0.6, m + 12, 92) for i, m in enumerate(phrase)] + [(len(phrase) * t_note, 0.9, phrase[-1] + 24, 70)], stereo=True)
    mbox = fade(mbox[:n_of(d + 0.4)], 0, 0.4) * 0.55
    hum = _hum_line(phrase, t_note, d - 0.4) * env_points(d - 0.4, [(0, 0), (0.08, 1), (d - 0.9, 0.9), (d - 0.4, 0)])
    padc = pad_tone([nf(64), nf(71), nf(76)], d, 0.2, 0.6, bright=2500, shape="tri") * 0.35
    sp = sparkle(d, 14, 5000, 11000, 0.05) * 0.12
    x = mix((mbox, 0), (chorus_st(hum * 0.55), 0), (chorus_st(padc), 0), (sp, 0.1))
    return reverb(x, wet=0.28, rt=1.8, bright=8000)


# ------------------------------------------------------------------ G27 Sun
def _crowd(d, n_voices=16, lo=170, hi=330, seed_=0):
    r = rng()
    crowd = np.zeros((n_of(d), 2))
    for k in range(n_voices):
        f0 = r.uniform(lo, hi)
        dur = r.uniform(0.8, min(1.6, d - 0.3))
        g = sweep(f0, f0 * r.uniform(1.25, 1.6), dur, k=0.4)
        src = saw(g * (1 + 0.02 * np.sin(2 * np.pi * r.uniform(5, 7) * tt(dur))), dur)
        Fm = [(800, 80), (1150, 90), (2900, 120)] if r.uniform() < 0.5 else [(500, 60), (1700, 80), (2600, 120)]
        vo = sum(svf(src, fc, fc / bw, "bp") * gg for (fc, bw), gg in zip(Fm, (1, 0.5, 0.25)))
        vo *= env_points(dur, [(0, 0), (0.1, 1), (dur * 0.6, 0.8), (dur, 0)])
        o = n_of(r.uniform(0, 0.2))
        s_ = to_stereo(vo, r.uniform(-0.85, 0.85))
        k2 = min(len(s_), len(crowd) - o)
        crowd[o:o + k2] += s_[:k2] * r.uniform(0.5, 1)
    return lp(crowd, 5000)


@golem_sfx("golem_G27_sun_anthem", "G27", 0, "buff_anthem;sun_disk_backdrop;sunbeam_flood", L_SHOW,
           note="t=0 が20f（日輪が昇り始める）。シンセのアンセム一節（約2秒）＋歓声、36fに陽光が降る")
def g27_anthem():
    seed(3270)
    beat = 0.25
    d = 2.6
    # chord stabs C - G/B - Am - F (4 x 2 beats)... lead hook on top
    chords = [(0, [48, 60, 64, 67]), (2, [47, 59, 62, 67]), (4, [45, 57, 60, 64]), (6, [41, 57, 60, 65])]
    syn = np.zeros(n_of(d))
    for b0, ch in chords:
        dur = beat * 2
        for m in ch:
            s = supersaw(nf(m), dur + 0.15, 7, 0.012)
            s = svf(s, sweep(5500, 1800, dur + 0.15), 0.9, "lp") * env_points(dur + 0.15, [(0, 0), (0.01, 1), (dur, 0.7), (dur + 0.15, 0)])
            place(syn, s * 0.12, b0 * beat)
    lead_notes = [(0, 1, 72), (1, 1, 74), (2, 1, 76), (3, 1, 79), (4, 1.5, 76), (5.5, 0.5, 74), (6, 2.6, 77)]
    lead = np.zeros(n_of(d))
    for b0, bl, m in lead_notes:
        dur = bl * beat
        tt_ = tt(dur + 0.1)
        f = nf(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt_) * np.clip(tt_ / 0.2, 0, 1))
        s = (saw(f, dur + 0.1) * 0.6 + square(f * 1.003, dur + 0.1) * 0.4)
        s = lp(s, 5000) * env_points(dur + 0.1, [(0, 0), (0.008, 1), (dur, 0.85), (dur + 0.1, 0)])
        place(lead, s * 0.16, b0 * beat)
    kick = np.zeros(n_of(d))
    for b in range(8):
        place(kick, thump(150, 48, 0.3, 0.08, 0.35, 0.02) * (0.9 if b % 2 == 0 else 0.6), b * beat)
    brass = gm(61, [(b0 * beat, beat * 2, m, 105) for b0, ch in chords for m in ch[1:]], stereo=True)[:n_of(d)] * 0.35
    rise = riser(0.5, 400, 6000, 2) * 0.35
    crowd = _crowd(2.0, 18) * 0.16
    claps = gm(126, [(0, 2.0, 60, 115)], stereo=True)
    claps = fade(claps[:n_of(2.2)], 0.3, 0.8) * 0.4
    sun = sparkle(2.2, 45, 3500, 12000, 0.06, rise=True, amp_curve=[0.3, 1, 0.8, 0.3]) * 0.22
    cym = gm(57, [(0, 1.5, 49, 110)], channel=9, stereo=True)[:n_of(2.0)] * 0.3
    x = mix((st_spread(rise), 0), (chorus_st(syn), 0.0), (chorus_st(lead), 0.0), (to_stereo(kick), 0.0),
            (brass, 0.0), (crowd, 0.15), (claps, 0.2), (sun, 0.1), (cym, 4 * beat * 0 + 0.53), length=d)
    x = shelf(x, 120, 2, "low")
    return reverb(x, wet=0.22, rt=1.8, bright=8000)
