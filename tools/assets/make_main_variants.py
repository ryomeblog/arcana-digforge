"""Main.dc.html から常駐メイン画面の派生（休憩・勝利・ボス出現）を作る。"""
from pathlib import Path

import os
P = Path(os.environ.get("CANVAS_DIR", Path(__file__).resolve().parents[2] / "_work" / "canvas")) / "project"  # 公開用フォルダ（環境変数 CANVAS_DIR）
src = (P / "Main.dc.html").read_text(encoding="utf-8")

# ナビのリンク先を新しい画面に
for label, href in [("ショップ", "Shop.dc.html"), ("製作所", "Forge.dc.html"), ("合成", "Fusion.dc.html"), ("図鑑", "Dex.dc.html"), ("設定", "Settings.dc.html")]:
    src = src.replace("{ label: '%s', href: '#'" % label, "{ label: '%s', href: '%s'" % (label, href))
(P / "Main.dc.html").write_text(src, encoding="utf-8")

BATTLE_START = '<div style="position: relative; width: 1344px; height: 100%; overflow: hidden; border-right: 4px solid #120c07">'
SLOTS = '<div style="position: absolute; left: 50%; bottom: 6px; transform: translateX(-50%); display: flex; gap: 6px">'
i0 = src.index(BATTLE_START) + len(BATTLE_START)
i1 = src.index(SLOTS)
battle_inner = src[i0:i1]


def variant(name: str, title: str, inner: str, extra_repl=()) -> None:
    s = src[:i0] + inner + src[i1:]
    s = s.replace("<title>常駐メイン画面</title>", f"<title>{title}</title>")
    for a, b in extra_repl:
        assert a in s, a[:50]
        s = s.replace(a, b)
    (P / name).write_text(s, encoding="utf-8")
    print("wrote", name)


# ---------- 休憩ステージ ----------
rest = '''
<img src="/_blob/24415613b222541ceae78d37b0a2d79a" alt="" style="position: absolute; left: 0; top: -150px; width: 1344px; height: 378px; object-fit: cover">
<div style="position: absolute; inset: 0; background: linear-gradient(rgba(255,214,150,0.12), transparent 50%)"></div>
<img src="/_blob/df071fdcf4f1da752b8bf53d171f0796" alt="モグラの休憩所" style="position: absolute; left: 8px; bottom: 30px; height: 176px">
<img src="/_blob/c555dfefb57716d3b76f2bff6f7b090e" alt="自陣（鍛造炉）" style="position: absolute; right: 2px; bottom: 30px; height: 176px">

<div style="position: absolute; left: 150px; bottom: 40px; width: 88px; display: flex; flex-direction: column; align-items: center">
<div style="font: 900 18px 'M PLUS Rounded 1c', sans-serif; color: #8fe07a; text-shadow: 0 2px 0 #000, 0 0 6px #000; margin-bottom: 2px">+5%</div>
<div style="width: 70px; height: 6px; border-radius: 3px; background: rgba(0,0,0,0.75); overflow: hidden"><div style="width: 54%; height: 100%; background: linear-gradient(90deg, #7fd0ff, #c8f0ff)"></div></div>
<img src="/_blob/7300b81bc195b8fea6ec09970e7f2395" alt="ハナ" style="width: 84px; transform: scaleX(-1)">
</div>
<div style="position: absolute; left: 236px; bottom: 40px; width: 88px; display: flex; flex-direction: column; align-items: center">
<div style="width: 70px; height: 6px; border-radius: 3px; background: rgba(0,0,0,0.75); overflow: hidden; margin-top: 24px"><div style="width: 31%; height: 100%; background: linear-gradient(90deg, #7fd0ff, #c8f0ff)"></div></div>
<img src="/_blob/c447ea79b6fee9fe263f0b11587c8a9a" alt="ジン" style="width: 84px; transform: scaleX(-1)">
</div>
<svg style="position: absolute; left: 212px; bottom: 74px" width="34" height="44" viewBox="0 0 34 44" aria-hidden="true"><path d="M10 20c-3-4 3-6 0-10M17 18c-3-4 3-6 0-10M24 20c-3-4 3-6 0-10" fill="none" stroke="rgba(255,255,255,0.7)" stroke-width="2" stroke-linecap="round"/><path d="M5 24h24l-3 14H8z" fill="#f7ecd2" stroke="#6e4a10" stroke-width="2"/><path d="M29 27c5 0 5 7 0 7" fill="none" stroke="#6e4a10" stroke-width="2"/></svg>

<img src="@@golem_tea_carry@@" alt="お茶を運ぶゴーレム" style="position: absolute; left: 470px; bottom: 40px; width: 96px">
<img src="@@golem_tea_carry@@" alt="お茶を運ぶゴーレム" style="position: absolute; left: 820px; bottom: 40px; width: 96px">
<div style="position: absolute; left: 456px; bottom: 140px; padding: 2px 10px; border-radius: 999px; background: rgba(0,0,0,0.72); font-weight: 800; font-size: 11px; white-space: nowrap">ハナへ差し入れ ｜ あと2秒</div>

<div style="position: absolute; left: 10px; top: 8px; display: flex; align-items: center; gap: 8px; padding: 6px 12px; border-radius: 10px; background: rgba(0,0,0,0.72); border: 1px solid #000">
<span style="font-weight: 900; font-size: 13px; color: #9fe0ff">休憩中 2体</span>
<span style="font-weight: 800; font-size: 12px; color: #bfae8c">自然回復 満タンまで約6分</span>
</div>
<div style="position: absolute; left: 50%; top: 8px; transform: translateX(-50%); padding: 4px 16px; border-radius: 999px; background: rgba(0,0,0,0.72); font-weight: 800; font-size: 13px; white-space: nowrap">モグラの休憩所 ｜ 敵は出ません</div>
<button style="position: absolute; right: 10px; top: 8px; height: 30px; padding: 0 14px; border-radius: 15px; border: 2px solid #2f5d8a; border-bottom-width: 4px; background: linear-gradient(#9fe0ff, #3a8fd0); color: #fff; font: 900 12px 'M PLUS Rounded 1c', sans-serif; text-shadow: 0 1px 0 #1d4a70">休憩させるモグラ</button>
'''
variant("MainRest.dc.html", "常駐メイン画面（休憩ステージ）", rest, [
    ("S1 草原の侵攻", "休憩所"),
    ('{{m.name}} Lv.{{m.lv}}', '{{m.label}}'),
    ('<img src="{{m.img}}" alt="{{m.name}}" style="width: 92px; margin-bottom: -4px">', '<img src="{{m.img}}" alt="{{m.name}}" style="width: 92px; margin-bottom: -4px; opacity: {{m.op}}">'),
    ("{ name: 'ゴンタ', lv: 120, hp: '62%'", "{ op: 1, label: 'ゴンタ Lv.120', name: 'ゴンタ', lv: 120, hp: '62%'"),
    ("{ name: 'モモ', lv: 85, hp: '35%'", "{ op: 1, label: 'モモ Lv.85', name: 'モモ', lv: 85, hp: '35%'"),
    ("{ name: 'テツ', lv: 64, hp: '88%'", "{ op: 1, label: 'テツ Lv.64', name: 'テツ', lv: 64, hp: '88%'"),
    ("{ name: 'ハナ', lv: 12, hp: '97%'", "{ op: 0, label: '空き（ハナは休憩中）', name: 'ハナ', lv: 12, hp: '0%'"),
])

