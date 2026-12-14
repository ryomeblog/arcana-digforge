"""Repair DF-ART-05 rows in G28, G31, and G32."""
from pathlib import Path
import shutil

import numpy as np
from PIL import Image

from comfy_unit_actions import ROOT, cell_size_for, load_design, split_motion_sheet, write_unit_motion_strip

BASE = ROOT / "_work" / "unit_actions"


def frames(unit: str, name: str, source: Path | None = None) -> list[Image.Image]:
    return split_motion_sheet((source or BASE / unit) / f"{name}_sheet.png", 4)


def write(unit: str, motion_id: str, images: list[Image.Image]) -> None:
    design, _folder = load_design(unit)
    motion = next(m for m in design["motions"] if m["id"] == motion_id)
    write_unit_motion_strip(unit, motion, images, cell_size_for(design))


def backup(unit: str) -> Path:
    work = BASE / unit
    out = BASE / f"{unit}_backup_art05"
    if not out.exists():
        out.mkdir(parents=True)
        for path in list(work.glob("*_sheet.png")) + list(work.glob("*_sheet.json")):
            shutil.copy2(path, out / path.name)
    return out


def translate(frame: Image.Image, dx: float, dy: float = 0.0) -> Image.Image:
    return frame.transform(frame.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def rotate(frame: Image.Image, angle: float) -> Image.Image:
    return frame.rotate(angle, resample=Image.Resampling.BICUBIC, center=(128, 220))


def brightness(frame: Image.Image, factor: float) -> Image.Image:
    data = np.asarray(frame.convert("RGBA")).copy()
    data[:, :, :3] = np.clip(data[:, :, :3].astype(np.float32) * factor, 0, 255).astype(np.uint8)
    return Image.fromarray(data, "RGBA")


def repair_g28() -> None:
    unit = "G28"
    old = backup(unit)
    idle = frames(unit, "idle", old)
    walk_src = frames(unit, "walk", old)
    slash = frames(unit, "attack_slash", old)

    # walk1/4 は二重読取りになる生成コマだったため、クリーンな idle 姿勢を接地キーに使い、
    # 中央2コマは動きの大きい既存 walk を残す。
    write(unit, "walk", [translate(idle[0], -2, 1), walk_src[1], translate(idle[2], 2, 1), walk_src[2]])

    windup = slash[1]
    slash_start = slash[0]
    impact = brightness(translate(slash[0], -7, 1), 1.08)
    recovery = slash[3]
    write(unit, "attack_slash", [windup, slash_start, impact, recovery])


def repair_g31() -> None:
    unit = "G31"
    old = backup(unit)
    thrust_src = frames(unit, "attack_holy_thrust", old)
    aegis_src = frames(unit, "aegis_nullify", old)

    windup = thrust_src[1]
    thrust = thrust_src[0]
    impact = brightness(translate(thrust_src[0], 5, 0), 1.08)
    recovery = thrust_src[3]
    write(unit, "attack_holy_thrust", [windup, thrust, impact, recovery])

    write(unit, "aegis_nullify", [aegis_src[0], brightness(aegis_src[3], 1.05), aegis_src[2], aegis_src[3]])


def repair_g32() -> None:
    unit = "G32"
    old = backup(unit)
    idle = frames(unit, "idle", old)

    # walk/fortify 系は生成時点で兜の天面が欠けていた。欠けたコマを延ばすより、
    # 兜が欠けていない idle 体型へ統一し、歩行は重心移動、fortify は静的な構えとして作り直す。
    write(unit, "walk", [
        translate(idle[0], -3, 1),
        rotate(translate(idle[1], 1, 0), -1.2),
        translate(idle[2], 3, 1),
        rotate(translate(idle[3], -1, 0), 1.2),
    ])
    write(unit, "fortify_stance", [
        translate(idle[0], 0, 1),
        brightness(translate(idle[1], 1, 2), 0.96),
        brightness(translate(idle[2], -1, 2), 1.04),
        translate(idle[3], 0, 1),
    ])
    write(unit, "fortify_idle", [
        idle[0],
        brightness(idle[1], 1.03),
        brightness(idle[2], 0.97),
        idle[3],
    ])


def main() -> None:
    repair_g28()
    repair_g31()
    repair_g32()


if __name__ == "__main__":
    main()
