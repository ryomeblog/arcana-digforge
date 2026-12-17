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
    for i, base in enumerate(ref_frames('G27_sun_disk_backdrop_base_sheet.png')):
        out = base.copy()
        overlay = blank()
        d = ImageDraw.Draw(overlay)
        rot = i * 18
        # Broad rotating wedges read as light moving across the face, without forming letter-like arc fragments.
        for band in range(3):
            start = rot + band * 120
            d.pieslice((cx - 59, cy - 59, cx + 59, cy + 59), start=start, end=start + 42, fill=(255, 250, 175, 54))
            d.pieslice((cx - 59, cy - 59, cx + 59, cy + 59), start=start + 170, end=start + 205, fill=(151, 67, 5, 48))
        # One continuous spiral-like highlight and a lower-right shade restore volume.
        for rr, wd, aa in [(23, 6, 70), (40, 7, 82), (54, 6, 88)]:
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), start=rot + 18, end=rot + 116, fill=(255, 246, 165, aa), width=wd)
        d.arc((cx - 56, cy - 56, cx + 56, cy + 56), start=18, end=108, fill=(128, 48, 0, 72), width=14)
        d.ellipse((cx - 28, cy - 39, cx + 17, cy + 1), fill=(255, 255, 210, 34))
        soft = overlay.filter(ImageFilter.GaussianBlur(2.2))
        mask = Image.new('L', (C, C), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse((cx - 61, cy - 61, cx + 61, cy + 61), fill=235)
        mask = mask.filter(ImageFilter.GaussianBlur(2))
        clipped = Image.composite(soft, blank(), mask)
        out.alpha_composite(clipped)
        bloom = overlay.filter(ImageFilter.GaussianBlur(8))
        arr = np.array(bloom)
        arr[:, :, 3] = (arr[:, :, 3] * 0.20).astype(np.uint8)
        bloom = Image.fromarray(arr, 'RGBA')
        out.alpha_composite(bloom)
        # Crisp outer ray tips rotate faster than the surface shading, making the motion readable even in a still frame sequence.
        rd = ImageDraw.Draw(out)
        for band in range(6):
            a = math.radians(rot * 2.0 + band * 60.0)
            x0 = cx + math.cos(a) * 61.0
            y0 = cy + math.sin(a) * 61.0
            x1 = cx + math.cos(a) * 78.0
            y1 = cy + math.sin(a) * 78.0
            rd.line((x0, y0, x1, y1), fill=(255, 244, 145, 118), width=5)
            x2 = cx + math.cos(a) * 82.0
            y2 = cy + math.sin(a) * 82.0
            rd.line((x1, y1, x2, y2), fill=(255, 255, 210, 72), width=2)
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

def spawn_column():
    refs = ref_frames('G50_spawn_descend_column_base_sheet.png')
    frames = []
    ys = [68, 88, 112, 139, 166, 166]
    scales = [1.08, 1.14, 1.22, 1.30, 1.36, 1.28]
    for i, ref in enumerate(refs):
        progress = [0.34, 0.50, 0.68, 0.86, 1.0, 1.0][i]
        fade = [0.88, 0.96, 1.0, 1.0, 0.92, 0.42][i]
        out = beam_layer(progress, fade, i + 3)
        extracted = extract_machine(ref)
        d = ImageDraw.Draw(out)
        if extracted:
            mach, _mx, _my = extracted
            sc = scales[i]
            nw = max(4, int(mach.width * sc))
            nh = max(4, int(mach.height * sc))
            mach = mach.resize((nw, nh), Image.Resampling.LANCZOS)
            if i == 5:
                mach.putalpha(mach.getchannel('A').point(lambda v: v * 52 // 100))
            # Dark rim first, then the extracted machine itself; this keeps the silhouette readable inside white light.
            rim = mach.filter(ImageFilter.GaussianBlur(1.4))
            arr = np.array(rim)
            arr[:, :, 0:3] = np.array([35, 22, 14], dtype=np.uint8)
            arr[:, :, 3] = (arr[:, :, 3] * 0.45).astype(np.uint8)
            rim = Image.fromarray(arr, 'RGBA')
            x = int(128 - nw / 2)
            y = int(ys[i] - nh / 2)
            out.alpha_composite(rim, (x, y))
            out.alpha_composite(mach, (x, y))
            # Bright halo behind the descending silhouette.
            halo = blank()
            hd = ImageDraw.Draw(halo)
            hd.ellipse((128 - nw * 0.62, ys[i] - nh * 0.46, 128 + nw * 0.62, ys[i] + nh * 0.46), outline=(255, 244, 190, int(115 * fade)), width=3)
            halo = halo.filter(ImageFilter.GaussianBlur(1.2))
            out.alpha_composite(halo)
        if i >= 3:
            impact = blank()
            idr = ImageDraw.Draw(impact)
            p = (i - 2) / 3.0
            idr.ellipse((128 - 48 - 34 * p, 215 - 8 - 5 * p, 128 + 48 + 34 * p, 215 + 8 + 5 * p), fill=(255, 220, 130, int(55 * fade)))
            idr.ellipse((128 - 64 - 42 * p, 221 - 7 - 4 * p, 128 + 64 + 42 * p, 221 + 7 + 4 * p), outline=(255, 245, 190, int(115 * fade)), width=3)
            impact = impact.filter(ImageFilter.GaussianBlur(3))
            out.alpha_composite(impact)
        frames.append(out)
    save(FX / 'G50_spawn_descend_column_sheet.png', frames)

if __name__ == '__main__':
    orb()
    sun_disk()
    spawn_column()
    print('DF-FX-06 material repairs complete')
