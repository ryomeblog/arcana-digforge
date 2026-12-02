"""勝敗、ガチャと転生を知らせる短い音楽。"""
from dfmusic import Song


def victory() -> Song:
    s = Song("jingle_victory", 144, 1, loop=False, tail=1.25, lufs=-20.0,
             reverb=dict(decay=0.85, predelay=0.016))
    brass = s.track("horns", 61, pan=58, lvl=0, rev=0.28)
    strings = s.track("strings", 48, lvl=-5, rev=0.28)
    bell = s.track("bells", 9, pan=78, lvl=-9, rev=0.38)
    drum = s.track("drum", 0, drum=True, lvl=-9, rev=0.28)
    s.seq(brass, 0, "G4:.5 B4:.5 D5:.5 G5:2.6^", vel=82)
    s.seq(strings, 0, "G3+B3:.5 G3+D4:.5 D4+F#4:.5 G3+B3+D4:3", vel=72)
    s.seq(bell, 1.5, "G6:.5 D6:.5 B5:.5 G6:1", vel=60)
    drum.note(0, 0.3, 38, 76)
    drum.note(1.5, 1.0, 49, 66)
    return s


def defeat() -> Song:
    s = Song("jingle_defeat", 99, 1, loop=False, tail=0.65, lufs=-22.0,
             reverb=dict(decay=0.95, predelay=0.022))
    clarinet = s.track("clarinet", 71, pan=61, lvl=-1, rev=0.33, gate=1.0)
    piano = s.track("piano", 0, pan=68, lvl=-3, rev=0.29)
    s.seq(clarinet, 0, "A4:.5 G4:.5 E4:1 C4:1.65", vel=74)
    s.seq(piano, 0, "A2+C4+E4:2 F2+A3+C4:1.65", vel=65)
    return s


def rare() -> Song:
    s = Song("jingle_gacha_rare", 112, 2, loop=False, tail=0.9, lufs=-19.5,
             reverb=dict(decay=1.15, predelay=0.021))
    harp = s.track("harp", 46, pan=42, lvl=-6, rev=0.43, hp=155)
    bell = s.track("celesta", 8, pan=83, lvl=-7, rev=0.39, hp=230)
    strings = s.track("strings", 48, pan=63, lvl=-1, rev=0.39)
    horn = s.track("horns", 60, pan=53, lvl=-3, rev=0.39)
    cymbal = s.track("cymbal", 0, drum=True, lvl=-12, rev=0.31)
    s.seq(harp, 0, "D4:.25 A4:.25 D5:.25 F#5:.25 A5:.25 E6:.25 A6:.25 D7:.25 F#6:2", vel=70)
    s.seq(strings, 0, "B3+D4+F#4:1 A3+C#4+E4:1 D4+F#4+A4+E5:4", vel=72)
    s.seq(horn, 2, "A4:.5 B4:.5 D5:3", vel=80)
    s.seq(bell, 2, "D6:.25 F#6:.25 A6:.25 E7:.25 D7:1 A6:.5 F#6:.5 D6:1", vel=72)
    cymbal.note(2, 1, 57, 65)
    return s


def rebirth() -> Song:
    s = Song("jingle_rebirth", 126, 2, loop=False, tail=1.15, lufs=-20.0,
             reverb=dict(decay=1.45, predelay=0.036))
    choir = s.track("choir", 52, lvl=-4, rev=0.34, gate=1.0, hp=140)
    horn = s.track("horn", 60, pan=46, lvl=0, rev=0.38, gate=1.0)
    bells = s.track("music_box", 10, pan=80, lvl=-9, rev=0.43)
    harp = s.track("harp", 46, pan=66, lvl=-7, rev=0.43)
    s.seq(choir, 0, "E3+B3+G4:1.5 A3+C4+E4:1.5 E3+B3+G#4:4", vel=68)
    s.seq(horn, 0, "E4:1 B4:.5 C5:1 A4:.5 E5:3", vel=78)
    s.seq(bells, 0.5, "G5:.5 B5:.5 E6:.5 C6:.5 B5:.5 G#5:.5 B5:.5 E6:2", vel=67)
    s.seq(harp, 3, "E3:.25 B3:.25 E4:.25 G#4:.25 B4:.25 E5:.25 G#5:.25 B5:.25 E6:1", vel=66)
    return s


SONGS = {
    "jingle_victory": (victory, "jingle_victory.ogg"),
    "jingle_defeat": (defeat, "jingle_defeat.ogg"),
    "jingle_gacha_rare": (rare, "jingle_gacha_rare.ogg"),
    "jingle_rebirth": (rebirth, "jingle_rebirth.ogg"),
}
