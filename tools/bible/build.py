# -*- coding: utf-8 -*-
from pathlib import Path
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from common import STYLE_SUFFIX, apply_fx_overrides
import part1, part2, part3, part4, part5

ROOT = str(Path(__file__).resolve().parents[2])
masters = {g["id"]: g for g in json.load(open(f"{ROOT}/data/golems.json", encoding="utf-8"))}
visuals = json.load(open(f"{ROOT}/data/visuals.json", encoding="utf-8"))
ORE_NAMES = dict(zip([f"O{i:02d}" for i in range(1, 31)], "石ころ 砂岩 石炭 銅鉱石 錫鉱石 鉄鉱石 銀鉱石 金鉱石 黒曜石 水晶 紅玉 蒼玉 翠玉 魔晶石 ミスリル ハイミスリル 精霊石 竜晶石 アダマンタイト オリハルコン ヒヒイロカネ 星鉄 月光石 太陽石 深淵晶 天界晶 虚空鉱 時空晶 神鋼 創世晶".split()))
SFX = {os.path.splitext(f)[0] for f in os.listdir(f"{ROOT}/assets/audio/sfx") if f.endswith((".wav", ".ogg"))}

designs = part1.G + part2.G + part3.G + part4.G + part5.G
errors = []
out = []
MOVE_IDS = {"walk", "walk_carry", "dash_run", "float_walk", "float_move", "hover_move", "fly"}
for d in designs:
	apply_fx_overrides(d["id"], d["effects"])
	m = masters[d["id"]]
	mids = {x["id"]: x for x in d["motions"]}
	if not (MOVE_IDS & mids.keys()):
		errors.append(f"{d['id']} no move motion")
	if not any(k.startswith("idle") or k.endswith("idle") for k in mids):
		errors.append(f"{d['id']} no idle")
	for mo in d["motions"]:
		k, f = mo["id"], mo["frames"]
		if (k.startswith("idle") or k.endswith("idle")) and f < 24: errors.append(f"{d['id']} {k} <24")
		if k in MOVE_IDS and f < 24: errors.append(f"{d['id']} {k} <24")
		if k == "hurt" and f < 12: errors.append(f"{d['id']} hurt <12")
		if k.startswith("death") and f < 24: errors.append(f"{d['id']} {k} <24")
		if re.match(r"^(attack|heal|buff)_", k) and f < 30: errors.append(f"{d['id']} {k} <30")
		if "hit_frame" in mo and not (0 < mo["hit_frame"] < f): errors.append(f"{d['id']} {k} hit out of range")
		for h in mo.get("hit_frames", []):
			if not (0 < h < f): errors.append(f"{d['id']} {k} hits out of range")
	if not any("hurt" == k for k in mids): errors.append(f"{d['id']} no hurt")
	if not any(k.startswith("death") for k in mids): errors.append(f"{d['id']} no death")
	for e in d["effects"]:
		for s in e["sync"].split(","):
			mid, fr = s.split("@")
			if mid.startswith("on_"):
				continue
			if mid not in mids: errors.append(f"{d['id']} effect {e['id']} sync unknown motion {mid}")
			elif int(fr) >= mids[mid]["frames"]: errors.append(f"{d['id']} effect {e['id']} sync frame {fr} >= {mids[mid]['frames']}")
	for sk in d.get("skills", []):
		if sk["motion"] not in mids: errors.append(f"{d['id']} skill motion {sk['motion']} missing")
	for s in d["sfx"]:
		if not s.startswith("NEW:") and s not in SFX: errors.append(f"{d['id']} sfx {s} missing")
	ore = visuals["golem_ore"][d["id"]]
	rec = collections.OrderedDict()
	rec["id"] = d["id"]; rec["name"] = m["name"]; rec["rarity"] = m["rarity"]; rec["role"] = m["role"]
	rec["ability"] = m["ability_text"]; rec["acquisition"] = m["acquisition"]
	rec["ore"] = ore; rec["ore_name"] = ORE_NAMES[ore]
	rec["archetype"] = d["archetype"]; rec["size"] = d["size"]
	rec["concept_ja"] = d["concept_ja"]
	rec["appearance_en"] = d["appearance_en"] + STYLE_SUFFIX
	rec["palette"] = d["palette"]
	rec["attack"] = d["attack"]
	rec["skills"] = d.get("skills", [])
	rec["parts"] = d["parts"]
	rec["fps"] = 30
	rec["motions"] = d["motions"]
	rec["effects"] = d["effects"]
	rec["sfx"] = d["sfx"]
	out.append(rec)

