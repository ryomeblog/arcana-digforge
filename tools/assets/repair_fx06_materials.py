"""DF-FX-06 material repairs: denser charge orb, shaded sun disk, wider descent column."""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[2]
FX = ROOT / 'assets/images/fx/golems'
REF = ROOT / 'tools/assets/references'
C = 256

def blank():
    return Image.new('RGBA', (C, C), (0, 0, 0, 0))

def save(path, frames):
    out = Image.new('RGBA', (C * len(frames), C), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * C, 0))
    out.save(path)

def ref_frames(name):
    im = Image.open(REF / name).convert('RGBA')
    return [im.crop((i * C, 0, (i + 1) * C, C)).copy() for i in range(im.width // C)]

def orb():
    frames = []
    for i, base in enumerate(ref_frames('G09_crystal_orb_charge_base_sheet.png')):
        # The generated crystal is already well-shaped; increase saturation/contrast and put the hot core behind it.
        base = ImageEnhance.Color(base).enhance(1.42)
        base = ImageEnhance.Contrast(base).enhance(1.14)
        arr = np.array(base).astype(np.float32)
        vis = arr[:, :, 3] > 0
        arr[:, :, 0][vis] = np.clip(arr[:, :, 0][vis] * 0.78 + 18, 0, 255)
        arr[:, :, 1][vis] = np.clip(arr[:, :, 1][vis] * 1.08 + 18, 0, 255)
        arr[:, :, 2][vis] = np.clip(arr[:, :, 2][vis] * 1.22 + 32, 0, 255)
        arr[:, :, 3][vis] = np.clip(arr[:, :, 3][vis] * 1.18, 0, 255)
        base = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        out = blank()
        glow = blank()
        gd = ImageDraw.Draw(glow)
        gd.ellipse((58, 58, 198, 198), fill=(45, 190, 255, 58))
        gd.ellipse((78, 78, 178, 178), fill=(120, 230, 255, 54))
        gd.ellipse((101, 101, 155, 155), fill=(225, 252, 255, 76))
        glow = glow.filter(ImageFilter.GaussianBlur(10))
        out.alpha_composite(glow)
        out.alpha_composite(base)
        d = ImageDraw.Draw(out)
        cx = cy = 128
        # Compact star glint and dense inward sparks; the faceted orb itself remains visible.
        d.line((cx - 21, cy, cx + 21, cy), fill=(255, 255, 255, 176), width=3)
        d.line((cx, cy - 21, cx, cy + 21), fill=(255, 255, 255, 132), width=2)
        d.ellipse((117, 117, 139, 139), fill=(210, 250, 255, 158))
        for k in range(16):
            a = math.tau * k / 16.0 + i * 0.31
            r = 76 + 10 * math.sin(k * 1.7 + i)
            x = cx + math.cos(a) * r
            y = cy + math.sin(a) * r
            ln = 5 + (k % 3)
            col = (170, 240, 255, 155 + (k % 2) * 55)
            d.line((x - math.cos(a) * ln, y - math.sin(a) * ln, x + math.cos(a) * ln, y + math.sin(a) * ln), fill=col, width=2)
            if k % 4 == 0:
                d.line((x - 3, y, x + 3, y), fill=(255, 255, 255, 160), width=1)
                d.line((x, y - 3, x, y + 3), fill=(255, 255, 255, 160), width=1)
        frames.append(out)
    save(FX / 'G09_crystal_orb_charge_sheet.png', frames)

def sun_disk():
    frames = []
    cx = cy = 128
    yy, xx = np.indices((C, C))
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    for i, base in enumerate(ref_frames('G27_sun_disk_backdrop_base_sheet.png')):
        # Re-fill the disk interior with an opaque radial gradient. This removes tiny
        # transparent/generated slits that otherwise read as green or cyan foreign lines.
        gradient = np.zeros((C, C, 4), dtype=np.uint8)
        inside = dist <= 59.0
        radial = np.clip(dist / 59.0, 0.0, 1.0)
        vertical = np.clip((yy - (cy - 59.0)) / 118.0, 0.0, 1.0)
        rr = 255.0 - 28.0 * radial - 10.0 * vertical
        gg = 219.0 - 78.0 * radial - 31.0 * vertical
        bb = 78.0 - 42.0 * radial - 20.0 * vertical
        gradient[:, :, 0] = np.clip(rr, 0, 255).astype(np.uint8)
        gradient[:, :, 1] = np.clip(gg, 0, 255).astype(np.uint8)
        gradient[:, :, 2] = np.clip(bb, 0, 255).astype(np.uint8)
        gradient[:, :, 3] = np.where(inside, 255, 0).astype(np.uint8)
        out = Image.fromarray(gradient, 'RGBA')
        out.alpha_composite(base)

        # Broad curved light/shade bands rotate over the surface. They are deliberately
        # thick enough to remain visible at normal battle zoom.
        overlay = blank()
        d = ImageDraw.Draw(overlay)
        rot = i * 28.0
        for band, (radius, width, alpha) in enumerate([(22, 6, 78), (39, 8, 84), (53, 7, 76)]):
            start_angle = rot + band * 97.0
            d.arc((cx - radius, cy - radius, cx + radius, cy + radius),
                  start=start_angle, end=start_angle + 64.0,
                  fill=(255, 249, 174, alpha), width=width)
            d.arc((cx - radius, cy - radius, cx + radius, cy + radius),
                  start=start_angle + 151.0, end=start_angle + 198.0,
                  fill=(143, 53, 0, alpha - 16), width=width)
        # Permanent volume: upper-left gloss and lower-right crescent shadow.
        d.arc((cx - 49, cy - 49, cx + 49, cy + 49), start=194, end=294, fill=(255, 255, 214, 92), width=10)
        d.arc((cx - 51, cy - 51, cx + 51, cy + 51), start=18, end=112, fill=(125, 41, 0, 84), width=10)
        d.ellipse((cx - 34, cy - 43, cx + 4, cy - 2), fill=(255, 255, 218, 38))
        soft = overlay.filter(ImageFilter.GaussianBlur(1.15))
        mask = Image.new('L', (C, C), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse((cx - 59, cy - 59, cx + 59, cy + 59), fill=255)
        clipped = Image.composite(soft, blank(), mask)
        out.alpha_composite(clipped)

        # A subtle warm bloom only inside the face; it must not wash the bands away.
        bloom = clipped.filter(ImageFilter.GaussianBlur(5))
        arr = np.array(bloom)
        arr[:, :, 3] = (arr[:, :, 3] * 0.16).astype(np.uint8)
        out.alpha_composite(Image.fromarray(arr, 'RGBA'))

        frames.append(out)
    save(FX / 'G27_sun_disk_backdrop_sheet.png', frames)


def extract_machine(base):
    arr = np.array(base)
    rgb = arr[:, :, :3].astype(np.float32)
    alpha = arr[:, :, 3]
    yy, xx = np.indices((C, C))
    mask = (alpha > 24) & (rgb.mean(axis=2) < 154) & (xx > 78) & (xx < 178) & (yy > 12) & (yy < 232)
    ys, xs = np.where(mask)
    if len(xs) < 20:
        return None
    # Ignore the long thin fade streak in the final keyframe by concentrating around the densest vertical region.
    hist = np.bincount(ys, minlength=C)
    center_y = int(np.argmax(np.convolve(hist, np.ones(18, dtype=np.int32), mode='same')))
    mask &= np.abs(yy - center_y) < 58
    ys, xs = np.where(mask)
    if len(xs) < 20:
        return None
    x0, x1 = max(0, int(xs.min()) - 4), min(C, int(xs.max()) + 5)
    y0, y1 = max(0, int(ys.min()) - 4), min(C, int(ys.max()) + 5)
    src = np.array(base.crop((x0, y0, x1, y1)))
    m = mask[y0:y1, x0:x1]
    src[:, :, 3] = np.where(m, src[:, :, 3], 0).astype(np.uint8)
    cut = Image.fromarray(src, 'RGBA')
    return cut, (x0 + x1) * 0.5, (y0 + y1) * 0.5

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def beam_layer(progress, fade, seed):
    layer = blank()
    d = ImageDraw.Draw(layer)
    top = -10
    bottom = 66 + progress * 166
    cx = 128
    # Wide outer pillar, warm middle pillar and coherent white core. The bottom is rounded rather than a rocket capsule.
    for y in range(top, int(bottom) + 1):
        t = clamp((y - top) / max(1.0, bottom - top), 0.0, 1.0)
        outer = 30 + 22 * t + 3 * math.sin(y * 0.025 + seed)
        middle = outer * 0.74
        core = outer * 0.43
        edge_fade = min(1.0, (bottom - y) / 24.0 + 0.35)
        aouter = int(43 * fade * edge_fade)
        amid = int(88 * fade * edge_fade)
        acore = int(160 * fade * edge_fade)
        d.line((cx - outer, y, cx + outer, y), fill=(255, 194, 80, aouter))
        d.line((cx - middle, y, cx + middle, y), fill=(255, 226, 145, amid))
        d.line((cx - core, y, cx + core, y), fill=(255, 255, 246, acore))
    # Descending rings inside the pillar make the direction of travel readable.
    for n in range(5):
        y = 34 + ((n * 43 + seed * 19) % max(1, int(bottom - 20)))
        if y > bottom - 5:
            continue
        w = 34 + 13 * math.sin(y * 0.04)
        d.ellipse((cx - w, y - 5, cx + w, y + 5), outline=(255, 255, 230, int(78 * fade)), width=2)
    soft = layer.filter(ImageFilter.GaussianBlur(7))
    soft.alpha_composite(layer)
    return soft

def machine_sprite():
    """Canonical G50 machine cutout, scaled for use inside the descent pillar."""
    portrait = Image.open(ROOT / 'assets/images/golems/G50_portrait.png').convert('RGBA')
    arr = np.array(portrait)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 24)
    if len(xs) == 0:
        return None
    # Keep the spear and armored body, but crop the rear blade-wing fan.
    # At effect size the fan otherwise merges into a circular dragon-like silhouette instead of a machine.
    cut = portrait.crop((10, 48, 310, 462))
    arr = np.array(cut)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 24)
    x0, x1 = max(0, int(xs.min()) - 3), min(cut.width, int(xs.max()) + 4)
    y0, y1 = max(0, int(ys.min()) - 3), min(cut.height, int(ys.max()) + 4)
    cut = cut.crop((x0, y0, x1, y1))
    target_h = 112
    target_w = max(1, round(cut.width * target_h / cut.height))
    return cut.resize((target_w, target_h), Image.Resampling.LANCZOS)


def tinted_machine(machine, fade):
    """High-contrast warm machine with a dark outline, readable inside white light."""
    mach = machine.copy()
    mach = ImageEnhance.Contrast(mach).enhance(1.30)
    mach = ImageEnhance.Color(mach).enhance(1.12)
    arr = np.array(mach).astype(np.float32)
    visible = arr[:, :, 3] > 0
    # Keep the white/gold/cyan machine materials recognizable, only dimming them enough
    # to sit inside the beam instead of pasted over it.
    arr[:, :, 0:3][visible] = np.clip(arr[:, :, 0:3][visible] * 0.88, 0, 255)
    arr[:, :, 3][visible] *= 0.95 * fade
    mach = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')

    alpha = mach.getchannel('A')
    outline_alpha = alpha.filter(ImageFilter.MaxFilter(7)).point(lambda v: int(v * 0.72 * fade))
    outline = Image.new('RGBA', mach.size, (38, 20, 10, 0))
    outline.putalpha(outline_alpha)
    out = Image.new('RGBA', mach.size, (0, 0, 0, 0))
    out.alpha_composite(outline)
    out.alpha_composite(mach)
    return out


def descent_beam_layer(progress, fade, seed):
    layer = blank()
    d = ImageDraw.Draw(layer)
    top = -8
    bottom = 116 + progress * 106
    cx = 128
    # Straight-edged continuous pillar. No capsule outline or transparent dome ring.
    for y in range(top, int(bottom) + 1):
        t = clamp((y - top) / max(1.0, bottom - top), 0.0, 1.0)
        outer = 57 + 1.4 * math.sin(y * 0.055 + seed)
        middle = outer * 0.76
        core = outer * 0.49
        edge_fade = min(1.0, (bottom - y) / 20.0 + 0.45)
        d.line((cx - outer, y, cx + outer, y), fill=(255, 184, 64, int(58 * fade * edge_fade)))
        d.line((cx - middle, y, cx + middle, y), fill=(255, 220, 126, int(112 * fade * edge_fade)))
        d.line((cx - core, y, cx + core, y), fill=(255, 255, 245, int(196 * fade * edge_fade)))
    # Short horizontal energy bands stay inside the pillar, so they read as downward flow
    # rather than as the rim of a transparent bubble.
    for n in range(7):
        y = 8 + ((n * 37 + seed * 23) % max(1, int(bottom - 8)))
        if y > bottom - 8:
            continue
        t = clamp(y / max(1.0, bottom), 0.0, 1.0)
        half = 31 + 15 * t
        width = 2 if n % 2 else 3
        d.line((cx - half, y, cx + half, y), fill=(255, 255, 229, int(90 * fade)), width=width)
        d.line((cx - half * 0.62, y + 4, cx + half * 0.62, y + 4), fill=(255, 205, 92, int(64 * fade)), width=1)
    soft = layer.filter(ImageFilter.GaussianBlur(4))
    soft.alpha_composite(layer)
    return soft


def spawn_column():
    frames = []
    machine = machine_sprite()
    ys = [58, 82, 110, 142, 177, 177]
    scales = [0.82, 0.88, 0.95, 1.02, 1.08, 1.08]
    for i in range(6):
        progress = [0.34, 0.50, 0.68, 0.86, 1.0, 1.0][i]
        fade = [0.90, 0.96, 1.0, 1.0, 0.94, 0.36][i]
        out = descent_beam_layer(progress, fade, i + 3)
        if machine:
            scale = scales[i]
            nw = max(4, int(machine.width * scale))
            nh = max(4, int(machine.height * scale))
            mach = machine.resize((nw, nh), Image.Resampling.LANCZOS)
            mach = tinted_machine(mach, 1.0 if i < 5 else 0.38)
            x = int(128 - nw / 2)
            y = int(ys[i] - nh / 2)
            out.alpha_composite(mach, (x, y))
        if i >= 4:
            # Grounded landing ring and shock light appears only as the machine lands. It is anchored to the bottom of the pillar,
            # wide enough to remain legible at normal zoom.
            impact = blank()
            idr = ImageDraw.Draw(impact)
            p = clamp((i - 1) / 4.0, 0.0, 1.0)
            ground_y = 222
            rw = 48 + 55 * p
            rh = 7 + 6 * p
            idr.ellipse((128 - rw, ground_y - rh, 128 + rw, ground_y + rh), fill=(255, 190, 70, int(86 * fade)))
            idr.ellipse((128 - rw * 1.12, ground_y - rh * 0.9, 128 + rw * 1.12, ground_y + rh * 0.9), outline=(255, 255, 232, int(205 * fade)), width=4)
            idr.line((128 - rw * 0.72, ground_y, 128 + rw * 0.72, ground_y), fill=(255, 255, 244, int(205 * fade)), width=3)
            idr.line((128 - rw * 0.32, ground_y - 3, 128 + rw * 0.32, ground_y - 3), fill=(255, 255, 255, int(180 * fade)), width=2)
            for side in (-1, 1):
                idr.line((128 + side * rw * 0.42, ground_y - 2, 128 + side * (rw * 0.42 + 12), ground_y - 14 - 7 * p), fill=(255, 235, 150, int(92 * fade)), width=2)
            impact = impact.filter(ImageFilter.GaussianBlur(0.6))
            out.alpha_composite(impact)
        frames.append(out)
    save(FX / 'G50_spawn_descend_column_sheet.png', frames)

if __name__ == '__main__':
    orb()
    sun_disk()
    spawn_column()
    print('DF-FX-06 material repairs complete')
