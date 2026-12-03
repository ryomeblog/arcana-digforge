"""全資材の計画（唯一の定義元）。

- docs/ASSET_LIST.csv を出力する（最終資材の一覧）
- _work/jobs.json を出力する（codex に投げる画像生成ジョブ。ref 付きは参照画像と同一キャラで描かせる派生ジョブ）

実行: python tools/assets/asset_plan.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8"))
ores, mines, picks, golems, enemies, stages = D("ores"), D("mines"), D("pickaxes"), D("golems"), D("enemies"), D("stages")
visuals = D("visuals")
ORE = {o["id"]: o for o in ores}

SQ, LAND, PORT = "Square 1024x1024", "Landscape 1536x1024", "Portrait 1024x1536"
TRANS = "Transparent background."

# ---------------- アニメーション定義 ----------------
FX_FRAMES = [("f2", "frame 2 of 4: the effect expanding"), ("f3", "frame 3 of 4: the effect at its peak"), ("f4", "frame 4 of 4: the effect fading out and dissipating")]
BASE_STATES = [("damaged", "same building heavily damaged: cracks, broken pieces, smoke, some fire"),
               ("destroyed", "same building destroyed: collapsed rubble ruin with smoke and dust")]

ROLE_LOOK = {
    "タンク": "tank: massive, wide and heavy, carries a big shield made of its material",
    "戦士": "warrior: athletic, big fists or a weapon made of its material",
    "メイジ": "mage: holds a magic orb or staff with a glowing spell",
    "ヒーラー": "healer: gentle, holds a crystal staff emitting soft green healing light",
    "アサシン": "assassin: slim, agile, with sharp blade arms",
    "支援": "support: carries a war banner or drum, cheerful buffing aura",
    "万能": "all-rounder champion: regal armor, small crown, radiant aura",
}
RARITY_LOOK = {
    "N": "simple, humble design", "R": "a few decorative details",
    "SR": "glowing runes and refined details", "SSR": "ornate gold trims and a visible aura",
    "UR": "legendary, majestic, radiant divine aura and intricate ornaments",
}
ENEMY_ROLE = {
    "戦士": "melee fighter", "速攻": "small fast dasher", "ボス": "huge boss, imposing, about twice as big",
    "遠距離": "ranged attacker with bow or magic", "タンク": "heavily armored brute",
}
STAGE_LOOK = {
    "S01": "sunny green grassland with rolling hills", "S02": "goblin-infested dirt highway with wooden fences and forest",
    "S03": "gloomy graveyard at dusk with tombstones and dead trees", "S04": "volcanic lava fortress with magma rivers",
    "S05": "frozen snowy mountain range with ice", "S06": "dark castle grounds under a purple night sky",
    "S07": "ancient mechanical city with gears and brass pipes", "S08": "abyssal palace with violet crystals and floating ruins",
    "S09": "void temple floating in starry deep space", "S10": "holy sanctuary of the end, golden light and white marble",
}
MINE_LOOK = {
    "rocks": "open-pit stone quarry", "strata": "sandy hill with layered sandstone", "veins": "underground tunnel with glittering ore veins",
    "lava": "volcanic cavern with glowing lava cracks", "crystal": "crystal cave with large glowing crystals",
    "gems": "colorful gem canyon", "roots": "underground of a spirit forest with glowing roots", "bones": "fossil deposit with giant dragon bones",
    "ruins": "underground ancient ruins with broken pillars", "stars": "cosmic cavern with star-like glowing crystals and deep space glimpses",
}

assets: list[dict] = []   # 最終資材（CSV 行）
jobs: list[dict] = []     # 生成ジョブ


def job(name: str, prompt: str, ref: str | None = None) -> str:
    jobs.append({"name": name, "prompt": prompt, "ref": ref})
    return name


def asset(aid, cat, name, ref_id, desc, fmt, size, anim, tool, path, notes="", sources=()):
    assets.append({"asset_id": aid, "category": cat, "name": name, "ref_id": ref_id, "description": desc, "format": fmt,
                   "size": size, "animation": anim, "tool": tool, "path": path, "status": "未着手", "notes": notes,
                   "sources": " ".join(sources)})


def character(prefix: str, subject: str, cat: str, name: str, ref_id: str, desc: str, cell: str, path: str, extra_note=""):
    base = job(f"{prefix}_base", f"{subject} Pose: neutral standing idle. {TRANS} {SQ}.")
    motions = "待機・採掘・休憩・歓喜" if cat == "キャラ/モグラ" else "待機・歩行・攻撃・被弾・撃破"
    asset(f"{prefix}_sheet", cat, name, ref_id, desc, "PNG スプライトシート＋JSON", f"{cell} / 24〜30+フレーム/動作",
          motions, "カットアウト", path, extra_note, [base])
    asset(f"{prefix}_portrait", cat, f"{name}（立ち絵）", ref_id, "図鑑・編成・ガチャ・合成用の立ち絵", "PNG", "512x512", "", "codex",
          path.replace("_sheet.png", "_portrait.png"), "", [base])


# ---------------- 背景 ----------------
for s in stages:
    look = STAGE_LOOK[s["id"]]
    far = job(f"bg_{s['id']}_far", f"Background, no transparency: far layer of a wide side-scrolling battle stage, {look}. Sky and distant scenery only, the lower third is the horizon area, no road, no buildings in the foreground, no characters, no text. {LAND}.")
    near = job(f"bg_{s['id']}_near", f"Foreground layer: the ground lane of a side-scrolling battle stage set in a {look}: a long flat walkable road / ground strip filling the bottom 30% of the image from the left edge to the right edge, with grass tufts, stones and small props matching the theme; everything above it fully transparent. No characters, no buildings, no text. {TRANS} {LAND}.")
    asset(f"bg_stage_{s['id']}", "背景/戦闘", f"{s['name']} 背景", s["id"], f"戦闘レーンの背景（{look}）。遠景と地面の2レイヤーでパララックス", "PNG x2", "遠景1920x540 / 地面1920x540", "遠景のゆっくりスクロール", "codex", f"assets/images/bg/stage/{s['id']}_{{far,near}}.png", "", [far, near])
far = job("bg_REST_far", f"Background, no transparency: far layer of a peaceful meadow with a gentle river and blossoming trees at golden afternoon light, no characters, no text. {LAND}.")
near = job("bg_REST_near", f"Foreground layer: soft grassy ground strip with flowers filling the bottom 30% of the image from left edge to right edge, everything above transparent. No characters, no text. {TRANS} {LAND}.")
asset("bg_stage_rest", "背景/戦闘", "モグラの休憩所 背景", "REST", "非戦闘ステージの背景", "PNG x2", "1920x540 x2", "遠景のゆっくりスクロール", "codex", "assets/images/bg/stage/REST_{far,near}.png", "", [far, near])
for m in mines:
    th = visuals["mine_themes"][m["id"]]
    ore_names = ", ".join(ORE[o]["name"] for o in m["ore_ids"])
    top = "a thin strip of sky and surface ground at the very top" if th["sky"] else "a rocky cave ceiling with stalactites at the top"
    j = job(f"bg_mine_{m['id']}", f"Background, no transparency: side cross-section of a mine, {MINE_LOOK[th['deco']]}, named '{m['name']}'. {top}, then layered earth strata with visible deposits of these ores: {ore_names} (ore colors: {', '.join(visuals['ore_colors'][o] for o in m['ore_ids'])}). Four evenly spaced dug-out hollows along the bottom where miners stand, wooden support beams and hanging lanterns. No characters, no text. {LAND}.")
    asset(f"bg_mine_{m['id']}", "背景/採掘所", f"{m['name']} 断面背景", m["id"], f"採掘断面（{MINE_LOOK[th['deco']]}）。産出鉱石：{ore_names}。4つの穴", "PNG", "1152x720", "鉱脈の明滅（エンジン側）", "codex", f"assets/images/bg/mine/{m['id']}.png", "", [j])

# ---------------- 拠点 ----------------
def building(prefix, subject, cat, name, ref_id, path):
    base = job(f"{prefix}_base", f"{subject} Front-side view, sits on a small mound. {TRANS} {PORT}.")
    srcs = [base] + [job(f"{prefix}_{k}", f"Use the attached reference image. Draw the EXACT SAME building (same design, colors, angle, scale, position) but {d}. {TRANS} {PORT}.", ref=base) for k, d in BASE_STATES]
    asset(f"{prefix}", cat, name, ref_id, subject, "PNG x3", "512x768 x3（通常・損傷・破壊）", "HPに応じて差し替え＋揺れ（エンジン側）", "codex", path, "", srcs)

building("base_home", "The player's base: a cozy dwarven-style stone forge tower with a red tiled roof, tall chimney with smoke, a glowing orange furnace door, a mine-cart rail and pickaxes leaning on the wall.", "拠点", "自陣（鍛造炉）", "HOME", "assets/images/bases/home_{normal,damaged,destroyed}.png")
for s in stages:
    building(f"base_enemy_{s['id']}", f"An enemy monster fortress for the stage '{s['name']}' ({STAGE_LOOK[s['id']]}), spiky towers, tattered banner, glowing windows, menacing but cartoonish, colors matching the theme.", "拠点", f"敵陣（{s['name']}）", s["id"], f"assets/images/bases/enemy_{s['id']}_{{normal,damaged,destroyed}}.png")
lodge = job("base_lodge", f"A cozy wooden mole rest lodge with a moss roof, a small porch with tiny chairs and a table with a teapot, warm lantern light. Front-side view. {TRANS} {PORT}.")
asset("base_lodge", "拠点", "モグラの休憩所（施設）", "REST", "敵陣の位置に置く休憩施設", "PNG", "512x768", "湯気（エンジン側）", "codex", "assets/images/bases/lodge.png", "", [lodge])

# ---------------- モグラ ----------------
for i, lk in enumerate(visuals["moles"], 1):
    extra = {"scarf": "a red scarf", "goggles": "round blue goggles on the helmet", "bandana": "a bandana around the neck", "ribbon": "a pink ribbon on the helmet", "": "a small leather satchel"}[lk["extra"]]
    subject = f"Character: '{lk['name']}', a cute chubby mole miner, fur color {lk['fur']}, belly {lk['body']}, mining helmet color {lk['hat']} with a small lamp, wearing {extra}, pink nose, holding a pickaxe. Faces left. Distinct personality from other moles."
    character(f"mole{i}", subject, "キャラ/モグラ", f"モグラ{i} {lk['name']}", f"MOLE{i}", "採掘・待機・休憩・歓喜", "256x256",
              f"assets/images/moles/mole{i}_sheet.png", "ツルハシは装備に応じて別レイヤー合成も検討")

# ---------------- ゴーレム（data/golem_designs.json のバイブルに従う） ----------------
DESIGNS = {d["id"]: d for d in json.loads((ROOT / "data" / "golem_designs.json").read_text(encoding="utf-8"))}
PHASE_EN = {"charge": "wind-up / charging", "main": "the main body of the move", "impact": "the moment of impact", "linger": "the lingering after-effect"}


def keyframe_count(frames: int) -> int:
    return 4 if frames <= 16 else 5 if frames <= 26 else 6


for g in golems:
    d = DESIGNS[g["id"]]
    motions = "、".join(f"{m['id']} {m['frames']}f" for m in d["motions"])
    base = job(f"golemv2_{g['id']}_base", f"Character design: {d['appearance_en']} Pose: neutral standing idle, full body, faces left. {TRANS} {SQ}.")
    asset(f"golem_{g['id']}_sheet", "キャラ/ゴーレム", g["name"], g["id"], f"{g['rarity']}・{g['role']}・{d['archetype']}。モーション：{motions}",
          "PNG スプライトシート＋JSON", "256x256（huge は 384x384）", motions, "カットアウト", f"assets/images/golems/{g['id']}_sheet.png",
          f"パーツ：{'/'.join(d['parts'])}", [base])
    asset(f"golem_{g['id']}_portrait", "キャラ/ゴーレム", f"{g['name']}（立ち絵）", g["id"], d["concept_ja"], "PNG", "512x512", "", "codex",
          f"assets/images/golems/{g['id']}_portrait.png", "", [base])
    for e in d["effects"]:
        n = keyframe_count(int(e["frames"]))
        what = f"{e['description_en']} (layer: {e['layer']}, anchored at: {e['anchor']}, phase: {PHASE_EN.get(e.get('phase', 'main'), 'main')})"
        k1 = job(f"golemv2_{g['id']}_fx_{e['id']}_k1", f"Game visual effect for the skill of '{g['name']}', keyframe 1 of {n}: {what}, at its very start. Hand-drawn anime game VFX matching the characters' style. {TRANS} {SQ}.")
        srcs = [k1] + [job(f"golemv2_{g['id']}_fx_{e['id']}_k{i}",
                           f"Use the attached reference image. The SAME visual effect (same style, colors, shape language, same anchor point and scale), keyframe {i} of {n}: "
                           f"{'growing and travelling' if i < n * 0.5 else 'at full strength' if i < n else 'fading and dissipating'}. {what}. {TRANS} {SQ}.", ref=k1)
                       for i in range(2, n + 1)]
        asset(f"golem_{g['id']}_fx_{e['id']}", "エフェクト/ゴーレム", f"{g['name']} {e['id']}", g["id"], e["description_en"], "PNG スプライトシート＋JSON",
              f"256x256 x キー{n}枚 → {e['frames']}f（エンジン補間・パーティクル・発光）", f"同期 {e.get('sync', '')}", "codex",
              f"assets/images/fx/golems/{g['id']}_{e['id']}_sheet.png", f"layer={e['layer']} anchor={e['anchor']} phase={e.get('phase', '')}", srcs)
tea = job("golem_tea_carry", f"Item: a small wooden tray with a steaming teapot and two cups, cute. {TRANS} {SQ}.")
asset("golem_tea_carry", "キャラ/ゴーレム", "お茶運びの小物", "", "休憩ステージでゴーレムが運ぶ盆", "PNG", "128x128", "", "codex", "assets/images/golems/tea_carry.png", "", [tea])

# ---------------- 攻撃演出（ユニットごと） ----------------
MATERIAL_ELEM = {"O03": "fire", "O09": "void", "O10": "ice", "O11": "fire", "O12": "lightning", "O13": "nature", "O14": "arcane", "O15": "holy", "O16": "holy",
                 "O17": "nature", "O18": "fire", "O19": "earth", "O20": "holy", "O21": "fire", "O22": "star", "O23": "star", "O24": "fire", "O25": "void",
                 "O26": "holy", "O27": "void", "O28": "ice", "O29": "holy", "O30": "holy"}


def attack_style(role: str, ability: str, color: str, side: str, ore_id: str = "", default_elem: str = "earth") -> dict:
    """役割・固有能力・素材から、攻撃演出（発生側）・魔法陣・着弾演出を決める。"""
    a = ability
    elem = "fire" if any(k in a for k in ["炎", "溶岩", "マグマ", "ブレス"]) else "ice" if any(k in a for k in ["凍結", "鈍足", "氷"]) else \
        "lightning" if "雷" in a else "void" if any(k in a for k in ["引き寄せ", "弱体", "深淵", "虚空"]) else \
        "star" if "星" in a else "holy" if any(k in a for k in ["復活", "回復", "バリア", "守"]) else MATERIAL_ELEM.get(ore_id, default_elem)
    d = "leftward" if side == "g" else "rightward"
    if role in ("メイジ",) or (role == "遠距離" and "魔" in a) or "魔法" in a:
        return {"kind": "magic", "elem": elem,
                "circle": f"a glowing {elem} magic circle with runes, seen at an angle, color accent {color}",
                "cast": f"a {elem} spell projectile / bolt flying {d}, color accent {color}",
                "hit": f"a {elem} spell explosion impact on the target, color accent {color}"}
    if "ブレス" in a or "炎上" in a and role in ("ボス", "メイジ"):
        return {"kind": "breath", "elem": elem, "cast": f"a wide stream of {elem} breath blasting {d}", "hit": f"the target engulfed in {elem} breath, burning/freezing impact"}
    if role == "遠距離":
        return {"kind": "projectile", "elem": elem, "cast": f"an arrow / thrown projectile flying {d} with a motion trail", "hit": "a sharp projectile impact with splinters"}
    if role == "ヒーラー":
        return {"kind": "heal", "elem": "holy", "cast": f"a soft green healing beam of light streaming {d}, color accent {color}", "hit": "an ally bathed in green healing sparkles and rising crosses of light"}
    if role == "支援":
        return {"kind": "buff", "elem": "holy", "cast": f"an expanding golden buff aura ring with music-note-like sparkles, color accent {color}", "hit": "an ally glowing with a golden power-up aura and up-arrow light streaks"}
    if role in ("アサシン", "速攻"):
        return {"kind": "slash", "elem": elem, "cast": f"a fast double cross-slash arc trail, sharp and bright, color accent {color}", "hit": "an X-shaped cut flash on the target with sparks"}
    if role in ("タンク",):
        return {"kind": "bash", "elem": elem, "cast": f"a shield bash shockwave crescent pushing {d}, rock fragments, color accent {color}", "hit": "a heavy blunt impact burst with a shockwave ring and debris"}
    if role == "万能" or role == "ボス":
        return {"kind": "blast", "elem": elem, "cast": f"a huge radiant area blast sweeping {d}, {elem} energy, color accent {color}", "hit": f"a large {elem} explosion engulfing several targets"}
    sword = any(k in a for k in ["斬", "剣", "連撃", "防御を一部無視", "拠点"])
    return {"kind": "slash" if sword else "punch", "elem": elem,
            "cast": f"a wide sword slash arc swinging {d}, bright motion trail, color accent {color}" if sword else f"a powerful punch shockwave burst {d}, color accent {color}",
            "hit": "a slash cut flash on the target with sparks" if sword else "a punchy impact star burst with dust"}


FX4 = [("f2", "frame 2 of 4: growing / travelling"), ("f3", "frame 3 of 4: at full strength"), ("f4", "frame 4 of 4: fading and dissipating")]


def unit_effects(prefix: str, name: str, ref_id: str, st: dict) -> None:
    def seq(key: str, what: str) -> list:
        b = job(f"{prefix}_{key}_f1", f"Game visual effect for the attack of '{name}', frame 1 of 4: {what}, just starting. Hand-drawn anime game VFX matching the characters' style. Centered. {TRANS} {SQ}.")
        return [b] + [job(f"{prefix}_{key}_{fk}", f"Use the attached reference image. The same visual effect (same style, colors, shape language), centered at the same point, {fd}. {TRANS} {SQ}.", ref=b) for fk, fd in FX4]
    srcs = []
    if st["kind"] == "magic":
        srcs += seq("circle", st["circle"])
        asset(f"{prefix}_fx_circle", "エフェクト/攻撃", f"{name} 魔法陣", ref_id, st["circle"], "PNG スプライトシート", "256x256 x 4フレーム", "詠唱時に足元・前方に展開", "codex", f"assets/images/fx/units/{prefix}_circle_sheet.png", "", srcs)
    srcs = seq("cast", st["cast"])
    asset(f"{prefix}_fx_cast", "エフェクト/攻撃", f"{name} 攻撃演出（{st['kind']}）", ref_id, st["cast"], "PNG スプライトシート", "256x256 x 4フレーム", "攻撃フレーム atk2 に同期", "codex", f"assets/images/fx/units/{prefix}_cast_sheet.png", "", srcs)
    srcs = seq("hit", st["hit"])
    asset(f"{prefix}_fx_hit", "エフェクト/攻撃", f"{name} 着弾・被ダメ演出", ref_id, st["hit"], "PNG スプライトシート", "256x256 x 4フレーム", "対象位置で再生（対象は hurt フレーム）", "codex", f"assets/images/fx/units/{prefix}_hit_sheet.png", "", srcs)



# ---------------- 自陣まわりの細部 ----------------
gate = job("home_gate_f1", f"Prop: a sturdy arched wooden gate set in stone at the base of a dwarven forge tower, closed, iron bands and a glowing rune. Front-side view. {TRANS} {SQ}.")
gate_srcs = [gate] + [job(f"home_gate_{k}", f"Use the attached reference image. The EXACT SAME gate, {d}. Same scale and position. {TRANS} {SQ}.", ref=gate)
                      for k, d in [("f2", "beginning to open, a sliver of orange forge light inside"), ("f3", "half open, bright forge light and embers spilling out"), ("f4", "fully open, a burst of forge light and embers (a golem is about to march out)")]]
asset("home_gate", "拠点", "自陣の出撃ゲート", "HOME", "ゴーレム出現時に開閉するゲート", "PNG スプライトシート", "256x256 x 4フレーム", "生成時に開く→閉じる", "codex", "assets/images/bases/home_gate_sheet.png", "", gate_srcs)
for k, d in [("house_a", "a small cozy miner's cottage with a round door, chimney and window light"), ("house_b", "a little stone storehouse with ore sacks and a lantern"),
             ("minecart", "a mine cart full of glittering ores on a short rail"), ("ore_pile", "a pile of mixed ores and crystals"), ("signpost", "a wooden signpost with arrows (no text)"),
             ("crane", "a small wooden winch crane lifting an ore bucket"), ("smoke", "a soft puff of chimney smoke (for animation)"), ("flag_home", "a friendly green banner with a pickaxe emblem on a pole")]:
    j = job(f"home_{k}", f"Prop for the player's forge base area: {d}. Front-side view, matching the forge tower style. {TRANS} {SQ}.")
    asset(f"home_{k}", "拠点", f"自陣小物：{k}", "HOME", d, "PNG", "256x256", "揺れ・煙（エンジン側）", "codex", f"assets/images/bases/props/{k}.png", "", [j])

# ---------------- 敵（data/enemy_designs.json のバイブルに従う。右向き） ----------------
ENEMY_DESIGNS = {d["id"]: d for d in json.loads((ROOT / "data" / "enemy_designs.json").read_text(encoding="utf-8"))}
for e in enemies:
    d = ENEMY_DESIGNS[e["id"]]
    motions = "、".join(f"{m['id']} {m['frames']}f" for m in d["motions"])
    # 基準画像のジョブ名は従来どおり（E01〜E08 は生成済みの絵をそのまま使い、未生成の分だけバイブルの見た目で作る）
    base = job(f"enemy_{e['id']}_base", f"Character design: {d['appearance_en']} Pose: neutral standing idle, full body, faces right. {TRANS} {SQ}.")
    asset(f"enemy_{e['id']}_sheet", "キャラ/敵", e["name"], e["id"], f"{e['role']}・{e['ability_text']}{'・ボス' if d['boss'] else ''}。モーション：{motions}",
          "PNG スプライトシート＋JSON", "384x384" if d["boss"] else "256x256", motions, "カットアウト", f"assets/images/enemies/{e['id']}_sheet.png", "", [base])
    asset(f"enemy_{e['id']}_portrait", "キャラ/敵", f"{e['name']}（立ち絵）", e["id"], d["concept_ja"], "PNG", "512x512", "", "codex",
          f"assets/images/enemies/{e['id']}_portrait.png", "", [base])
    for fx in d["effects"]:
        n = keyframe_count(int(fx["frames"]))
        what = f"{fx['description_en']} (layer: {fx['layer']}, anchored at: {fx['anchor']}, phase: {PHASE_EN.get(fx.get('phase', 'main'), 'main')})"
        k1 = job(f"enemyv2_{e['id']}_fx_{fx['id']}_k1", f"Game visual effect for the attack of the enemy '{e['name']}' (it faces right), keyframe 1 of {n}: {what}, at its very start. Hand-drawn anime game VFX matching the characters' style. {TRANS} {SQ}.")
        srcs = [k1] + [job(f"enemyv2_{e['id']}_fx_{fx['id']}_k{i}",
                           f"Use the attached reference image. The SAME visual effect (same style, colors, shape language, same anchor point and scale), keyframe {i} of {n}: "
                           f"{'growing and travelling' if i < n * 0.5 else 'at full strength' if i < n else 'fading and dissipating'}. {what}. {TRANS} {SQ}.", ref=k1)
                       for i in range(2, n + 1)]
        asset(f"enemy_{e['id']}_fx_{fx['id']}", "エフェクト/敵", f"{e['name']} {fx['id']}", e["id"], fx["description_en"], "PNG スプライトシート＋JSON",
              f"256x256 x キー{n}枚 → {fx['frames']}f（エンジン補間・パーティクル・発光）", f"同期 {fx.get('sync', '')}", "codex",
              f"assets/images/fx/enemies/{e['id']}_{fx['id']}_sheet.png", f"layer={fx['layer']} anchor={fx['anchor']} phase={fx.get('phase', '')}", srcs)

# ---------------- アイコン ----------------
for p in picks:
    color = visuals["pickaxe_colors"][p["id"]]
    special = {"SP01": " A training pickaxe: plain stone head wrapped with a blue cloth and a small book charm (boosts experience).",
               "SP02": " A wind pickaxe: sleek light-blue head with swirling wind streaks (doubles speed)."}.get(p["id"], "")
    j = job(f"icon_{p['id']}", f"Item icon: '{p['name']}', a pickaxe of tier {p['tier']} with head color {color}, the higher the tier the more ornate and magical.{special} Diagonal, chunky, shiny. {TRANS} {SQ}.")
    asset(f"pick_{p['id']}", "装備/ツルハシ", p["name"], p["id"], "ショップ・製作所・装備画面のアイコン。モグラの手持ちにも流用", "PNG", "256x256", "", "codex", f"assets/images/pickaxes/{p['id']}.png", "", [j])
for o in ores:
    j = job(f"icon_{o['id']}", f"Item icon: ore '{o['name']}' (main color {visuals['ore_colors'][o['id']]}), a gem-like chunky ore piece, the rarer the more radiant (tier {o['required_tier']} of 10). {TRANS} {SQ}.")
    asset(f"ore_{o['id']}", "アイコン/鉱石", o["name"], o["id"], f"必要等級{o['required_tier']}", "PNG", "128x128", "", "codex", f"assets/images/items/ores/{o['id']}.png", "", [j])
for i in range(1, 11):
    s = stages[i - 1]
    j = job(f"icon_F{i:02d}", f"Item icon: a forge shard (metal fragment used for crafting) themed after '{s['name']}' ({STAGE_LOOK[s['id']]}), tier {i} of 10, glowing edges. {TRANS} {SQ}.")
    asset(f"mat_F{i:02d}", "アイコン/素材", f"鍛造片 F{i:02d}", f"F{i:02d}", f"S{i}ドロップ", "PNG", "128x128", "", "codex", f"assets/images/items/materials/F{i:02d}.png", "", [j])
    j = job(f"icon_R{i:02d}", f"Item icon: a rebirth stone, a mystical faceted gem with a swirling inner light, tier {i} of 10 (color shifting from cyan at tier 1 to deep violet and gold at tier 10). {TRANS} {SQ}.")
    asset(f"mat_R{i:02d}", "アイコン/素材", f"転生石 R{i:02d}", f"R{i:02d}", f"S{i}ドロップ", "PNG", "128x128", "", "codex", f"assets/images/items/materials/R{i:02d}.png", "", [j])
for g in golems:
    n = g["id"][1:]
    ore = ORE[visuals["golem_ore"][g["id"]]]
    j = job(f"icon_C{n}", f"Item icon: the glowing magical core of the '{g['name']}' golem, a round orb encased in {ore['name']} (color {visuals['ore_colors'][ore['id']]}), rarity {g['rarity']}. {TRANS} {SQ}.")
    asset(f"mat_C{n}", "アイコン/素材", f"{g['name']}のコア C{n}", f"C{n}", "ゴーレム育成素材", "PNG", "128x128", "", "codex", f"assets/images/items/materials/C{n}.png", "", [j])
for k, d in [("gold", "a shiny gold coin with a pickaxe emblem embossed, no letters"), ("gem_ct", "a small stopwatch made of brass (cooldown icon)"),
             ("hp", "a red heart-shaped crystal (HP icon)"), ("atk", "a crossed sword and pickaxe (attack icon)"), ("exp", "a glowing blue star (experience icon)"),
             ("stamina", "a green leaf-shaped energy drop (stamina icon)"), ("rebirth", "a circular arrow made of light around a small mole silhouette (rebirth icon)")]:
    j = job(f"icon_{k}", f"Item icon: {d}. {TRANS} {SQ}.")
    asset(f"icon_{k}", "アイコン/UI", k, "", d, "PNG", "128x128", "", "codex", f"assets/images/ui/icons/{k}.png", "", [j])
for k, d in [("mole", "a mole miner's helmet with lamp"), ("mine", "a mine entrance with a cart"), ("team", "three small golems standing in a row"),
             ("shop", "a shop awning with a coin bag"), ("forge", "an anvil with a hammer and sparks"), ("gacha", "a capsule toy with sparkles"),
             ("fuse", "two glowing orbs merging into one"), ("dex", "an open monster encyclopedia book"), ("settings", "a brass gear"),
             ("stage", "a red battle flag on a pole"), ("rest", "a steaming tea cup"), ("items", "an open leather adventurer bag with a pickaxe and ores peeking out")]:
    j = job(f"nav_{k}", f"Game menu button icon: {d}. Bold readable silhouette at small sizes. {TRANS} {SQ}.")
    asset(f"nav_{k}", "アイコン/UI", f"メニュー：{k}", "", d, "PNG", "128x128", "", "codex", f"assets/images/ui/nav/{k}.png", "", [j])

# ---------------- UI ----------------
UI = [
    ("frame_window", "an ornate fantasy game UI window frame: dark walnut wood panel with gold metal corners and rivets, empty center, symmetric, suitable for 9-slice", PORT if False else SQ),
    ("frame_card_N", "a game card frame, silver-grey simple border, empty center, for rarity N", PORT),
    ("frame_card_R", "a game card frame, blue polished border with small gems, empty center, for rarity R", PORT),
    ("frame_card_SR", "a game card frame, purple border with glowing runes, empty center, for rarity SR", PORT),
    ("frame_card_SSR", "a game card frame, ornate gold border with sparkles, empty center, for rarity SSR", PORT),
    ("frame_card_UR", "a game card frame, rainbow prismatic legendary border with radiant light, empty center, for rarity UR", PORT),
    ("button_green", "a chunky glossy green game button with a gold rim, empty (no text), suitable for 9-slice", LAND),
    ("button_gold", "a chunky glossy golden game button, empty (no text), suitable for 9-slice", LAND),
    ("button_red", "a chunky glossy red game button with a gold rim, empty (no text), suitable for 9-slice", LAND),
    ("button_blue", "a chunky glossy blue game button with a gold rim, empty (no text), suitable for 9-slice", LAND),
    ("plaque_title", "a golden ribbon plaque banner for a window title, empty (no text)", LAND),
    ("bar_frame", "a horizontal gauge bar frame of dark metal with gold caps, empty inside, for HP bars", LAND),
    ("slot_frame", "a square unit deploy slot frame: dark wood with gold edges and a small cooldown gauge track at the bottom, empty center", SQ),
    ("banner_victory", "a triumphant VICTORY banner decoration: golden laurel and ribbons with burst rays, leave the center EMPTY for text", LAND),
    ("banner_defeat", "a gloomy defeat banner decoration: broken grey ribbon and cracked stone, leave the center EMPTY for text", LAND),
    ("banner_boss", "a red warning banner decoration with spikes and a skull motif, leave the center EMPTY for text", LAND),
    ("gacha_machine", "a capsule-toy vending machine shaped like a mine cart with a glass dome of colorful capsules and a golden crank", PORT),
    ("gacha_capsule", "a single closed glowing capsule ball, colorful", SQ),
    ("fusion_altar", "a magical fusion altar: a round stone platform with a glowing purple magic circle and floating runes", LAND),
    ("forge_anvil", "a blacksmith anvil with a hammer, glowing hot metal and sparks", LAND),
    ("shop_counter", "a cozy shop counter with a wooden sign shape (no text), shelves of pickaxes and lanterns", LAND),
    ("pedestal", "a round display pedestal made of stone with a soft spotlight glow on top, empty", LAND),
    ("lock", "a small golden padlock", SQ),
    ("check_badge", "a round green check-mark badge with a gold rim (selected indicator)", SQ),
    ("frame_selected", "a glowing golden selection frame border for a card, empty center", PORT),
    ("logo_emblem", "a game logo emblem: a crossed pickaxe and hammer over a glowing gem with a mole helmet, no letters", SQ),
]
for k, d, size in UI:
    trans = "" if k.startswith("bg") else TRANS
    j = job(f"ui_{k}", f"UI asset: {d}. Hand-drawn fantasy game UI style matching the characters. No text or letters. {trans} {size}.")
    asset(f"ui_{k}", "UI", k, "", d, "PNG", "元解像度→用途に合わせ縮小", "", "codex", f"assets/images/ui/{k}.png", "", [j])
app = job("app_icon", f"App icon: the mole miner Gonta's face with yellow helmet in front of a glowing gem, rounded square composition, vivid, no text. {SQ}.")
asset("app_icon", "UI", "アプリアイコン", "", "ウィンドウ・タスクバー用", "PNG/ICO", "256x256", "", "codex", "assets/images/ui/app_icon.png", "", [app])

# ---------------- メニュー画面の舞台（店内背景・店主） ----------------
# ショップ・製作所・合成・図鑑は「部屋」として見せる。左に店主の立ち絵、奥に室内背景。
ROOMS = [
    ("shop", "ショップ",
     "a cozy underground general store carved into rock: wooden shelves of pickaxes, lanterns, ore sacks and potion jars, a hanging price-tag garland (no text), warm lantern light, a wooden counter at the bottom",
     "a plump elderly mole merchant with round spectacles, a green apron with many pockets, a tiny abacus and a coin pouch, cheerful welcoming smile"),
    ("forge", "製作所",
     "the inside of a dwarven forge workshop: a roaring furnace on the left, an anvil, racks of hammers and tongs, glowing ingots cooling, sparks and embers drifting, warm orange light",
     "a muscular mole blacksmith with a leather apron, thick gloves, welding goggles pushed up on the helmet, a big forging hammer over the shoulder, confident grin"),
    ("fusion", "合成",
     "a mystic underground fusion chamber: a large round stone altar with a glowing violet magic circle on the floor, floating runes, crystal pillars, cool purple and teal light",
     "a mole sage in a deep violet hooded robe with star embroidery, holding a crystal-topped staff, a small floating rune beside it, calm mysterious smile"),
    ("dex", "図鑑",
     "a grand underground archive library: tall bookshelves, scroll racks, golem sketches pinned on boards (no readable text), a reading desk with a candle, soft warm light",
     "a small scholarly mole librarian with big round glasses, a scarf, carrying a thick leather-bound book and a quill, curious bright eyes"),
]
for k, label, room, npc in ROOMS:
    bgj = job(f"room_{k}_bg", f"Background, no transparency: {room}. Leave the left third slightly darker and uncluttered (a character stands there) and the center/right calm for UI panels. No characters, no text. {LAND}.")
    asset(f"room_{k}_bg", "背景/メニュー", f"{label} 室内背景", k.upper(), room, "PNG", "1152x720", "灯りの揺らぎ・火の粉（エンジン側）", "codex",
          f"assets/images/bg/room/{k}.png", "", [bgj])
    npc_base = job(f"npc_{k}_base", f"Character: {npc}. Upper body to knees, three-quarter view facing right (toward the UI). Same mole species and art style as the miner moles. {TRANS} {SQ}.")
    srcs = [npc_base] + [job(f"npc_{k}_{e}", f"Use the attached reference image. The EXACT SAME character (same design, outfit, colors, scale, position), {d}. {TRANS} {SQ}.", ref=npc_base)
                         for e, d in [("happy", "eyes closed with a big happy smile, one hand raised (thank-you pose)"), ("talk", "mouth open mid-sentence, gesturing toward the right")]]
    asset(f"npc_{k}", "キャラ/店主", f"{label}の店主", k.upper(), npc, "PNG x3", "1024x1024 x3（通常・喜び・会話）", "呼吸・まばたき（カットアウト）", "codex",
          f"assets/images/npc/{k}_{{base,happy,talk}}.png", "", srcs)

# ---------------- ガチャ演出 ----------------
gacha_backdrop = job("gacha_backdrop", f"Full-bleed backdrop inside a cozy fantasy forge arcade, dark teal alcove and distant amber forge lamps, centered negative space for the capsule machine and card reveal. No machine, characters or text. {LAND}.")
asset("gacha_backdrop", "UI/ガチャ", "ガチャ背景", "", "筐体とカード演出の共通背景", "PNG", "1152x720", "", "codex", "assets/images/ui/gacha/backdrop.png", "", [gacha_backdrop])
gacha_ui = [
    ("card_back", "an ornate walnut and brass card back with a centered engraved pickaxe and crystal emblem, symmetrical", PORT, "512x768"),
    ("rarity_star", "a single polished five-point gold star with a bright engraved center, readable at tiny size", SQ, "128x128"),
]
for rarity, color in [("N", "silver-gray"), ("R", "azure blue"), ("SR", "amethyst purple"), ("SSR", "molten gold"), ("UR", "prismatic rainbow")]:
    gacha_ui.extend([
        (f"capsule_{rarity}", f"a closed round capsule with a clear seam and a luminous {color} core, clean outline", SQ, "256x256"),
        (f"reveal_{rarity}", f"a transparent-edged {color} aura vignette with radial highlights, empty center behind the revealed character", LAND, "768x512"),
    ])
for key, description, canvas, dimensions in gacha_ui:
    source = job(f"gacha_{key}", f"Fantasy capsule-toy reveal asset: {description}. No text. {TRANS} {canvas}.")
    asset(f"gacha_{key}", "UI/ガチャ", key, "", description, "PNG", dimensions, "", "codex",
          f"assets/images/ui/gacha/{key}.png", "レア度別の表枠は frame_card を共用", [source])

# ---------------- エフェクト ----------------
FX = [("hit", "a punchy white-yellow impact spark burst"), ("aoe", "an orange explosive area blast ring"), ("heal", "soft green healing sparkles rising"),
      ("burn", "flickering flames burning"), ("freeze", "ice crystals forming a frost burst"), ("slow", "purple sticky swirl slowing aura"),
      ("barrier", "a translucent golden hexagon shield bubble"), ("lightning", "a blue lightning bolt strike"), ("revive", "a column of holy light with feathers"),
      ("base_hit", "a heavy rock debris explosion with dust"), ("ore_pop", "a sparkling pop of glitter and small stars"), ("dig_dust", "a puff of brown dirt and pebbles"),
      ("levelup", "a rising golden ring of light with up arrows shapes (no text)"), ("rebirth", "a radiant rainbow spiral of light"), ("tea_heal", "warm steam hearts rising"),
      ("spawn", "a forge-fire flash with embers where a golem appears"), ("boss_aura", "a dark red menacing aura flame")]
FX.extend([
    ("gacha_rays", "thin golden light beams bursting out of a capsule seam"),
    ("gacha_radial", "white radial manga speed lines with transparent center"),
    ("gacha_rainbow", "a prismatic rainbow ring with no object across its center"),
    ("gacha_confetti", "tiny celebration confetti pieces bursting outward from the center"),
    ("gacha_sparkle", "a burst of sharp gold and white star-shaped glints"),
])
for k, d in FX:
    base = job(f"fx_{k}_f1", f"Game visual effect, frame 1 of 4: {d}, just appearing, small. Centered. {TRANS} {SQ}.")
    srcs = [base] + [job(f"fx_{k}_{fk}", f"Use the attached reference image. Same effect, same style and colors, centered at the same point: {fd}. {TRANS} {SQ}.", ref=base) for fk, fd in FX_FRAMES]
    asset(f"fx_{k}", "エフェクト", k, "", d, "PNG スプライトシート", "256x256 x 4フレーム", "1回再生", "codex", f"assets/images/fx/{k}_sheet.png", "", srcs)

# ---------------- 音（MCP） ----------------
for s in stages:
    asset(f"bgm_stage_{s['id']}", "BGM", f"{s['name']} 戦闘BGM", s["id"], f"{STAGE_LOOK[s['id']]}の雰囲気。常駐向けに控えめ、ループ", "OGG", "60〜90秒ループ", "", "music-composer MCP", f"assets/audio/bgm/stage_{s['id']}.ogg", "MIDI→fluidsynth(FluidR3_GM.sf2)→OGG")
for k, n, d in [("bgm_boss", "ボス戦BGM", "ボス出現中に切替"), ("bgm_rest", "休憩所BGM", "穏やかなアコースティック"), ("bgm_menu", "メニューBGM", "モーダル表示中"),
                ("jingle_victory", "勝利ジングル", "勝利時3秒"), ("jingle_defeat", "敗北ジングル", "敗北時3秒"), ("jingle_gacha_rare", "ガチャ高レア", "SR以上排出時"), ("jingle_rebirth", "転生", "転生成功時")]:
    asset(k, "BGM", n, "", d, "OGG", "", "", "music-composer MCP", f"assets/audio/bgm/{k}.ogg", "MIDI→fluidsynth(FluidR3_GM.sf2)→OGG")
for k, d in [("dig_hit", "ツルハシが土を叩く"), ("ore_get", "鉱石獲得"), ("ore_get_rare", "高等級鉱石獲得"), ("golem_spawn", "ゴーレム生成"), ("attack_melee", "近接攻撃"),
             ("attack_magic", "魔法攻撃"), ("attack_heal", "回復"), ("unit_hit", "被弾"), ("unit_die", "撃破"), ("base_hit", "拠点被弾"), ("base_destroy", "拠点破壊"),
             ("boss_appear", "ボス出現"), ("enemy_spawn", "敵出現"), ("tea_deliver", "差し入れ"), ("mole_levelup", "Lvアップ"), ("ui_click", "ボタン"), ("ui_open", "画面を開く"),
             ("ui_close", "画面を閉じる"), ("ui_error", "不可"), ("purchase", "購入"), ("craft", "製作"), ("upgrade", "強化"), ("gacha_roll", "ガチャ回転"),
             ("gacha_reveal", "ガチャ結果"), ("fusion", "合成"), ("equip", "装備変更"), ("mine_switch", "採掘所切替"), ("victory_cheer", "勝利の歓声")]:
    asset(f"sfx_{k}", "効果音", d, "", d, "WAV", "0.1〜1.5秒", "", "game-sfx MCP", f"assets/audio/sfx/{k}.wav")

with (ROOT / "tools/audio/sfx_manifest.csv").open(encoding="utf-8-sig", newline="") as manifest:
    for row in csv.DictReader(manifest):
        asset(row["asset_id"], "効果音", row["用途"], "", row["用途"], "WAV", "", "",
              "game-sfx MCP / Python", row["path"])


def output_paths(path: str) -> list[Path]:
    before, brace, rest = path.partition("{")
    if not brace:
        return [ROOT / path]
    choices, _, after = rest.partition("}")
    return [ROOT / f"{before}{choice}{after}" for choice in choices.split(",")]


def write_asset_list() -> None:
    out = ROOT / "docs" / "ASSET_LIST.csv"
    cols = ["asset_id", "category", "name", "ref_id", "description", "format", "size", "animation", "tool", "path", "status", "notes", "sources"]
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for item in assets:
            paths = output_paths(item["path"])
            if "スプライトシート" in item["format"]:
                paths += [paths[0].with_suffix(".json")]
            written = sum(path.is_file() for path in paths)
            status = "作成済み" if written == len(paths) else "一部作成" if written else "未着手"
            w.writerow({**item, "status": status})


def main() -> None:
    write_asset_list()
    work = ROOT / "_work"
    work.mkdir(exist_ok=True)
    (work / "jobs.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1), encoding="utf-8")
    n_ref = sum(1 for j in jobs if j["ref"])
    print(f"assets={len(assets)} jobs={len(jobs)} (base {len(jobs) - n_ref} / derived {n_ref})")


if __name__ == "__main__":
    main()