ids = sorted(r["id"] for r in out)
if ids != [f"G{i:02d}" for i in range(1, 51)]:
	errors.append(f"ids mismatch {ids}")
if len(set(r["id"] for r in out)) != 50:
	errors.append("dup ids")
if errors:
	print("\n".join(errors)); sys.exit(1)
out.sort(key=lambda r: r["id"])

with open(f"{ROOT}/data/golem_designs.json", "w", encoding="utf-8", newline="\n") as f:
	json.dump(out, f, ensure_ascii=False, indent=2)
	f.write("\n")

# ------------------------------------------------------------------ markdown
ARCH_JA = {
	"golem": "素体ゴーレム", "golem_mage": "魔導ゴーレム", "golem_knight": "騎士ゴーレム", "golem_assassin": "刃ゴーレム",
	"golem_titan": "巨神ゴーレム", "swordsman": "剣士", "beauty_maid": "美少女・メイド", "beauty_idol": "美少女・アイドル",
	"dragon": "ドラゴン", "demon": "悪魔", "angel": "天使", "beast": "獣", "phoenix": "神鳥", "knight": "騎士", "mage": "魔導師",
	"machine": "機神・機巧",
}
RAR = ["N", "R", "SR", "SSR", "UR"]
ROLES = ["タンク", "戦士", "メイジ", "ヒーラー", "アサシン", "支援", "万能"]
total_m = sum(len(r["motions"]) for r in out)
total_e = sum(len(r["effects"]) for r in out)
total_f = sum(m["frames"] for r in out for m in r["motions"])
total_new = sum(1 for r in out for s in r["sfx"] if s.startswith("NEW:"))
L = []
w = L.append
w("# ゴーレム・デザインバイブル（全50体）")
w("")
w("> 機械可読版: `data/golem_designs.json`（本書と同内容。画像生成プロンプト・パーツ分割・モーション/演出のフレーム同期を含む）。名前・役割・レアリティ・固有能力・入手方法は `data/golems.json` のとおりで変更していない。")
w("")
w("## 世界観（一文）")
w("")
w("**モグラが掘り出した鉱石は自陣の鍛造炉で「魂の火」を灯され、その鉱石が秘めていた記憶の姿で目覚める——ありふれた石は素朴なゴーレムに、伝説の鉱石ほど剣士・アイドル・竜・魔王といった物語の存在になる。** だから全員の体や武器のどこかに必ず素材鉱石（`ore`）の結晶・金属・光が残っており、倒れると鉱石の欠片・砂・光に還る。")
w("")
w("## レアリティ帯の方針")
w("")
w("|レア|方針|この帯の顔ぶれ|")
w("|---|---|---|")
w("|N|素朴な鉱石のゴーレム。素材感と愛嬌、ずんぐりした2〜2.5頭身。演出は小さく分かりやすく。|ストーン、コッパー、コール、アイアン、ティン、シルバー、ゴールド、オブシディアン、クリスタル、ルビー|")
w("|R|洗練された鉱石の戦士・魔導ゴーレム。装飾・発光・浮遊パーツが加わり、演出に「溜め→本体→着弾→残留」が揃い始める。|サファイア、エメラルド、マナ、ミスリル、ハイミスリル、スピリット、アダマン、オリハルコン、ヒヒイロ、クォーツ|")
w("|SR|人型・魔物が登場。剣士、メイド/アイドル、獣、小悪魔、生きた鎧、機巧人形。登場演出（spawn）を全員に付与。|ブロンズ、フロスト、サンド、マグマ、ムーン、スチール、サンダー、ブラッド、プリズム、フォレスト|")
w("|SSR|ドラゴン・悪魔・伝説級剣士・トップアイドル。空・地面・背景レイヤーを使う大型演出、ブレス・隕石・復活など。|サン、スター、ヴォイド、ドラゴン、セレスティアル、グレイシャー、フェニックス、ルナセージ、ソーラーガード、アストラル|")
w("|UR|神話級。竜帝・魔王・熾天使アイドル・剣聖・巨神・機神。画面の空色を変える、戦場を覆うなど一段上の演出と60f以上の登場演出。|ジェネシス、エクリプス、タイタン、クロノス、アビス、セラフィム、ラグナロク、ネビュラ、エターナル、オメガ|")
w("")
w("美少女キャラクター（メイド・アイドル）は全年齢向け：露出・性的表現なし（ロングスカートや重ね履き、ハイカラー）。かっこよさ・可愛さ・所作で魅せる。モンスターにはしない。")
w("")
w("## アーキタイプ分布")
w("")
arch_c = collections.Counter(r["archetype"] for r in out)
w("|アーキタイプ|体数|" + "|".join(RAR) + "|該当|")
w("|---|---:|" + "---:|" * len(RAR) + "---|")
order = ["golem", "golem_mage", "golem_knight", "golem_assassin", "golem_titan", "beauty_maid", "beauty_idol", "swordsman", "dragon", "phoenix", "demon", "angel", "knight", "beast", "mage", "machine"]
for a in order:
	rs = [r for r in out if r["archetype"] == a]
	if not rs: continue
	cnt = [str(sum(1 for r in rs if r["rarity"] == x) or "") for x in RAR]
	w(f"|{ARCH_JA[a]}（`{a}`）|{len(rs)}|" + "|".join(cnt) + "|" + "、".join(f"{r['id']} {r['name']}" for r in rs) + "|")
