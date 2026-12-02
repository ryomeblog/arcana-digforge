"""ステージ BGM S01〜S05"""
from dfmusic import Song, prog
from songs.arrangement import Arrangement, arrange

# ============================================================== S01 草原
def s01():
    """草原の侵攻: G major 120BPM 36小節(72s)。ナイロンギター＋ピチカート＋フルートの陽気な行進。"""
    S = Song("stage_S01", 120, 36, lufs=-18.0, reverb=dict(decay=1.8, predelay=0.018, damp=0.5))
    B = S.B
    K = "G:maj"
    gtr = S.track("guitar", 24, pan=44, lvl=-7, rev=0.18, hp=110, gate=0.9, hv=6)
    bass = S.track("bass", 32, pan=64, lvl=-6, rev=0.04, gate=0.8)
    pizz = S.track("pizz", 45, pan=86, lvl=-9, rev=0.25, hp=150)
    flute = S.track("flute", 73, pan=58, lvl=0, rev=0.28, hp=200, gate=0.95, ht=0.004)
    clar = S.track("clarinet", 71, pan=74, lvl=-5, rev=0.28, hp=150, gate=0.95)
    strings = S.track("strings", 48, pan=70, lvl=-6, rev=0.35, hp=120, gate=1.0, chorus=20)
    cello = S.track("cellos", 48, pan=46, lvl=-8, rev=0.3, hp=70, gate=1.0)
    horn = S.track("horn", 60, pan=40, lvl=-9, rev=0.35, hp=90, gate=0.98)
    glock = S.track("glock", 9, pan=80, lvl=-13, rev=0.4, hp=500)
    kit = S.track("drums", 0, drum=True, lvl=-11, rev=0.12, hv=7, ht=0.003)
    perc = S.track("perc", 0, drum=True, pan=78, lvl=-17, rev=0.15, hv=8, ht=0.004)

    intro = prog("G:4 C/G:4 G:4 D7sus4:2 D7:2", B(0))
    A_txt = "G:4 D/F#:4 Em:4 C:4 G/B:4 C:4 Am7:2 D7:2 G:4"
    A1 = prog(A_txt, B(4))
    A2 = prog(A_txt, B(12))
    Bp = prog("C:4 D:4 Bm7:4 Em:4 Am7:4 D/F#:4 G/B:2 C:2 D7sus4:2 D7:2", B(20))
    A3 = prog(A_txt, B(28))
    allp = intro + A1 + A2 + Bp + A3

    # --- ギター（全編）。B は少し密に
    S.comp(gtr, intro + A1 + A2, "d.du.udu", "D3", "B4", vel=62, n=4, step=0.5, strum=0.012)
    S.comp(gtr, Bp, "d.dud.du", "D3", "C5", vel=58, n=5, step=0.5, strum=0.012)
    S.comp(gtr, A3, "d.du.udu", "D3", "B4", vel=64, n=4, step=0.5, strum=0.012)

    # --- ベース
    S.bassline(bass, intro, "R:1.5 R:.5 5:1 -:1", lo="E1", hi="D#3", vel=80)
    S.bassline(bass, A1 + A2, "R:1 5:1 R:1 5:.5 R:.5", vel=82)
    S.bassline(bass, Bp, "R:1.5 R:.5 5:1 8:1", vel=82)
    S.bassline(bass, A3, "R:1 5:1 R:1 5:.5 R:.5", vel=85)

    # --- ピチカートのフック（イントロ）と裏打ち
    S.arp(pizz, intro, [4, 2, 0, 2, 4, 6, 5, 4], step=0.5, lo="G4", hi="D6", vel=72, n=3, gate=0.5)
    S.comp(pizz, A2, ".x.x.x.x", "G3", "D5", vel=60, n=3, step=0.5, gate=0.4)
    S.comp(pizz, A3, ".x.x.x.x", "G3", "D5", vel=64, n=3, step=0.5, gate=0.4)

    # --- メロディ
    mA = ("D5:1 G5:1 F#5:.5 G5:.5 A5:1 | F#5:1.5 E5:.5 D5:2 | E5:.5 F#5:.5 G5:1 B5:1 A5:.5 G5:.5 | E5:3 r:1 |"
          "D5:1 G5:1 F#5:.5 G5:.5 A5:1 | C6:1.5 B5:.5 G5:1 E5:1 | A5:1 G5:.5 E5:.5 F#5:1 A5:1 | G5:3 r:1")
    S.seq(flute, B(4), mA, vel=84)
    # A' : クラリネットが 3 度下でハモる、フルートはそのまま
    S.seq(flute, B(12), mA, vel=86)
    S.seq(clar, B(12), mA, vel=72, dia=-2, key=K, oct=-1)
    # A'': グロッケンが重ねる
    S.seq(flute, B(28), mA, vel=90)
    S.seq(glock, B(28), mA, vel=60)
    S.seq(clar, B(28), mA, vel=70, dia=-2, key=K, oct=-1)

    # --- B セクション: 弦のメロディ＋ホルン 1 オクターブ下
    mB = ("G5:2 E5:1 G5:1 | A5:2 F#5:1 D5:1 | F#5:1.5 E5:.5 D5:1 F#5:1 | G5:3 E5:1 |"
          "C6:2 B5:1 A5:1 | A5:1.5 G5:.5 F#5:1 D5:1 | G5:1 B5:1 C6:1 A5:1 | A5:2 F#5:1 D5:1")
    S.seq(strings, B(20), mB, vel=82, gate=1.0)
    S.seq(horn, B(20), mB, vel=70, oct=-1, gate=1.0)
    for b in range(20, 28):
        strings.swell(B(b), B(b) + 2, 92, 112)
        strings.swell(B(b) + 2, B(b) + 4, 112, 96)
    strings.cc(B(28), 11, 100)
    # B の対旋律: フルートの合いの手（小節末）
    S.seq(flute, B(21) + 2.5, "A5:.5 B5:.5 C6:.5", vel=66)
    S.seq(flute, B(23) + 2.5, "G5:.5 A5:.5 B5:.5", vel=66)
    S.seq(flute, B(25) + 2.5, "C6:.5 B5:.5 A5:.5", vel=66)
    S.seq(flute, B(27) + 1, "D6:.5 C6:.5 B5:.5 A5:.5 G5:.5 F#5:.5", vel=70)

    # --- 低弦の対旋律（A'' ）とパッド
    S.seq(cello, B(28), "B3:4 | A3:4 | G3:2 B3:2 | C4:2 E4:2 | D4:4 | E4:2 G4:2 | E4:2 F#4:2 | G4:2 D4:2", vel=74)
    S.pad(cello, Bp, "C3", "B3", vel=60, n=2)
    S.pad(horn, A2, "D4", "B4", vel=50, n=2)
    S.pad(strings, A3, "E4", "B5", vel=52, n=3)

    # --- イントロの合図
    S.seq(glock, B(2), "D6:.5 B5:.5 G5:1 r:2 | A5:.5 C6:.5 D6:1 F#5:.5 A5:.5 C6:1", vel=56)
    S.seq(glock, B(11) + 3, "D6:.5 G6:.5", vel=55)

    # --- ドラム
    groove = {"kick": "x.......x.x.....", "rim": "....x.......x...", "hhc": "x.o.x.o.x.o.x.o."}
    S.drums(kit, B(0), 4, {"kick": "x.......x.......", "hhc": "..o...o...o...o."}, vel=66)
    S.drums(kit, B(4), 16, groove, vel=70)
    S.drums(kit, B(20), 8, {"kick": "x.......x.x.....", "snare2": "....o.......o...", "hhc": "x.o.x.o.x.o.x.o."}, vel=72)
    S.drums(kit, B(28), 8, {"kick": "x.......x.x....o", "rim": "....x.......x...", "hhc": "x.o.x.o.x.o.x.oo"}, vel=74)
    for b in (4, 20, 28):
        kit.note(B(b), 4, 57, 70 if b != 4 else 58, gate=1.0)
    S.drums(kit, B(19) + 2, 0.5, {"snare2": "o.o.x.xX"}, vel=60)
    S.drums(kit, B(35) + 2, 0.5, {"snare2": "o.o.oxxX"}, vel=56)
    S.drums(perc, B(0), 36, {"shaker": "xoxoxoxoxoxoxoxo"}, vel=60)
    S.drums(perc, B(12), 8, {"tamb": "..x...x...x...x."}, vel=64)
    S.drums(perc, B(28), 8, {"tamb": "..x...x...x...x."}, vel=66)
    return S