# ---------- 勝利 ----------
victory = battle_inner.replace('/_blob/c284cdb93f1eb11c3ed53ecf80150fda" alt="敵陣"', '@@base_enemy_S01_destroyed@@" alt="敵陣（破壊）"')
victory = victory.replace('<div style="position: absolute; left: 300px; top: 96px;', '<div style="display: none;').replace('<div style="position: absolute; left: 248px; top: 70px;', '<div style="display: none;')
victory = victory.replace('<img src="/_blob/72dd09f2a02dc4901ad732600cb41338" alt="スライム" style="position: absolute; left: 236px; bottom: 44px; width: 70px">', '')
victory = victory.replace('<img src="/_blob/6e311af8015806b5f554b23c6abe6ab0" alt="洞窟ネズミ" style="position: absolute; left: 330px; bottom: 44px; width: 74px">', '')
victory = victory.replace('<img src="/_blob/7bf93708961ce4c0c9500d7ba17b4f9a" alt="キングスライム" style="position: absolute; left: 150px; bottom: 40px; width: 118px">', '')
victory = victory.replace('<div style="width: 62%; height: 100%; background: linear-gradient(#ff9a8a, #c8453a)"></div>', '<div style="width: 0%; height: 100%"></div>').replace("<span>1,240 / 2,000</span>", "<span>0 / 2,000</span>")
victory = victory.replace("周回 18 ｜ ボス出現中", "周回 18 ｜ クリア")
victory += '''
<div style="position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(255,214,120,0.25), rgba(10,7,4,0.6) 70%)"></div>
<svg style="position: absolute; left: 50%; top: 92px; transform: translate(-50%, -50%)" width="760" height="300" viewBox="-380 -150 760 300" aria-hidden="true"><g fill="rgba(255,230,150,0.22)"><path d="M0 0L-30 -150L30 -150Z"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(24)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(48)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(72)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(96)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(264)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(288)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(312)"/><path d="M0 0L-30 -150L30 -150Z" transform="rotate(336)"/></g></svg>
<img src="@@ui_banner_victory@@" alt="" style="position: absolute; left: 50%; top: -18px; width: 440px; transform: translateX(-50%)">
<div style="position: absolute; left: 50%; top: 52px; transform: translateX(-50%); font: 900 44px 'M PLUS Rounded 1c', sans-serif; color: #fff7d0; letter-spacing: 0.12em; text-shadow: 0 3px 0 #8a5a10, 0 0 18px rgba(255,200,80,0.9)">勝利！</div>
<div style="position: absolute; left: 50%; top: 118px; transform: translateX(-50%); display: flex; gap: 8px; padding: 8px 12px; border-radius: 14px; background: rgba(10,7,4,0.85); border: 2px solid #c9a24a; box-shadow: 0 6px 20px rgba(0,0,0,0.6)">
<sc-for list="{{rewards}}" as="r" hint-placeholder-count="5">
<div style="position: relative; width: 70px; height: 70px; border-radius: 10px; border: 2px solid {{r.border}}; background: {{r.bg}}; box-sizing: border-box">
<img src="{{r.icon}}" alt="{{r.name}}" style="position: absolute; left: 50%; top: 2px; width: 50px; transform: translateX(-50%)">
<div style="position: absolute; left: 0; right: 0; bottom: 1px; text-align: center; font-weight: 900; font-size: 12px; text-shadow: 0 1px 2px #000">{{r.n}}</div>
<sc-if value="{{r.isNew}}" hint-placeholder-val="{{ false }}"><div style="position: absolute; right: -6px; top: -8px; padding: 0 6px; border-radius: 6px; background: linear-gradient(#ff8a7a, #c8453a); font-weight: 900; font-size: 10px; color: #fff">NEW</div></sc-if>
</div>
</sc-for>
</div>
<div style="position: absolute; left: 50%; bottom: 72px; transform: translateX(-50%); padding: 2px 14px; border-radius: 999px; background: rgba(0,0,0,0.7); font-weight: 800; font-size: 12px; white-space: nowrap">3秒後に次の周回へ</div>
'''
variant("MainVictory.dc.html", "常駐メイン画面（勝利・報酬）", victory, [
    ("    return {\n      slots: [", "    return {\n      rewards: [\n        { name: 'ゴールド', icon: '@@coin@@', n: '+100', border: '#c9a24a', bg: 'radial-gradient(rgba(255,214,120,0.35), #2b2016)', isNew: false },\n        { name: '草原の鍛造片', icon: '@@icon_F01@@', n: '×1', border: '#5a4430', bg: 'radial-gradient(rgba(255,255,255,0.12), #2b2016)', isNew: false },\n        { name: 'アイアンのコア', icon: '@@icon_C04@@', n: '×1', border: '#5a4430', bg: 'radial-gradient(rgba(255,255,255,0.12), #2b2016)', isNew: false },\n        { name: '草原の転生石', icon: '@@icon_R01@@', n: '×1', border: '#5aa0f0', bg: 'radial-gradient(rgba(90,160,240,0.35), #2b2016)', isNew: false },\n        { name: '疾風のツルハシ', icon: '@@icon_SP02@@', n: 'レア', border: '#ffd45c', bg: 'radial-gradient(rgba(255,212,92,0.5), #2b2016)', isNew: true }\n      ],\n      slots: ["),
])

