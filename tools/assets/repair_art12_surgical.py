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

def sparkles(out, colors, count=80, seed=1, yr=(35, 220), xr=(45, 210)):
    r = random.Random(seed)
    d = ImageDraw.Draw(out)
    for _ in range(count):
        x = r.randint(*xr)
        y = r.randint(*yr)
        s = r.choice((1, 1, 2, 2, 3))
        c = r.choice(colors)
        a = r.randint(90, 220)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(*c, a))
        if s >= 2:
            d.line((x - s * 2, y, x + s * 2, y), fill=(*c, a // 2))
    return out

def smooth_noise(seed):
    rng = np.random.default_rng(seed)
    arr = (rng.random((32, 32), dtype=np.float32) * 255).astype(np.uint8)
    im = Image.fromarray(arr, 'L').resize((CELL, CELL), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    n = np.asarray(im, dtype=np.float32) / 255.0
    lo, hi = np.percentile(n, (2, 98))
    return np.clip((n - lo) / max(0.001, hi - lo), 0.0, 1.0)

def transformed_base(src, scale_y=1.0, scale_x=1.0, alpha=255, bottom=238):
    box = src.getchannel('A').getbbox()
    out = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    if not box:
        return out
    x0, y0, x1, y1 = box
    cr = src.crop(box)
    nw = max(8, int((x1 - x0) * scale_x))
    nh = max(8, int((y1 - y0) * scale_y))
    cr = cr.resize((nw, nh), Image.Resampling.LANCZOS)
    cr.putalpha(cr.getchannel('A').point(lambda v: v * alpha // 255))
    out.alpha_composite(cr, ((CELL - nw) // 2, bottom - nh))
    return out

def dissolve(src, progress, seed, scale_y=1.0, scale_x=1.0, alpha=255, bottom=238, low_bias=0.75):
    base = transformed_base(src, scale_y, scale_x, alpha, bottom)
    a = np.array(base).copy()
    noise = smooth_noise(seed)
    yy = np.arange(CELL, dtype=np.float32)[:, None] / float(CELL - 1)
    threshold = progress * (0.45 + low_bias * yy)
    remove = noise < threshold
    a[:, :, 3] = np.where(remove, 0, a[:, :, 3]).astype(np.uint8)
    return Image.fromarray(a, 'RGBA')

def particle_cloud(colors, count, seed, bottom=238, width=150, height=72, alpha=115):
    out = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    r = random.Random(seed)
    d = ImageDraw.Draw(out)
    cx = CELL // 2
    for _ in range(count):
        x = int(cx + r.gauss(0, width * 0.34))
        y = int(bottom - height * 0.45 + r.gauss(0, height * 0.25))
        if x < 12 or x >= CELL - 12 or y < 20 or y >= bottom + 4:
            continue
        s = r.choice((2, 2, 3, 3, 4, 5))
        c = r.choice(colors)
        a = r.randint(max(30, alpha - 65), alpha + 75)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(*c, min(235, a)))
        if s >= 2 and r.random() < 0.45:
            d.line((x - s * 2, y, x + s * 2, y), fill=(*c, min(180, a // 2)))
    return out

def residue_pool(colors, seed, alpha=45):
    out = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    r = random.Random(seed)
    d = ImageDraw.Draw(out)
    for i in range(7):
        cx = 128 + r.randint(-42, 42)
        cy = 232 + r.randint(-5, 3)
        rx = r.randint(14, 34)
        ry = r.randint(4, 9)
        c = r.choice(colors)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(*c, alpha + r.randint(-12, 18)))
    return out.filter(ImageFilter.GaussianBlur(3))

def death_frames(src, seed, colors, first_progress, mid_progress, mid_squash, final_particles):
    first = dissolve(src, first_progress, seed, 0.94, 0.97, 205, 240)
    sparkles(first, colors, 34, seed + 11, (105, 232), (42, 214))
    mid = dissolve(src, mid_progress, seed, mid_squash, 1.08, 176, 238)
    sparkles(mid, colors, 62, seed + 12, (80, 232), (38, 218))
    final = residue_pool(colors, seed + 20, 32)
    final = particle_cloud(colors, final_particles, seed + 21, 238, 156, 82, 190)
    final.alpha_composite(residue_pool(colors, seed + 20, 42))
    return first, mid, final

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

def spawn_terminal(idle_src):
    out = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    out.alpha_composite(idle_src)
    sparkles(out, [(255, 180, 230), (160, 240, 255), (255, 255, 255)], 18, 3531, (35, 210), (45, 210))
    return out

def fix_g34():
    p, im = load('G34')
    src = cell(im, 4, 0)
    colors = [(190, 20, 45), (255, 120, 150), (255, 230, 230), (95, 20, 38)]
    first, mid, final = death_frames(src, 341, colors, 0.27, 0.40, 0.76, 100)
    put(im, 4, 1, first)
    put(im, 4, 2, mid)
    put(im, 4, 3, final)
    im.save(p)

def fix_g35():
    p, im = load('G35')
    src = cell(im, 5, 0)
    colors = [(255, 180, 230), (160, 240, 255), (255, 255, 255), (255, 230, 130)]
    first, mid, final = death_frames(src, 351, colors, 0.24, 0.36, 0.76, 100)
    put(im, 5, 1, first)
    put(im, 5, 2, mid)
    put(im, 5, 3, final)
    # spawn: particles/faint apparition ->半透明 -> opaque, and the terminal frame must land at idle scale/ground.
    full = cell(im, 6, 2)
    first_spawn = apparition(full, 34, 0.90)
    sparkles(first_spawn, colors, 105, 1351, (35, 224))
    put(im, 6, 0, first_spawn)
    second = apparition(full, 135, 0.96)
    sparkles(second, colors, 70, 135, (35, 220))
    put(im, 6, 1, second)
    put(im, 6, 3, spawn_terminal(cell(im, 0, 0)))
    # buff: replace the hard white dome with a soft cone of light, preserving the character.
    base = cell(im, 3, 0)
    put(im, 3, 1, buff_cell(base, 352, 82, 0.92))
    put(im, 3, 2, buff_cell(base, 353, 108, 1.08))
    im.save(p)

if __name__ == '__main__':
    fix_g34()
    fix_g35()
    print('repaired G34/G35')