SONGS = {
    "stage_S01": (s01, "stage_S01.ogg"),
}


# ゴブリン街道 — ファゴットとマリンバの裏拍。中間部は短調の陰を離れ、林の明かりへ。
S02 = Arrangement(
    "stage_S02", 114, 4, 36,
    "Dm:4 Dm6:4 Gm:4 A7:4 Dm:4 Bb:4 Gm:4 A7:4",
    "F:4 C/E:4 Dm:4 Bbm:4 F/A:4 Gm:4 Bb:4 A7:4",
    "r:.5 A4:.5 D5:.75 F5:.25 E5:.5 D5:.5 A4:1 | B4:.5 D5:.5 F5:1 E5:1 D5:1 | "
    "G4:.75 Bb4:.25 D5:1 G5:.5 F5:.5 D5:1 | C#5:1 E5:.5 G5:.5 A5:1 r:1 | "
    "F5:1 D5:.5 A4:.5 C5:.5 A4:.5 D5:1 | F5:1 Bb4:1 D5:1 F5:1 | "
    "G5:.5 F5:.5 D5:1 Bb4:1 G4:1 | A4:.5 Bb4:.5 C#5:1 E5:1 r:1",
    "C5:1 A4:1 F4:1 C5:1 | G4:2 E5:1 D5:1 | F5:2 A5:.5 G5:.5 F5:1 | Ab5:2 F5:1 Db5:1 | "
    "C5:1 F5:1 A5:2 | Bb5:1 A5:1 G5:2 | F5:1 D5:1 Bb4:1 D5:1 | C#5:1 E5:1 A4:2",
    "r:2 D4:1 F4:1 | E4:2 r:1 B3:1 | Bb3:2 r:2 | E4:1 C#4:1 A3:2 | "
    "A3:2 C4:1 D4:1 | Bb3:2 D4:2 | D4:2 Bb3:2 | G4:1 E4:1 C#4:2",
    (70, 72, 12, 32, 45), (0, None, 2, 1, None, 3, 1, None), "R:1 -:.5 5:.5 R:1 8:1",
    {"wbL": "...x...o...x....", "congaL": "x.......x.....o.", "cabasa": "x.o.x.o.x.o.x.o."}, 1.25,
)