# ---------- ボス出現 ----------
boss = battle_inner + '''
<div style="position: absolute; inset: 0; background: radial-gradient(ellipse at 30% 60%, transparent 30%, rgba(120,0,0,0.45) 80%)"></div>
<div style="position: absolute; left: 0; right: 0; top: 74px; height: 70px; background: linear-gradient(90deg, transparent, rgba(150,10,10,0.85) 15%, rgba(150,10,10,0.85) 85%, transparent); border-top: 2px solid #ffb0a0; border-bottom: 2px solid #ffb0a0"></div>
<div style="position: absolute; left: 0; right: 0; top: 80px; height: 10px; background: repeating-linear-gradient(-45deg, #ffd45c 0 10px, #1a0a06 10px 20px); opacity: 0.85"></div>
<div style="position: absolute; left: 0; right: 0; top: 128px; height: 10px; background: repeating-linear-gradient(-45deg, #ffd45c 0 10px, #1a0a06 10px 20px); opacity: 0.85"></div>
<img src="@@ui_banner_boss@@" alt="" style="position: absolute; left: 50%; top: 40px; width: 300px; transform: translateX(-50%); opacity: 0.9">
<div style="position: absolute; left: 50%; top: 88px; transform: translateX(-50%); font: 900 34px 'M PLUS Rounded 1c', sans-serif; color: #fff; letter-spacing: 0.2em; text-shadow: 0 3px 0 #5a0a06, 0 0 16px rgba(255,80,60,0.9); white-space: nowrap">WARNING</div>
<div style="position: absolute; left: 150px; top: 150px; padding: 2px 12px; border-radius: 8px; background: rgba(90,10,6,0.9); border: 2px solid #ff8a7a; font-weight: 900; font-size: 14px; white-space: nowrap">ボス キングスライム 出現！</div>
<div style="position: absolute; left: 140px; bottom: 34px; width: 140px; height: 26px; border-radius: 50%; background: radial-gradient(rgba(255,60,40,0.7), transparent 70%)"></div>
'''
boss = boss.replace('alt="キングスライム" style="position: absolute; left: 150px; bottom: 40px; width: 118px"', 'alt="キングスライム" style="position: absolute; left: 140px; bottom: 40px; width: 140px; filter: drop-shadow(0 0 10px rgba(255,60,40,0.9))"')
boss = boss.replace("周回 18 ｜ ボス出現中", "周回 18 ｜ 敵陣の体力が半分を切った")
variant("MainBoss.dc.html", "常駐メイン画面（ボス出現）", boss)
