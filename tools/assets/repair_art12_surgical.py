from pathlib import Path
import random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
CELL = 256

def load(u):
    p = ROOT / 'assets/images/golems' / f'{u}_sheet.png'
    return p, Image.open(p).convert('RGBA')

def cell(im, row, col):
    return im.crop((col * CELL, row * CELL, (col + 1) * CELL, (row + 1) * CELL))

def put(im, row, col, c):
    im.paste(c, (col * CELL, row * CELL))

def collapsed(src, scale_y=0.58, alpha=165, bottom=238):
    box = src.getchannel('A').getbbox()
    out = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    if not box:
        return out
    x0, y0, x1, y1 = box
    cr = src.crop(box)
    nh = max(12, int((y1 - y0) * scale_y))
    nw = max(12, int((x1 - x0) * 1.04))
    cr = cr.resize((nw, nh), Image.Resampling.LANCZOS)
    cr.putalpha(cr.getchannel('A').point(lambda v: v * alpha // 255))
    out.alpha_composite(cr, ((CELL - nw) // 2, bottom - nh))
    return out

def sparkles(out, colors, count=80, seed=1, yr=(35, 220)):
    r = random.Random(seed)
    d = ImageDraw.Draw(out)
    for _ in range(count):
        x = r.randint(45, 210)
        y = r.randint(*yr)
        s = r.choice((1, 1, 2, 2, 3))
        c = r.choice(colors)
        a = r.randint(90, 220)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(*c, a))
        if s >= 2:
            d.line((x - s * 2, y, x + s * 2, y), fill=(*c, a // 2))
    return out

def dissolve_lower(c, y_start=168, strength=0.55, seed=1):
    a = np.array(c).copy()
    rng = np.random.default_rng(seed)
    noise = rng.random((CELL, CELL), dtype=np.float32)
    yy = np.arange(CELL, dtype=np.float32)[:, None]
    t = np.clip((yy - y_start) / 55.0, 0, 1)
    keep = 1.0 - strength * t * (0.45 + 0.55 * noise)
    a[:, :, 3] = (a[:, :, 3].astype(np.float32) * keep).astype(np.uint8)
    return Image.fromarray(a, 'RGBA')

def apparition(src, alpha=45, scale=0.94):
    box = src.getchannel('A').getbbox()
    out = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    if not box:
        return out
    cr = src.crop(box)
    cr = cr.resize((int(cr.width * scale), int(cr.height * scale)), Image.Resampling.LANCZOS)
    cr.putalpha(cr.getchannel('A').point(lambda v: v * alpha // 255))
    out.alpha_composite(cr, ((CELL - cr.width) // 2, 226 - cr.height))
    return out

def light_cone(seed, intensity=90, spread=1.0):
    layer = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for y in range(28, 232):
        t = (y - 28) / 204.0
        half = (9 + 63 * t) * spread
        a = int(intensity * (0.38 + 0.62 * t))
        x0 = int(128 - half)
        x1 = int(128 + half)
        d.line((x0, y, x1, y), fill=(255, 246, 205, a))
    layer = layer.filter(ImageFilter.GaussianBlur(11))
    glow = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((62, 70, 194, 236), fill=(255, 238, 180, intensity // 3))
    glow = glow.filter(ImageFilter.GaussianBlur(24))
    layer.alpha_composite(glow)
    return layer

def buff_cell(base, seed, intensity, spread):
    out = light_cone(seed, intensity, spread)
    out.alpha_composite(base)
    return out

def fix_g34():
    p, im = load('G34')
    # death: make the boot/coat stage partly dissolve and ground the final residue.
    mid = dissolve_lower(cell(im, 4, 2), 170, 0.48, 341)
    sparkles(mid, [(190, 20, 45), (255, 120, 150), (255, 230, 230)], 28, 341, (120, 218))
    put(im, 4, 2, mid)
    final = collapsed(cell(im, 4, 2), 0.55, 175, 238)
    sparkles(final, [(190, 20, 45), (255, 120, 150), (255, 230, 230), (40, 0, 10)], 95, 34, (45, 215))
    put(im, 4, 3, final)
    im.save(p)

def fix_g35():
    p, im = load('G35')
    # death: dissolve the boot-heavy middle frame and keep the terminal as particles/residue.
    mid = dissolve_lower(cell(im, 5, 2), 158, 0.62, 351)
    sparkles(mid, [(255, 180, 230), (160, 240, 255), (255, 255, 255)], 42, 351, (95, 218))
    put(im, 5, 2, mid)
    final = collapsed(cell(im, 5, 2), 0.42, 92, 238)
    sparkles(final, [(255, 180, 230), (160, 240, 255), (255, 255, 255), (255, 230, 130)], 125, 35, (25, 215))
    put(im, 5, 3, final)
    # spawn: particles/faint apparition ->半透明 -> opaque, rather than blinking opaque->transparent->opaque.
    src = cell(im, 6, 2)
    first = apparition(src, 34, 0.90)
    sparkles(first, [(255, 180, 230), (160, 240, 255), (255, 255, 255)], 105, 1351, (35, 224))
    put(im, 6, 0, first)
    second = apparition(src, 135, 0.96)
    sparkles(second, [(255, 180, 230), (160, 240, 255), (255, 255, 255)], 70, 135, (35, 220))
    put(im, 6, 1, second)
    # buff: replace the hard white dome with a soft cone of light, preserving the character.
    base = cell(im, 3, 0)
    put(im, 3, 1, buff_cell(base, 352, 82, 0.92))
    put(im, 3, 2, buff_cell(base, 353, 108, 1.08))
    im.save(p)

if __name__ == '__main__':
    fix_g34()
    fix_g35()
    print('repaired G34/G35')