# 亡者の墓地 — 3拍子のベルと薄い木管。下降する半音の応答を墓地の主題にする。
S03 = Arrangement(
    "stage_S03", 82, 3, 32,
    "Cm:3 Cmmaj7:3 Abmaj7:3 G7b9:3 Cm:3 Fm:3 Dbmaj7:3 G7:3",
    "Eb:3 Bbm:3 Fm:3 Cm/Eb:3 Ab:3 Fm:3 Dm7b5:3 G7:3",
    "G5:1 Eb5:.5 D5:.5 C5:1 | B4:1 C5:1 G4:1 | Ab4:.5 C5:.5 Eb5:1 G5:1 | Ab5:1 F5:1 D5:1 | "
    "Eb5:2 G5:1 | Ab5:1 C6:.5 Ab5:.5 F5:1 | F5:1 Eb5:1 C5:1 | B4:2 D5:1",
    "Bb4:1 G4:1 Eb4:1 | Db5:1 F5:1 Ab5:1 | Ab5:2 G5:1 | G5:1 Eb5:1 C5:1 | "
    "C6:2 Bb5:1 | Ab5:1 F5:1 C5:1 | D5:1 F5:1 Ab5:1 | G5:1 D5:1 B4:1",
    "C4:2 r:1 | G4:1 Eb4:1 B3:1 | Eb4:2 r:1 | D4:2 B3:1 | G4:2 Eb4:1 | "
    "C5:1 Ab4:1 F4:1 | Db4:2 Ab4:1 | G4:2 r:1",
    (11, 71, 14, 42, 92), (0, None, 2, 1, None, 3), "R:2 5:1",
    {"tomL": "x.........o.", "triM": "........o..."}, 2.6,
)

