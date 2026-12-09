"""Bake available raw illustrations into the paths defined by asset_plan.py."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageOps

from asset_plan import ROOT, assets, output_paths, write_asset_list

RAW = ROOT / "_work" / "raw"
RIGS = ROOT / "_work" / "rig"


def load(path: Path) -> Image.Image:
    with Image.open(path) as image:
        if image.format != "PNG":
            raise ValueError(f"Expected PNG: {path.name}")
        return image.convert("RGBA")


def save(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".png.tmp")
    image.save(temp, format="PNG", optimize=True)
    temp.replace(path)


def bounds(image: Image.Image) -> tuple[int, int, int, int]:
    alpha = image.getchannel("A")
    box = alpha.point(lambda value: 255 if value > 24 else 0).getbbox()
    if not box or alpha.getextrema()[0] >= 24:
        raise ValueError("Expected visible art on a transparent background")
    return box


def center_art(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    left, top, right, bottom = bounds(image)
    if left == 0 or top == 0 or right == image.width or bottom == image.height:
        raise ValueError("Illustration touches source canvas edge")
    art = image.crop((left, top, right, bottom))
    art.thumbnail((round(size[0] * 0.9), round(size[1] * 0.9)), Image.Resampling.LANCZOS)
    result = Image.new("RGBA", size)
    result.alpha_composite(art, ((size[0] - art.width) // 2, (size[1] - art.height) // 2))
    return result


def stage_image(image: Image.Image, size: tuple[int, int], near: bool) -> Image.Image:
    if not near:
        return ImageOps.fit(image, size, method=Image.Resampling.LANCZOS, centering=(0.5, 1.0))
    width, height = image.size
    lane_top = bounds(image)[1]
    crop_height = min(height, round(width * size[1] / size[0]))
    top = min(max(0, lane_top - round(0.72 * crop_height)), height - crop_height)
    return image.crop((0, top, width, top + crop_height)).resize(size, Image.Resampling.LANCZOS)


def fixed_canvas(images: list[Image.Image]) -> None:
    # まとめ生成では codex が縮めずに保存する（1254px など）。縦横比が同じならキャンバスごと同じ大きさにそろえる
    # （キャンバス全体を同じ倍率で縮めるので、キーフレーム間の位置合わせは崩れない）
    w0, h0 = images[0].size
    for i, image in enumerate(images):
        if image.size != (w0, h0) and abs(image.size[0] * h0 - image.size[1] * w0) <= max(w0, h0) // 100:
            images[i] = image.resize((w0, h0), Image.Resampling.LANCZOS)
    if any(image.size != images[0].size for image in images):
        raise ValueError("Related frames must use the same source canvas")
    for image in images:
        bounds(image)


def write_sheet(path: Path, size: tuple[int, int], clips: dict, *, ground: tuple[float, float] | None = None) -> None:
    width, height = size
    columns = min(8, max(len(clip["frames"]) for clip in clips.values()))
    frames = [frame for clip in clips.values() for frame in clip["frames"]]
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGBA", (columns * width, rows * height))
    for index, frame in enumerate(frames):
        sheet.alpha_composite(frame, (index % columns * width, index // columns * height))
    metadata = {"cell_width": width, "cell_height": height, "columns": columns, "animations": {}}
    if ground is not None:
        metadata["ground"] = ground
    start = 0
    for name, clip in clips.items():
        count = len(clip["frames"])
        metadata["animations"][name] = {"start": start, "frames": count, "fps": clip["fps"]}
        if "impact_frame" in clip:
            metadata["animations"][name]["impact_frame"] = clip["impact_frame"]
        start += count
    save(sheet, path)
    path.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def build_rig(item: dict, output: Path, size: tuple[int, int]) -> bool:
    prefix = item["asset_id"].removesuffix("_sheet")
    rig = RIGS / prefix
    names = ("mole_idle", "mole_dig", "mole_rest", "mole_cheer") if prefix.startswith("mole") else (
        "idle", "walk", "attack", "hurt", "ko"
    )
    if not all((rig / f"{name}.json").is_file() and (rig / f"{name}_sheet.png").is_file() for name in names):
        return False
    clips = {}
    ground = None
    for name in names:
        meta = json.loads((rig / f"{name}.json").read_text(encoding="utf-8"))
        sheet = load(rig / f"{name}_sheet.png")
        cell = meta["size"]
        if meta["frames"] < 24 or sheet.size != (cell * meta["frames"], cell):
            raise ValueError(f"Invalid rig sheet dimensions or frame count: {name}")
        origin = tuple(round(point * dimension / cell, 2) for point, dimension in zip(meta["ground"], size, strict=True))
        if ground is not None and origin != ground:
            raise ValueError(f"Rig clips must share the same ground pivot: {name}")
        ground = origin
        frames = [sheet.crop((i * cell, 0, (i + 1) * cell, cell)).resize(size, Image.Resampling.LANCZOS)
                  for i in range(meta["frames"])]
        clips[name.removeprefix("mole_")] = {**meta, "frames": frames}
    write_sheet(output, size, clips, ground=ground)
    return True


def build(item: dict) -> tuple[int, int]:
    outputs = output_paths(item["path"])
    source_paths = [RAW / f"{key}.png" for key in item["sources"].split()]
    match = re.search(r"(\d+)x(\d+)", item["size"])
    size = tuple(map(int, match.groups())) if match else None
    if item["tool"] == "カットアウト":
        return int(build_rig(item, outputs[0], size)), 1

    if "スプライトシート" in item["format"]:
        if not all(path.is_file() for path in source_paths):
            return 0, 1
        images = [load(path) for path in source_paths]
        fixed_canvas(images)
        frames = [ImageOps.contain(image, size, method=Image.Resampling.LANCZOS) for image in images]
        if any(frame.size != size for frame in frames):
            raise ValueError("Sheet source aspect ratio differs from the declared frame size")
        write_sheet(outputs[0], size, {"default": {"frames": frames, "fps": 12}})
        return 1, 1

    image_pairs = [(load(src), dst) for src, dst in zip(source_paths, outputs, strict=True) if src.is_file()]
    if item["format"] == "PNG x3" and image_pairs:
        fixed_canvas([image for image, _ in image_pairs])
    for image, output in image_pairs:
        if item["category"] == "背景/戦闘":
            image = stage_image(image, size, output.stem.endswith("_near"))
        elif item["category"] in ("背景/採掘所", "背景/メニュー") or item["asset_id"] == "gacha_backdrop":
            image = ImageOps.fit(image, size, method=Image.Resampling.LANCZOS, centering=(0.5, 1.0))
        elif item["format"] == "PNG x3" or item["asset_id"] in {"base_lodge", "app_icon"}:
            image = image.resize(size, Image.Resampling.LANCZOS)
        elif size:
            image = center_art(image, size)
        else:
            image.thumbnail((768, 768), Image.Resampling.LANCZOS)
        save(image, output)
    return len(image_pairs), len(outputs)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default="", help="Build asset IDs beginning with this prefix")
    args = parser.parse_args()
    written = pending = errors = 0
    for item in assets:
        if not item["sources"] or not item["asset_id"].startswith(args.only):
            continue
        try:
            done, total = build(item)
            written += done
            pending += total - done
        except (OSError, ValueError, KeyError) as error:
            print(f"{item['asset_id']}: {error}")
            errors += 1
    write_asset_list()
    print(f"Written: {written}, awaiting sources: {pending}, invalid: {errors}")
    return int(errors > 0)


if __name__ == "__main__":
    raise SystemExit(main())
