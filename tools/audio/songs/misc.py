"""ボス、休憩所、メニューのループ曲。"""
from songs.arrangement import Arrangement, arrange


BOSS = Arrangement(
    "bgm_boss", 132, 4, 36,
    "Dm:4 Eb:4 Bb:4 A7:4 Dm/F:4 Gm:4 Eb:4 A7b9:4",
    "Gm:4 Eb:4 Cm:4 D7:4 Gm:4 Bb:4 Eb:4 A7:4",
    "D4:.5 A4:.5 D5:1 F5:1 E5:1 | Eb5:1 Bb4:1 G4:1 Bb4:1 | "
    "Bb4:.5 D5:.5 F5:2 D5:1 | C#5:1 E5:1 G5:1 A5:1 | "
    "A5:.5 F5:.5 D5:1 E5:1 F5:1 | G5:1 D5:1 Bb4:2 | "
    "Eb5:.5 G5:.5 Bb5:2 G5:1 | A5:1 Bb5:1 G5:1 C#5:1",
    "G5:1 D5:1 Bb4:1 G4:1 | Bb4:1 Eb5:1 G5:2 | Ab5:1 G5:1 Eb5:1 C5:1 | "
    "D5:1 F#5:1 A5:2 | Bb5:1 A5:1 G5:2 | F5:1 D5:1 Bb4:1 D5:1 | "
    "Eb5:1 G5:1 Bb5:2 | A5:1 G5:1 E5:1 C#5:1",
    "A3:2 D4:2 | Bb3:2 Eb4:2 | F4:2 D4:2 | A3:2 C#4:2 | "
    "F4:1 A4:1 D4:2 | D4:2 G4:2 | Eb4:2 Bb3:2 | A3:1 C#4:1 G4:1 A4:1",
    (61, 48, 45, 43, 52), (0, 0, 2, 0, 1, 0, 4, 2), "R:1 R:.5 5:.5 R:1 8:1",
    {"kick": "x.....o.x.x.....", "tomL": "x.....o.....x.oo", "snare2": "....o.......x.oo",
     "hhc": "..o...o.o.o...o."}, 1.6,
)


REST = Arrangement(
    "bgm_rest", 85, 3, 32,
    "Fmaj7:3 Dm7:3 Bbmaj7:3 C7:3 Am7:3 Dm7:3 Gm7:3 C7:3",
    "Bbmaj7:3 C/Bb:3 Am7:3 Dm7:3 Gm7:3 Bbm6:3 F/A:3 C7:3",
    "A4:1 C5:1 A4:1 | F4:1 A4:1 D5:1 | C5:1 Bb4:1 F4:1 | G4:2 E4:1 | "
    "A4:1 C5:1 E5:1 | F5:1 E5:.5 D5:.5 A4:1 | Bb4:1 D5:1 G5:1 | E5:2 C5:1",
    "F5:1 D5:1 Bb4:1 | E5:2 G5:1 | E5:1 C5:1 A4:1 | D5:2 F5:1 | "
    "G5:1 F5:1 D5:1 | Db5:1 G5:1 F5:1 | C5:1 A4:1 F4:1 | G4:1 Bb4:1 C5:1",
    "F4:2 E4:1 | D4:2 F4:1 | Bb3:2 D4:1 | C4:2 G3:1 | A3:2 C4:1 | "
    "F4:2 E4:1 | G4:1 F4:1 Bb3:1 | C4:2 r:1",
    (0, 71, 24, 32, 48), (0, 2, 1, None, 0, 1), "R:2 5:1", {}, 1.55,
)


MENU = Arrangement(
    "bgm_menu", 108, 4, 32,
    "C6:4 G/B:4 Am7:4 Em7:4 Fmaj7:4 C/E:4 Dm7:4 G7:4",
    "Fmaj7:4 C/E:4 G/D:4 Am7:4 Dm7:4 Fm6:4 C/G:4 G7:4",
    "E5:1 G5:.5 A5:.5 G5:1 E5:1 | D5:1 B4:.5 D5:.5 G5:1 E5:1 | "
    "C5:1 E5:1 A5:1 G5:1 | E5:1 B4:1 G4:2 | A4:1 C5:1 F5:1 E5:1 | "
    "G5:1 E5:1 D5:1 C5:1 | F5:1 E5:.5 D5:.5 A4:1 D5:1 | B4:1 D5:1 G5:1 r:1",
    "C5:1 F5:1 A5:2 | G5:1 E5:1 C5:2 | D5:1 G5:1 B5:2 | A5:1 E5:1 C5:2 | "
    "F5:1 A5:1 C6:1 A5:1 | Ab5:2 F5:1 C5:1 | G5:1 E5:1 C5:2 | B4:1 D5:1 G5:2",
    "C4:2 E4:2 | B3:2 D4:2 | A3:2 C4:2 | G3:2 B3:2 | "
    "A3:2 C4:2 | G3:2 E4:2 | F4:2 A3:2 | B3:2 F4:2",
    (4, 12, 45, 32, 48), (0, None, 2, 1, 0, 4, 2, None), "R:1.5 5:.5 R:1 8:1",
    {"shaker": "x.o.x.o.x.o.x.o.", "rim": "....o.......o..."}, 1.35,
)


SONGS = {score.name: (lambda score=score: arrange(score), f"{score.name}.ogg")
         for score in (BOSS, REST, MENU)}
