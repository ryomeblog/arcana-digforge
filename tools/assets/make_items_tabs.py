"""アイテム画面の「鉱石」「素材」タブのカンプを作る。"""
import json
from pathlib import Path

ROOT = Path(r"C:\Users\homeb\godot\arcana-digforge")
import os
P = Path(os.environ.get("CANVAS_DIR", Path(__file__).resolve().parents[2] / "_work" / "canvas")) / "project"  # 公開用フォルダ（環境変数 CANVAS_DIR）
ores = json.loads((ROOT / "data/ores.json").read_text(encoding="utf-8"))
stages = json.loads((ROOT / "data/stages.json").read_text(encoding="utf-8"))
golems = {g["id"]: g for g in json.loads((ROOT / "data/golems.json").read_text(encoding="utf-8"))}
short = {s["id"]: s["name"].replace("の侵攻", "").replace("街道", "街道") for s in stages}

HEAD = '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>%(title)s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;700;800;900&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#ffd45c}a:hover{color:#fff0b8}
</style>
</helmet>
<div style="width: 1160px; height: 640px; box-sizing: border-box; display: flex; flex-direction: column; border-radius: 18px; border: 3px solid #c9a24a; background: linear-gradient(#33251a, #1f160e); box-shadow: inset 0 0 0 2px #5a4020, 0 20px 50px rgba(0,0,0,0.6); font-family: 'M PLUS Rounded 1c', sans-serif; color: #f7ecd2; overflow: hidden">
<div style="height: 56px; display: flex; align-items: center; gap: 12px; padding: 0 14px; background: linear-gradient(#4a3524, #2c1f14); border-bottom: 2px solid #120c07; box-sizing: border-box">
<div style="padding: 4px 22px; border-radius: 10px; border: 2px solid #7d5c25; background: linear-gradient(#ffe7a3, #d9a843); color: #3a2405; font-weight: 900; font-size: 19px; box-shadow: 0 3px 0 #5a3f14">アイテム</div>
<div style="flex: 1"></div>
<button aria-label="閉じる" style="width: 38px; height: 36px; border-radius: 50%%; border: 2px solid #5a1a14; border-bottom-width: 4px; background: linear-gradient(#ff8a7a, #c8453a)"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
</div>
<div style="display: flex; gap: 4px; padding: 8px 14px 0">
<sc-for list="{{tabs}}" as="t" hint-placeholder-count="3">
<button style="height: 36px; padding: 0 22px; border-radius: 12px 12px 0 0; border: 2px solid {{t.border}}; border-bottom: none; background: {{t.bg}}; color: {{t.color}}; font: 900 14px 'M PLUS Rounded 1c', sans-serif">{{t.label}}</button>
</sc-for>
</div>
<div style="flex: 1; display: flex; gap: 12px; padding: 0 12px 12px; min-height: 0">
<div style="flex: 1; display: flex; flex-direction: column; gap: 6px; padding: 10px 12px; border-radius: 0 14px 14px 14px; background: rgba(10,7,4,0.75); box-shadow: inset 0 2px 10px #000; min-height: 0">
<sc-for list="{{groups}}" as="g" hint-placeholder-count="3">
<div style="display: flex; align-items: center; gap: 8px; font-weight: 900; font-size: 12px; color: #e2bb62; letter-spacing: 0.06em">{{g.title}}<span style="font-weight: 700; color: #8c7b5e; letter-spacing: 0">{{g.note}}</span></div>
<div style="display: grid; grid-template-columns: repeat(%(cols)d, minmax(0, 1fr)); gap: 5px">
<sc-for list="{{g.items}}" as="it" hint-placeholder-count="10">
<button aria-label="{{it.name}}" style="position: relative; height: %(cell)dpx; padding: 0; border-radius: 9px; border: {{it.border}}; background: {{it.bg}}; box-sizing: border-box; overflow: hidden; color: #f7ecd2; font-family: 'M PLUS Rounded 1c', sans-serif">
<img src="{{it.icon}}" alt="" style="position: absolute; left: 50%%; top: 2px; height: %(icon)dpx; transform: translateX(-50%%); filter: {{it.filter}}">
<div style="position: absolute; right: 3px; bottom: 1px; font-weight: 900; font-size: 11px; text-shadow: 0 1px 2px #000, 0 0 3px #000">{{it.n}}</div>
</button>
</sc-for>
</div>
</sc-for>
</div>
<div style="width: 300px; display: flex; flex-direction: column; gap: 8px; padding: 14px; border-radius: 14px; background: rgba(10,7,4,0.75); box-shadow: inset 0 2px 10px #000; box-sizing: border-box">
<div style="height: 150px; border-radius: 12px; display: grid; place-items: center; background: radial-gradient(ellipse at 50%% 45%%, {{sel.glow}}, transparent 65%%), linear-gradient(#3a2b1d, #120c07)"><img src="{{sel.icon}}" alt="" style="height: 130px; filter: drop-shadow(0 0 10px {{sel.glow}})"></div>
<div style="display: flex; align-items: baseline; gap: 8px"><span style="font-weight: 900; font-size: 20px">{{sel.name}}</span><span style="font-weight: 900; font-size: 15px; color: #ffd45c">×{{sel.n}}</span></div>
<div style="font-weight: 700; font-size: 12px; line-height: 1.6; color: #e8dcc0">{{sel.desc}}</div>
<sc-for list="{{sel.rows}}" as="r" hint-placeholder-count="2">
<div style="padding: 6px 10px; border-radius: 10px; background: rgba(255,255,255,0.06)"><div style="font-weight: 800; font-size: 10px; color: #bfae8c">{{r.k}}</div><div style="font-weight: 900; font-size: 12px; line-height: 1.5">{{r.v}}</div></div>
</sc-for>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1160,"height":640}}'>
class Component extends DCLogic {
  renderVals() {
    const DATA = %(data)s;
    const chip = (label, on) => ({ label, border: on ? '#6e4a10' : '#5a4430', bg: on ? 'linear-gradient(#ffe08a, #e0a23a)' : '#3a2b1d', color: on ? '#3a2405' : '#bfae8c' });
    return Object.assign({ tabs: [chip('ツルハシ 8', false), chip('鉱石 %(nore)d', %(oreOn)s), chip('素材 %(nmat)d', %(matOn)s)] }, DATA);
  }
}
</script>
</body>
</html>
'''

N = "1px solid #5a4430"
SEL = "3px solid #ffd45c; box-shadow: 0 0 10px rgba(255,212,92,0.6)"
HAS = "radial-gradient(rgba(255,255,255,0.12), #2b2016 75%)"
NONE = "linear-gradient(#241a12, #140e09)"


def cell(token, name, n, sel=False):
    return {"icon": f"@@{token}@@", "name": name, "n": f"{n:,}" if n else "", "border": SEL if sel else N,
            "bg": HAS if n else NONE, "filter": "none" if n else "brightness(0) opacity(0.45)"}


# ---- 鉱石 ----
have = {"O01": 18420, "O02": 9310, "O03": 6544, "O04": 2210, "O05": 1980, "O06": 1504, "O07": 640, "O08": 412, "O09": 380, "O10": 96, "O11": 41, "O12": 12}
tiers = {}
for o in ores:
    tiers.setdefault(o["required_tier"], []).append(o)
items = [cell(f"icon_{o['id']}", o["name"], have.get(o["id"], 0), o["id"] == "O06") for o in ores]
data = {"groups": [{"title": "鉱石", "note": "等級の高いツルハシほど、右の列の鉱石まで掘れます（3種ずつ＝等級1〜10）", "items": items}],
        "sel": {"icon": "@@icon_O06@@", "name": "鉄鉱石", "n": "1,504", "glow": "rgba(200,160,120,0.5)",
                "desc": "黒鉄色のずっしり重い鉱石。等級2以上のツルハシで掘れる。",
                "rows": [{"k": "掘れる場所", "v": "鉄の鉱山・銀の洞窟・黒曜の火山"},
                         {"k": "使い道", "v": "シルバー ×5／ムーン ×5 の生成"}]}}
cnt_ore = sum(1 for o in ores if have.get(o["id"]))
(P / "ItemsOre.dc.html").write_text(HEAD % {"title": "アイテム（鉱石）", "cols": 10, "cell": 70, "icon": 50, "data": json.dumps(data, ensure_ascii=False),
                                           "nore": cnt_ore, "nmat": 23, "oreOn": "true", "matOn": "false"}, encoding="utf-8")

# ---- 素材 ----
F = {1: 37, 2: 12, 3: 4}
R = {1: 23, 2: 3}
C = {1: 3, 2: 4, 3: 1, 4: 5, 5: 2, 6: 1, 8: 2, 9: 1}
frag = [cell(f"icon_F{i:02d}", f"{short[f'S{i:02d}']}の鍛造片", F.get(i, 0), i == 1) for i in range(1, 11)]
reb = [cell(f"icon_R{i:02d}", f"{short[f'S{i:02d}']}の転生石", R.get(i, 0)) for i in range(1, 11)]
core = [cell(f"icon_C{i:02d}", f"{golems[f'G{i:02d}']['name']}のコア", C.get(i, 0)) for i in range(1, 51)]
data = {"groups": [{"title": "鍛造片", "note": "ツルハシの製作・強化", "items": frag},
                   {"title": "転生石", "note": "モグラの転生", "items": reb},
                   {"title": "コア", "note": "ゴーレムの育成（各ゴーレム専用）", "items": core[:20]}],
        "sel": {"icon": "@@icon_F01@@", "name": "草原の鍛造片", "n": "37", "glow": "rgba(160,230,120,0.5)",
                "desc": "草原の侵攻で手に入る、鍛えられた金属片。製作所でツルハシを強化するのに使う。",
                "rows": [{"k": "手に入る場所", "v": "S1 草原の侵攻（クリア報酬 70%・3%）"},
                         {"k": "使い道", "v": "等級1〜4のツルハシの強化（+1ごとに ceil(強化値/10) 個）"}]}}
n_mat = sum(1 for v in list(F.values()) + list(R.values()) + list(C.values()) if v)
(P / "ItemsMat.dc.html").write_text(HEAD % {"title": "アイテム（素材）", "cols": 10, "cell": 56, "icon": 42, "data": json.dumps(data, ensure_ascii=False),
                                           "nore": cnt_ore, "nmat": n_mat, "oreOn": "false", "matOn": "true"}, encoding="utf-8")
print("ok", cnt_ore, n_mat)