# 溶岩要塞 — 非対称な7/8拍子。ホルンの警戒音とティンパニ、その奥に短い弦の火花。
S04 = Arrangement(
    "stage_S04", 106, 3.5, 36,
    "Em:3.5 F:3.5 Am/E:3.5 B7:3.5 Em:3.5 C:3.5 F:3.5 B7:3.5",
    "Am:3.5 F:3.5 Em:3.5 C:3.5 Dm:3.5 Am/E:3.5 F:3.5 B7:3.5",
    "E4:.5 B4:.5 E5:1 F5:.5 E5:.5 B4:.5 | F4:1 C5:.5 F5:1 A5:1 | A5:.5 G5:.5 E5:1 C5:1 A4:.5 | "
    "B4:1 F#5:.5 D#5:1 B4:1 | E4:.5 B4:.5 E5:1 G5:.5 F5:.5 E5:.5 | "
    "E5:1 G5:.5 C6:1 B5:1 | A5:1 F5:.5 C5:1 A4:1 | B4:1 D#5:1 F#5:1 r:.5",
    "C5:1 E5:.5 A5:1 C6:1 | C6:.5 A5:.5 F5:1 C5:1 A4:.5 | B4:1 E5:.5 G5:1 B5:1 | "
    "G5:1 E5:.5 C5:1 G4:1 | A4:1 F5:.5 E5:1 D5:1 | E5:1 C5:.5 A4:1 E4:1 | "
    "F4:1 A4:.5 C5:1 E5:1 | F#5:1 D#5:.5 C5:1 B4:1",
    "E3:2 G3:.5 B3:1 | F3:2 A3:.5 C4:1 | E3:2 C4:.5 A3:1 | B3:2 F#3:.5 D#4:1 | "
    "E3:2 G3:.5 B3:1 | C4:2 E4:.5 G4:1 | F3:2 A3:.5 C4:1 | B3:3 r:.5",
    (60, 47, 62, 43, 50), (0, 0, None, 2, 1, None, 0), "R:1 5:1 R:1 8:.5",
    {"tomL": "x...x...x...o.", "rim": "....o...x.....", "hhc": "..o...o...o..o"}, 1.55,
)

# 氷結山脈 — 6/8拍子のハープに、チェレスタと低いフルートの息を重ねる。
S05 = Arrangement(
    "stage_S05", 90, 3, 36,
    "Emadd9:3 Cmaj7:3 G:3 D/F#:3 Am7:3 C:3 Em/B:3 B7sus4:3",
    "G:3 D:3 Cmaj7:3 Am7:3 Em:3 Bm:3 C:3 D:3",
    "E5:1 B5:.5 G5:.5 F#5:.5 E5:.5 | E5:1 G5:.5 B5:1 r:.5 | D6:1 B5:1 G5:1 | "
    "A5:1 F#5:1 D5:1 | E5:.5 G5:.5 A5:1 C6:1 | B5:1 G5:.5 E5:1 r:.5 | "
    "F#5:1 G5:1 B5:1 | A5:1 F#5:1 B4:1",
    "D5:2 G5:1 | F#5:1 A5:1 D6:1 | E6:1 D6:1 B5:1 | C6:1 A5:1 E5:1 | "
    "G5:1.5 B5:1.5 | A5:1 F#5:1 D5:1 | E5:.5 G5:.5 C6:1 B5:1 | A5:1 F#5:1 D5:1",
    "r:1 B4:2 | G4:1 E4:1 C4:1 | D4:2 G4:1 | D4:2 F#4:1 | "
    "A4:2 G4:1 | C5:1 B4:1 G4:1 | E4:1 B4:1 G4:1 | F#4:2 r:1",
    (8, 73, 46, 42, 89), (0, 1, 2, 4, 2, 1), "R:1.5 5:1.5",
    {"triM": ".....o.....o"}, 2.7,
)


for score in (S02, S03, S04, S05):
    SONGS[score.name] = (lambda score=score: arrange(score), f"{score.name}.ogg")