w("")
grp = collections.Counter()
for r in out:
	a = r["archetype"]
	g = "ゴーレム系" if a.startswith("golem") else {"beauty_maid": "美少女", "beauty_idol": "美少女"}.get(a, ARCH_JA[a])
	grp[g] += 1
w("大分類：" + " ／ ".join(f"{k} {v}体" for k, v in grp.most_common()))
w("")
w("### 役割 × レアリティ × アーキタイプ")
w("")
w("|役割|" + "|".join(RAR) + "|")
w("|---|" + "---|" * len(RAR))
for role in ROLES:
	cells = []
	for x in RAR:
		rs = [r for r in out if r["role"] == role and r["rarity"] == x]
		cells.append("<br>".join(f"{r['name']}（{ARCH_JA[r['archetype']]}）" for r in rs))
	w(f"|{role}|" + "|".join(cells) + "|")
w("")
w("## 集計")
w("")
w(f"- モーション総数：**{total_m}**（総フレーム {total_f}f、30fps 換算で約 {total_f/30:.0f} 秒分）")
w(f"- 演出（VFX）総数：**{total_e}**")
w(f"- 効果音：既存IDを流用、新規作成が必要な音 **{total_new}** 件（`NEW:` で記載）")
w("")
w("|レア|モーション|演出|")
w("|---|---:|---:|")
for x in RAR:
	rs = [r for r in out if r["rarity"] == x]
	w(f"|{x}|{sum(len(r['motions']) for r in rs)}|{sum(len(r['effects']) for r in rs)}|")
