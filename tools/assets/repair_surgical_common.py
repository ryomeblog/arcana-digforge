"""外科的シート修復の共通ヘルパー。strip(_work/unit_actions/<U>/<motion>_sheet.png)を直接編集する。"""
import numpy as np
from PIL import Image


def load_strip(path):
    img = Image.open(path).convert("RGBA")
    fw = img.width // 4
    return img, fw, [img.crop((f * fw, 0, (f + 1) * fw, img.height)) for f in range(4)]


def save_strip(path, frames):
    fw, h = frames[0].width, frames[0].height
    out = Image.new("RGBA", (fw * 4, h), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        out.paste(fr, (i * fw, 0), fr)
    out.save(path)


def alpha_bbox_arr(arr):
    a = arr[:, :, 3] > 30
    ys, xs = np.nonzero(a)
    if len(ys) == 0:
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def scale_content(frame, factor, anchor_bottom=True):
    """セル内のコンテンツをfactor倍し、下端中央(または中央)にアンカーして再配置する。"""
    arr = np.asarray(frame)
    box = alpha_bbox_arr(arr)
    if box is None:
        return frame
    x0, y0, x1, y1 = box
    content = frame.crop((x0, y0, x1, y1))
    nw = max(1, int(content.width * factor))
    nh = max(1, int(content.height * factor))
    content = content.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    if anchor_bottom:
        nx = (frame.width - nw) // 2
        ny = frame.height - nh - (frame.height - y1)  # 下端の余白を維持
    else:
        nx = (frame.width - nw) // 2
        ny = (frame.height - nh) // 2
    nx = max(0, min(frame.width - nw, nx))
    ny = max(0, min(frame.height - nh, ny))
    out.alpha_composite(content, (nx, ny))
    return out


def shift_content(frame, dx, dy):
    out = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    arr = np.asarray(frame)
    box = alpha_bbox_arr(arr)
    if box is None:
        return frame
    x0, y0, x1, y1 = box
    content = frame.crop((x0, y0, x1, y1))
    nx = x0 + dx
    ny = y0 + dy
    nx = max(0, min(frame.width - content.width, nx))
    ny = max(0, min(frame.height - content.height, ny))
    out.alpha_composite(content, (nx, ny))
    return out


def blend_frames(fa, fb, ratio=0.5):
    """2フレームをアルファ考慮でクロスフェード合成(サイズ同一前提)。"""
    a = np.asarray(fa).astype(np.float32)
    b = np.asarray(fb).astype(np.float32)
    out = a * (1 - ratio) + b * ratio
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def remove_small_components(frame, min_area_ratio=0.006):
    """最大コンポーネント以外で面積が小さいものを除去する。"""
    import cv2
    arr = np.asarray(frame).copy()
    alpha = (arr[:, :, 3] > 30).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    if n < 2:
        return frame
    areas = stats[1:, 4]
    largest = int(areas.max())
    min_area = max(largest * min_area_ratio, frame.width * frame.height * 0.0005)
    for i in range(1, n):
        if stats[i, 4] < min_area or stats[i, 4] < largest * 0.02:
            arr[labels == i] = (0, 0, 0, 0)
    return Image.fromarray(arr, "RGBA")
