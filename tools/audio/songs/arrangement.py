"""各曲の和声とフレーズを演奏パートへ展開する。"""
from dataclasses import dataclass

from dfmusic import Song, prog


@dataclass(frozen=True)
class Arrangement:
    name: str
    bpm: int
    metre: int
    bars: int
    a: str
    b: str
    theme: str
    bridge: str
    reply: str
    instruments: tuple[int, int, int, int, int]
    ostinato: tuple[int | None, ...]
    bass_pattern: str
    rhythm: dict[str, str]
    space: float
    pulse: float = 0.5


def arrange(score: Arrangement) -> Song:
    # 8小節の提示、変奏、対照部、再現。36小節の曲には4小節の前奏を置く。
    intro = score.bars - 32
    if intro not in (0, 4):
        raise ValueError(f"unsupported arrangement length: {score.bars}")

    s = Song(score.name, score.bpm, score.bars, bpb=score.metre, lufs=-18.0,
             reverb=dict(decay=score.space, predelay=0.025, damp=0.55))
    lead, echo, pulse, anchor, bed = score.instruments
    theme = s.track("lead", lead, pan=58, lvl=-1, rev=0.34, hp=145, gate=0.91, hv=5)
    counter = s.track("reply", echo, pan=81, lvl=-7, rev=0.42, hp=180, gate=0.9)
    ostinato = s.track("ostinato", pulse, pan=43, lvl=-8, rev=0.25, hp=135, gate=0.83)
    bass = s.track("bass", anchor, pan=64, lvl=-6, rev=0.04, hp=42, gate=0.9)
    pad = s.track("harmony", bed, pan=64, lvl=-9, rev=0.43, hp=165, chorus=15)
    percussion = None
    if score.rhythm:
        percussion = s.track("percussion", 0, drum=True, lvl=-13, rev=0.16, hp=45, hv=7)

    a = prog(score.a)
    b = prog(score.b)
    for part in (a, b):
        if sum(d for _, d, _ in part) != 8 * score.metre:
            raise ValueError(f"{score.name}: chord section must contain eight bars")

    if intro:
        opening = [(t, min(d, 4 * score.metre - t), chord)
                   for t, d, chord in a if t < 4 * score.metre]
        s.arp(ostinato, opening, score.ostinato, lo="A3", hi="E5",
              n=3, vel=65, step=score.pulse, accent=score.metre)
        s.pad(pad, opening, "G3", "G5", vel=47, n=3)
        s.bassline(bass, opening, f"R:{score.metre}", vel=57)

    for section in range(4):
        first_bar = intro + section * 8
        start = s.B(first_bar)
        chords = [(t + start, d, chord) for t, d, chord in (b if section == 2 else a)]
        ost_pattern = score.ostinato[2:] + score.ostinato[:2] if section == 2 else score.ostinato
        s.arp(ostinato, chords, ost_pattern, lo="A3", hi="E5", n=3, vel=64 if section == 2 else 72,
              step=score.pulse, accent=score.metre)
        s.pad(pad, chords, "G3", "G5", vel=59 if section >= 2 else 49, n=3, gate=1.0)
        s.bassline(bass, chords, score.bass_pattern, vel=(72, 77, 71, 81)[section])
        melody = score.bridge if section == 2 else score.theme
        if s.seq(theme, start, melody, vel=(74, 76, 79, 82)[section]) != start + 8 * score.metre:
            raise ValueError(f"{score.name}: melody must contain eight bars")
        if section in (1, 3):
            reply_start = start if section == 3 else start + 4 * score.metre
            take = score.reply if section == 3 else score.reply.split("|", 4)[4]
            if s.seq(counter, reply_start, take, vel=64 if section == 1 else 71) != start + 8 * score.metre:
                raise ValueError(f"{score.name}: reply must contain eight bars")
        if percussion is not None:
            s.drums(percussion, start, 8, score.rhythm, vel=(58, 65, 51, 68)[section])

        for bar in range(first_bar, first_bar + 8, 2):
            pad.swell(s.B(bar), s.B(bar + 1), 82, 112)
            pad.swell(s.B(bar + 1), s.B(bar + 2) - 0.125, 112, 82)
    return s