w("")
w("## 制作上の約束事")
w("")
w("- **向き**：プレイヤーユニットは全員「左向き」（敵陣は左端、自陣は右端）。ブレス・隕石は画面右上→左下へ斜めに落ちる。")
w("- **フレーム**：30fps。`hit_frame` はロジック上の命中・回復・付与タイミング（GameClock の攻撃判定と合わせる）。複数段は `hit_frames`。投射物は距離で見た目の着弾が数f前後してよい。")
w("- **最低ライン**：idle 24f+、walk/fly 24f+、hurt 12f+、death 24f+、攻撃・技 30f+（重い技 45〜90f）。SR 以上は全員 spawn（登場）を持つ。")
w("- **パーツ**：カットアウト（関節単位のパーツ分割）。`front`＝カメラ手前側、`back`＝奥側。美少女は髪・スカート・エプロンを揺れもの用に分割。")
w("- **演出の段階** `phase`：`charge`（溜め・魔法陣・構え）→`main`（飛翔体・斬撃・ブレス・ビーム）→`impact`（着弾・被ダメ）→`linger`（燃える地面・凍結・毒溜まり等の残留／状態異常のループ）。")
w("- **レイヤー** `layer`：`back`（キャラの後ろ）／`front`（キャラの前）／`ground`（地面に貼り付く楕円）／`sky`（戦場上空、ユニットより手前・UIより奥）。")
w("- **アンカー** `anchor`：`self`／`weapon`（武器・手の位置）／`projectile`（飛翔体に追従）／`target`（対象ユニット）／`ground_target`（対象の足元地面）／`sky_above_target`（対象の上空）。")
w("- **同期** `sync`：`モーションID@フレーム`。`on_xxx@0` はイベント起点（バリア破壊・凍結解除など）。")
w("- **画像生成**：`appearance_en` は画風指示（`tools/assets/style.md`）込みでそのまま渡せる。演出の `description_en` には共通で「手描き2DアニメVFX、透過背景、文字なし」を付けて生成する。")
w("")
w("---")
w("")
for r in out:
	a = r["attack"]
	w(f"## {r['id']} {r['name']} — {r['rarity']}・{r['role']}・{ARCH_JA[r['archetype']]}")
	w("")
	w(f"- 固有能力：**{r['ability']}** ／ 入手：{'ガチャ' if r['acquisition']=='gacha' else '合成'} ／ 素材鉱石：{r['ore']} {r['ore_name']} ／ サイズ：{r['size']} ／ パレット：" + " ".join(f"`{c}`" for c in r["palette"]))
	w("")
	w(r["concept_ja"])
	w("")
	w(f"**攻撃の流れ**（{a['type']}／{a['target']}／発生:{a['origin']}／{a['range_feel']}）")
	w("")
	w(f"- {a['description_ja']}")
	w(f"- タイミング：{a['hit_timing_ja']}")
	for s in r["skills"]:
		w(f"- 能力演出 `{s['motion']}`（{s['trigger_ja']}）：{s['description_ja']} — {s['hit_timing_ja']}")
	w("")
	w(f"**モーション（{len(r['motions'])}）**")
	w("")
	w("|ID|f|ループ|命中|内容|")
	w("|---|---:|:-:|---|---|")
	for m in r["motions"]:
		hit = ",".join(map(str, m.get("hit_frames", []))) or (str(m["hit_frame"]) if "hit_frame" in m else "")
		w(f"|`{m['id']}`|{m['frames']}|{'○' if m['loop'] else ''}|{hit}|{m['description_en']}|")
	w("")
	w(f"**演出（{len(r['effects'])}）**")
	w("")
	w("|ID|段階|f|レイヤー|アンカー|同期|内容|")
	w("|---|---|---:|---|---|---|---|")
	for e in r["effects"]:
		w(f"|`{e['id']}`|{e['phase']}{'（ループ）' if e['loop'] else ''}|{e['frames']}|{e['layer']}|{e['anchor']}|{e['sync']}|{e['description_en']}|")
	w("")
	w("**効果音**：" + "、".join(f"`{s}`" if not s.startswith("NEW:") else f"新規:{s[4:]}" for s in r["sfx"]))
	w("")
with open(f"{ROOT}/docs/GOLEM_BIBLE.md", "w", encoding="utf-8", newline="\n") as f:
	f.write("\n".join(L).rstrip() + "\n")

print("OK", len(out), "motions", total_m, "effects", total_e, "frames", total_f, "newsfx", total_new)
print(dict(arch_c))
print(dict(grp))
