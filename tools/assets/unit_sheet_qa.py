"""Generate per-cell contact sheets and simple alpha statistics for unit animation sheets."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]


def sheet_paths(unit_id: str) -> tuple[Path, Path]:
    folder = "golems" if unit_id.startswith("G") else "enemies"
    image = ROOT / "assets" / "images" / folder / f"{unit_id}_sheet.png"
    meta = image.with_suffix(".json")
    return image, meta


def load_sheet(unit_id: str) -> tuple[Image.Image, dict]:
    image_path, meta_path = sheet_paths(unit_id)
    if not image_path.exists():
        raise FileNotFoundError(image_path)
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    return Image.open(image_path).convert("RGBA"), meta


def frame_at(sheet: Image.Image, meta: dict, index: int) -> Image.Image:
    cell_w = int(meta.get("cell_width", 256))
    cell_h = int(meta.get("cell_height", cell_w))
    columns = int(meta.get("columns", max(1, sheet.width // cell_w)))
    x = (index % columns) * cell_w
    y = (index // columns) * cell_h
    return sheet.crop((x, y, x + cell_w, y + cell_h))


def alpha_stats(frame: Image.Image) -> dict:
    alpha = np.asarray(frame.convert("RGBA"))[:, :, 3]
    visible_mask = alpha > 30
    visible = alpha[visible_mask]
    return {
        "occupancy": round(float(visible_mask.mean()), 4),
        "mean_alpha": round(float(visible.mean()), 1) if len(visible) else 0.0,
        "edge_contact": {
            "top": int(visible_mask[0, :].sum()),
            "bottom": int(visible_mask[-1, :].sum()),
            "left": int(visible_mask[:, 0].sum()),
            "right": int(visible_mask[:, -1].sum()),
        },
    }


def paste_cell(canvas: Image.Image, frame: Image.Image, xy: tuple[int, int], size: int) -> None:
    thumb = frame.resize((size, size), Image.Resampling.LANCZOS)
    canvas.paste(thumb, xy, thumb)


def write_all_frames(unit_id: str, out_dir: Path, thumb: int) -> Path:
    sheet, meta = load_sheet(unit_id)
    animations = meta.get("animations", {})
    if not animations:
        raise ValueError(f"{unit_id}: animations metadata is missing")
    label_h = 28
    width = thumb * 4 + 20
    height = (thumb + label_h) * len(animations) + 12
    canvas = Image.new("RGB", (width, height), (32, 32, 32))
    draw = ImageDraw.Draw(canvas)
    stats: dict[str, list[dict]] = {}
    for row, (name, anim) in enumerate(sorted(animations.items(), key=lambda item: item[1].get("start", 0))):
        y = 8 + row * (thumb + label_h)
        draw.text((8, y), name, fill=(255, 235, 120))
        start = int(anim.get("start", 0))
        count = int(anim.get("frames", 4))
        row_stats = []
        for column in range(count):
            frame = frame_at(sheet, meta, start + column)
            row_stats.append(alpha_stats(frame))
            x = 8 + column * thumb
            green = Image.new("RGB", (thumb, thumb), (42, 118, 48))
            paste_cell(green, frame, (0, 0), thumb)
            canvas.paste(green, (x, y + label_h))
        stats[name] = row_stats
    out_dir.mkdir(parents=True, exist_ok=True)
    output = out_dir / f"{unit_id}_all_frames.png"
    canvas.save(output)
    (out_dir / f"{unit_id}_qa.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    return output


def write_final_frames(unit_ids: list[str], out_dir: Path, thumb: int) -> Path:
    entries: list[tuple[str, str, Image.Image]] = []
    for unit_id in unit_ids:
        sheet, meta = load_sheet(unit_id)
        for name, anim in sorted(meta.get("animations", {}).items(), key=lambda item: item[1].get("start", 0)):
            start = int(anim.get("start", 0))
            count = int(anim.get("frames", 4))
            entries.append((unit_id, name, frame_at(sheet, meta, start + count - 1)))
    columns = 5
    label_h = 30
    rows = (len(entries) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * thumb, rows * (thumb + label_h)), (32, 32, 32))
    draw = ImageDraw.Draw(canvas)
    for index, (unit_id, name, frame) in enumerate(entries):
        x = (index % columns) * thumb
        y = (index // columns) * (thumb + label_h)
        draw.text((x + 4, y + 3), f"{unit_id} {name}", fill=(255, 235, 120))
        green = Image.new("RGB", (thumb, thumb), (42, 118, 48))
        paste_cell(green, frame, (0, 0), thumb)
        canvas.paste(green, (x, y + label_h))
    out_dir.mkdir(parents=True, exist_ok=True)
    output = out_dir / "final_frames_contact.png"
    canvas.save(output)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("units", nargs="+", help="unit ids such as G23 or E01")
    parser.add_argument("--out", default=str(ROOT / "_work" / "qa" / "unit_sheets"))
    parser.add_argument("--thumb", type=int, default=192)
    parser.add_argument("--final-only", action="store_true", help="only write the cross-unit final-frame contact sheet")
    args = parser.parse_args()
    out_dir = Path(args.out)
    if not args.final_only:
        for unit_id in args.units:
            print(write_all_frames(unit_id, out_dir, args.thumb))
    print(write_final_frames(args.units, out_dir, args.thumb))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
