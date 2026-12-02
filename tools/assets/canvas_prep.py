"""カンプ内の @@name@@ を集め、_work/raw/name.png があればアップロード用に縮小して up3/ に置く。
--apply map.json で @@name@@ を /_blob/<id> に置き換える。"""
import json, os, re, sys
from pathlib import Path
from PIL import Image

# CANVAS_DIR：Claude Design の公開用フォルダ（project/ に *.dc.html）。既定はリポジトリの控え docs/design を project とみなす
CANVAS = Path(os.environ.get("CANVAS_DIR", Path(__file__).resolve().parents[2] / "_work" / "canvas"))
PROJ = CANVAS / "project" if (CANVAS / "project").exists() else Path(__file__).resolve().parents[2] / "docs" / "design"
RAW = Path(r"C:\Users\homeb\godot\arcana-digforge\_work\raw")
UP = CANVAS / "up3"
MAP = CANVAS / "blobmap.json"
EXTRA = {"coin": CANVAS / "coin.png"}  # coin.png は過去にカンプ用に用意したもの


def tokens() -> set[str]:
    s = set()
    for f in PROJ.glob("*.dc.html"):
        s |= set(re.findall(r"@@([A-Za-z0-9_]+)@@", f.read_text(encoding="utf-8")))
    return s


def prep() -> None:
    UP.mkdir(exist_ok=True)
    done = json.loads(MAP.read_text(encoding="utf-8")) if MAP.exists() else {}
    ready, missing = [], []
    for t in sorted(tokens()):
        if t in done:
            continue
        src = EXTRA.get(t, RAW / f"{t}.png")
        if not src.exists():
            missing.append(t)
            continue
        im = Image.open(src).convert("RGBA")
        if not t.startswith("room_"):
            bb = im.getchannel("A").getbbox()
            if bb:
                im = im.crop(bb)
        lim = 1152 if t.startswith("room_") else 512
        im.thumbnail((lim, lim), Image.LANCZOS)
        out = UP / f"{t}.png"
        if t.startswith("room_"):
            im.convert("RGB").save(UP / f"{t}.jpg", quality=88)
            out = UP / f"{t}.jpg"
        else:
            im.save(out, optimize=True)
        ready.append(str(out))
    print(json.dumps({"ready": ready, "missing": missing}, ensure_ascii=False, indent=1))


def apply() -> None:
    done = json.loads(MAP.read_text(encoding="utf-8"))
    for f in PROJ.glob("*.dc.html"):
        s = f.read_text(encoding="utf-8")
        n = re.sub(r"@@([A-Za-z0-9_]+)@@", lambda m: done.get(m.group(1), m.group(0)), s)
        if n != s:
            f.write_text(n, encoding="utf-8")
            print("updated", f.name)


if __name__ == "__main__":
    apply() if "--apply" in sys.argv else prep()
