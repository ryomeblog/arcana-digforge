"""DF-ART-11/13 外科的修復: スケール不連続・断片・向き跳びの修復。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from repair_surgical_common import load_strip, save_strip, scale_content, blend_frames, remove_small_components

ROOT = Path("_work/unit_actions")


def edit(unit, motion, fn):
    path = ROOT / unit / f"{motion}_sheet.png"
    img, fw, frames = load_strip(path)
    frames = fn(frames)
    save_strip(path, frames)
    print(f"edited {unit} {motion}")


# G41 spawn: f2-4 を0.85倍に縮小(idleとスケール連続)
def g41_spawn(frames):
    return [frames[0]] + [scale_content(f, 0.85) for f in frames[1:]]


# G43 attack f4: 1.2倍に拡大(他フレームと連続)
def g43_attack(frames):
    frames[3] = scale_content(frames[3], 1.2)
    return frames


# G48 spawn f2: f1/f3の中間合成で向き跳びを緩和
def g48_spawn(frames):
    frames[1] = blend_frames(frames[0], frames[2], 0.5)
    return frames


# G46: heal f1の分離破片除去 / hurt・death前段・spawnを拡大してスケール連続
def g46_heal(frames):
    frames[0] = remove_small_components(frames[0])
    return frames

def g46_hurt(frames):
    return [scale_content(f, 1.1) for f in frames]

def g46_death(frames):
    frames[0] = scale_content(frames[0], 1.15)
    frames[1] = scale_content(frames[1], 1.15)
    return frames

def g46_spawn(frames):
    return [scale_content(f, 1.15) for f in frames]


JOBS = [
    ("G41", "spawn", g41_spawn),
    ("G43", "attack_titan_slam", g43_attack),
    ("G48", "spawn", g48_spawn),
    ("G46", "heal_hymn", g46_heal),
    ("G46", "hurt", g46_hurt),
    ("G46", "death", g46_death),
    ("G46", "spawn", g46_spawn),
]

if __name__ == "__main__":
    for unit, motion, fn in JOBS:
        edit(unit, motion, fn)
