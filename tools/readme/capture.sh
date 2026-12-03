#!/usr/bin/env bash
# README 用の画像・GIF を作り直す（docs/readme/）。
# 使い方: bash tools/readme/capture.sh <作業ディレクトリ>
# すべて --fresh で起動するので、本来のセーブデータには触れない。Python + Pillow が必要。
set -eu
G="${G:-/c/Users/homeb/Downloads/Godot_v4.7.1-stable_win64.exe/Godot_v4.7.1-stable_win64_console.exe}"
W="${1:?作業ディレクトリを指定}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/docs/readme"
HERE="$ROOT/tools/readme"
mkdir -p "$W" "$OUT"
cd "$ROOT"

LINEUP=G30,G27,G22,G33,G04,G10
UR=G47,G42,G45,G46,G48,G38,G28,G26,G43,G49

# 1) 各メニュー画面
"$G" --path . -- --fresh --gold=5000000 --lineup=$LINEUP --moles=4 --speed=2 --shot="$W/menus" --wait=12 \
	--menu=mole,mine,team,items,shop,forge,fusion,gacha,dex,settings,stage,assign,rebirth
# 2) 常駐帯（戦闘〜勝利）と採掘の連続撮影
"$G" --path . -- --fresh --gold=128500 --lineup=$LINEUP --moles=4 --speed=1 --shot="$W/hero" --wait=16 --burst=140
# 3) 高レアのゴーレム
"$G" --path . -- --fresh --gold=128500 --lineup=$UR --moles=4 --speed=1 --shot="$W/ur" --wait=13 --burst=110
# 4) モグラの休憩所
"$G" --path . -- --fresh --gold=128500 --lineup=$LINEUP --moles=4 --rest --speed=2 --shot="$W/rest" --wait=18 --burst=120
# 5) ガチャ（10連と1回）
"$G" --path . -- --fresh --gold=500000 --seed=7 --pull=10 --menu=gacha --shot="$W/g10" --wait=2
"$G" --path . -- --fresh --gold=500000 --seed=6 --pull=1 --menu=gacha --shot="$W/g1" --wait=2

# GIF（burst は約 0.17 秒間隔 → 170ms で実時間再生）
python "$HERE/mkgif.py" "$OUT/hero.gif" "$W/hero/burst_*.png" 12 141 1 none 1200 170 255
python "$HERE/mkgif.py" "$OUT/mining.gif" "$W/hero/burst_*.png" 0 70 1 1345,34,1920,232 0 170 255
python "$HERE/mkgif.py" "$OUT/battle_ur.gif" "$W/ur/burst_*.png" 0 86 1 0,34,1340,232 1000 170 255
python "$HERE/mkgif.py" "$OUT/rest.gif" "$W/rest/burst_*.png" 0 66 1 0,34,900,232 0 170 255
python "$HERE/gachagif.py" "$W/g10" "$OUT/gacha_10.gif" 720
python "$HERE/gachagif.py" "$W/g1" "$OUT/gacha_1.gif" 720

# 静止画（JPEG）
python - "$W" "$OUT" <<'EOF'
import sys, glob, os
from PIL import Image
w, out = sys.argv[1], sys.argv[2]
for f in glob.glob(os.path.join(w, "menus", "menu_*.png")):
	n = os.path.basename(f)[5:-4]
	Image.open(f).convert("RGB").save(os.path.join(out, f"menu_{n}.jpg"), quality=90, optimize=True, progressive=True)
Image.open(os.path.join(w, "hero", "burst_80.png")).convert("RGB").save(os.path.join(out, "strip.jpg"), quality=92, optimize=True)
EOF
du -sh "$OUT"
