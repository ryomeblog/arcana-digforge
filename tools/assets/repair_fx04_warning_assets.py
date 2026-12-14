"""Small asset corrections found during the DF-FX-04 warning triage."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def multiply_alpha(relative: str, factor: float) -> None:
    path = ROOT / relative
    data = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    data[:, :, 3] = np.clip(data[:, :, 3] * factor, 0, 255)
    Image.fromarray(data.astype(np.uint8), "RGBA").save(path)


def scale_content(relative: str, factor: float, alpha_factor: float = 1.0) -> None:
    path = ROOT / relative
    sheet = Image.open(path).convert("RGBA")
    cell = 256
    for index in range(sheet.width // cell):
        frame = sheet.crop((index * cell, 0, (index + 1) * cell, cell))
        data = np.asarray(frame)
        visible = data[:, :, 3] > 20
        if not visible.any():
            continue
        ys, xs = np.where(visible)
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        obj = frame.crop(box)
        width = max(1, round(obj.width * factor))
        height = max(1, round(obj.height * factor))
        obj = obj.resize((width, height), Image.Resampling.LANCZOS)
        if alpha_factor != 1.0:
            obj_data = np.asarray(obj).astype(np.float32)
            obj_data[:, :, 3] = np.clip(obj_data[:, :, 3] * alpha_factor, 0, 255)
            obj = Image.fromarray(obj_data.astype(np.uint8), "RGBA")
        out = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        center_x = (box[0] + box[2]) // 2
        bottom = box[3]
        x = min(max(center_x - width // 2, 0), cell - width)
        y = min(max(bottom - height, 0), cell - height)
        out.alpha_composite(obj, (x, y))
        sheet.paste(out, (index * cell, 0), out)
    sheet.save(path)


def main() -> None:
    multiply_alpha("assets/images/fx/golems/G39_moonlight_motes_sheet.png", 1.08)
    scale_content("assets/images/fx/golems/G04_iron_ground_shudder_sheet.png", 1.35, 1.04)
    scale_content("assets/images/fx/golems/G08_counter_spike_flash_sheet.png", 1.30, 1.04)
    scale_content("assets/images/fx/golems/G49_regen_crystal_bloom_sheet.png", 1.40, 1.04)


if __name__ == "__main__":
    main()
