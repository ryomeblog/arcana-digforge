# -*- coding: utf-8 -*-
"""敵のデザインバイブル（30体）→ data/enemy_designs.json と docs/ENEMY_BIBLE.md。
ゴーレムのバイブル（data/golem_designs.json）と同じ形式。敵は左の敵陣から右へ進むので「右向き」。
E01〜E08 は生成済みの立ち絵に合わせて見た目を記述。ボスは登場（roar）と、3回に1回の大技を持つ。
実行: python -X utf8 tools/bible/enemies.py
"""
from pathlib import Path
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import M, E, A, apply_fx_overrides

ROOT = str(Path(__file__).resolve().parents[2])
STYLE_R = (" Original monster design. Hand-drawn 2D cartoon game art, polished commercial mobile-game quality, bold clean "
           "dark-brown outlines (not black), soft cel shading with one gentle highlight, saturated colors, lighting from top-left, "
           "side view FACING RIGHT, full body, centered, transparent background, no ground shadow, no text, no letters, no logo. "
           "Menacing but cartoonish, readable silhouette at small size.")


def base(idle=30, walk=24, walk_id="walk", walk_desc="Steady march to the right with a 2-step bob.", hurt=14, death=30,
         death_desc="Flashes, staggers back and collapses into dust that drifts away.", hurt_desc="Recoils away from the hit with a squint."):
	return [M("idle", idle, "Breathing idle with a small sway.", loop=True),
	        M(walk_id, walk, walk_desc, loop=True),
	        M("hurt", hurt, hurt_desc),
	        M("death", death, death_desc)]


def enemy(id, name, size, palette, concept, look, attack, motions, effects, boss=False):
	return {"id": id, "name": name, "size": size, "palette": palette, "concept_ja": concept,
	        "appearance_en": look + STYLE_R, "attack": attack, "motions": motions, "effects": effects, "boss": boss}


D = [
	# ---------- S1 草原の侵攻 ----------
	enemy("E01", "スライム", "small", ["#8ee04a", "#3f8f2a", "#d8ff9a", "#ffffff"],
	      "草原にわく黄緑のスライム。ぷるんと縮んでから体当たりしてくる、いちばん最初の相手。",
	      "A round lime-green slime blob with a glossy highlight, big angry cartoon eyes and a toothy grin.",
	      A("melee", "single", "self", "密着（約20px）", "ぐっと縮んで溜め、跳ねて体ごとぶつかる。", "0〜14f 縮む／18f 命中／19〜30f 着地して元に戻る"),
	      base(walk_desc="Hops to the right: squash, leap, land with a jiggle.") + [
	          M("attack_body_slam", 30, "Squashes flat (0-12), springs forward (13-17), slams into the target at 18 with a big jiggle, settles (19-30).", hit=18)],
	      [E("slime_splat", 12, "impact", "front", "target", "attack_body_slam@18", "Green slime splat droplets bursting from the hit point.")]),
	enemy("E02", "洞窟ネズミ", "small", ["#8a8078", "#5a504a", "#ff8a9a", "#ffffff"],
	      "坑道から逃げ出してきた灰色の大ネズミ。素早く走り込んで前歯でかじる。",
	      "A large grey cave rat with a pink tail, red glinting eyes and big front teeth, low crouching pose.",
	      A("melee", "single", "weapon", "密着（約20px）", "低く構えて飛びかかり、前歯でかじる。", "0〜10f 低く構える／16f 噛みつき命中／17〜30f 離れる"),
	      base(walk_id="dash_run", walk_desc="Fast scurry with quick legs and a whipping tail.") + [
	          M("attack_gnaw", 30, "Crouches low (0-10), lunges (11-15), bites at 16, hops back (17-30).", hit=16)],
	      [E("gnaw_bite_marks", 10, "impact", "front", "target", "attack_gnaw@16", "Two small white bite-arc slashes with tiny sparks.")]),
	enemy("E03", "キングスライム", "huge", ["#5fbf3a", "#2f6a1e", "#ffd24a", "#ffffff"],
	      "王冠をかぶった巨大スライム。のしかかりで周りをまとめて押しつぶす、草原の主。",
	      "A huge dripping dark-green king slime with a small golden crown, furious eyes and a wide fanged mouth.",
	      A("aoe", "area", "self", "周囲約60px", "高く伸び上がってから落ちて、周りをまとめて押しつぶす。3回目は分裂したスライム弾を降らせる。", "press: 0〜18f 伸び上がる／24f 着地命中／25〜40f 波打つ。rain: 12f 弾を吐く／30f 着弾"),
	      base(idle=36, walk_desc="Heavy slow slide with a wobbling body and dripping slime.", death=40,
	           death_desc="Wobbles violently, the crown pops off, then melts into a puddle.") + [
	          M("roar", 36, "Boss entrance: puffs up huge and roars, crown wobbling.", hit=20),
	          M("attack_royal_press", 40, "Royal body slam. Frame 1: the slime stretches tall and upward like a rising tower, crown steady on top, body narrow and vertical. Frame 2: crouched compression gathering power, wide and low. Frame 3: mid-leap airborne with the body rounded. Frame 4: crashed down splat wide and flat, spreading outward with the impact, crown tilted but attached. Every frame must be a clearly different silhouette. The crown must stay attached to the body in all frames; no detached fragments.", hit=24),
	          M("attack_slime_rain", 44, "Puffs cheeks (0-11), spits a spray of slime globs upward at 12, they fall on the targets around 30.", hit=30)],
	      [E("press_shockwave", 16, "impact", "ground", "ground_target", "attack_royal_press@24", "Green slime shockwave ring spreading on the ground with splashes."),
	       E("slime_glob_fall", 18, "impact", "front", "sky_above_target", "attack_slime_rain@24", "Several green slime globs falling from above and splatting."),
	       E("roar_burst", 20, "main", "front", "self", "roar@20", "Green slime droplets bursting outward with a roar ring.")], boss=True),
	# ---------- S2 ゴブリン街道 ----------
	enemy("E04", "ゴブリン", "small", ["#8fbf4a", "#6a3e1e", "#ffd48a", "#ffffff"],
	      "街道で待ち伏せする小柄なゴブリン。棍棒を振り回して殴りかかる。",
	      "A small green goblin with long pointed ears, a patched leather vest and shorts, grinning and holding a wooden club.",
	      A("melee", "single", "weapon", "密着（約25px）", "棍棒を振りかぶって叩きつける。", "0〜14f 振りかぶる／19f 命中／20〜32f 振り抜き"),
	      base() + [M("attack_club_bonk", 32, "Raises the club behind the head (0-14), swings down hard (15-18), bonks at 19, follow-through (20-32).", hit=19)],
	      [E("club_bonk_stars", 12, "impact", "front", "target", "attack_club_bonk@19", "Cartoon impact star burst with small dizzy stars.")]),
	enemy("E05", "ゴブリン弓兵", "small", ["#7aa83a", "#8a2a1a", "#e8c070", "#ffffff"],
	      "赤い頭巾のゴブリンの弓兵。後ろから矢を放ってくる。",
	      "A green goblin archer with a red pointed hood, leather armor and a short bow with a quiver of arrows.",
	      A("projectile", "single", "weapon", "遠距離（約140px）", "弓を引き絞って矢を放つ。", "0〜16f 引き絞る／18f 矢を放つ／命中は飛翔後"),
	      base() + [M("attack_bow_shot", 32, "Bow shot. Frame 1: reaching back for an arrow. Frame 2: bow raised and string drawn fully back, aiming forward. Frame 3: the moment of release, string snapped forward, arms extended with the bow. Frame 4: recovering, bow lowered. Exactly one complete goblin fully inside each cell; never any second partial head or body fragment.", hit=18)],
	      [E("arrow_flight", 12, "main", "front", "projectile", "attack_bow_shot@18", "A wooden arrow with a small motion trail flying straight."),
	       E("arrow_hit", 10, "impact", "front", "target", "attack_bow_shot@26", "Small splinter burst where the arrow hits.")]),
	enemy("E06", "オーク隊長", "large", ["#7aa040", "#8a2418", "#c8a060", "#ffffff"],
	      "ゴブリンたちを率いる大柄なオーク。鉄の肩当てに赤い腰布、こぶしの一撃が重い。",
	      "A burly green orc captain with tusks, a red topknot, iron pauldrons, a red sash and heavy leather armor.",
	      A("melee", "single", "weapon", "近距離（約35px）", "腕を振りかぶって叩き割る。3回目は雄叫びで地面を踏み鳴らし、周りを吹き飛ばす。", "smash: 0〜18f 溜め／24f 命中。stomp: 0〜20f 雄叫び／26f 踏み鳴らし命中"),
	      base(idle=32, walk_desc="Heavy stomping march, shoulders rolling.", death=40) + [
	          M("roar", 36, "Boss entrance: beats its chest and roars.", hit=20),
	          M("attack_iron_smash", 40, "Winds up a huge overhead blow (0-18), smashes down at 24, cracks the ground, recovers (25-40).", hit=24),
	          M("attack_war_stomp", 44, "Roars with arms wide (0-20), stomps at 26 sending a dust wave, settles (27-44).", hit=26)],
	      [E("smash_crack", 14, "impact", "ground", "ground_target", "attack_iron_smash@24", "Ground cracks and flying rock chips."),
	       E("stomp_wave", 18, "impact", "ground", "ground_target", "attack_war_stomp@26", "Expanding brown dust shockwave along the ground."),
	       E("roar_lines", 18, "main", "front", "self", "roar@20", "Rough roar shout lines radiating from the mouth.")], boss=True),
	# ---------- S3 亡者の墓地 ----------
	enemy("E07", "スケルトン", "medium", ["#efe6d0", "#6a3a5a", "#9a8fd0", "#ffffff"],
	      "墓地から起き上がった骸骨兵。ぼろ布をまとい、骨の腕で殴りかかる。",
	      "A cartoon skeleton warrior with a big skull, tattered purple cape and a belt, grinning.",
	      A("melee", "single", "weapon", "密着（約25px）", "骨の腕を大きく振って叩く。", "0〜14f 振りかぶり／18f 命中"),
	      base(walk_desc="Clacking jerky march, skull bobbing.", death_desc="Bones fall apart into a pile with the skull rolling.", hurt_desc="Violent hit reaction. Frame 1: neutral stance. Frame 2: the skeleton is jerked backward by the impact, skull tilted far back, both arms flailing upward, cape swinging. Frame 3: maximum recoil, body bent far backward nearly toppling, ribs wide, one foot lifting off the ground. Frame 4: recovering upright. The recoil must be a large unmistakable backward jerk, not a subtle lean.") + [
	          M("attack_bone_swipe", 32, "Dramatic wide swinging attack. Frame 1: the skeleton raises its bone arm high overhead in a huge windup, torso twisted backward, skull looking up at the raised hand. Frame 2: the arm sweeps horizontally forward in a wide arc, the whole torso rotating into the swing, cape flaring behind. Frame 3: maximum extension, arm stretched far forward at the end of the swipe, body lurched forward, nearly losing balance. Frame 4: recovering back to upright stance. Every frame must have a clearly different silhouette; the raised arm and the follow-through must be unmistakable.", hit=18)],
	      [E("bone_swipe_arc", 10, "main", "front", "weapon", "attack_bone_swipe@16", "Pale bone-white swipe arc with tiny bone chips.")]),
	enemy("E08", "ゴースト", "medium", ["#e8c8f0", "#9a6ac0", "#ffffff", "#ffffff"],
	      "ふわふわ漂う紫の幽霊。すり抜けるように近づき、冷たい手で触れる。攻撃をかわすことがある。",
	      "A translucent lilac ghost with a wispy tail, a sly grin and half-closed eyes, floating.",
	      A("melee", "single", "self", "近距離（約30px）", "すうっと迫って冷たい手でなでる。", "0〜14f 透けて迫る／18f 命中"),
	      [M("idle", 30, "Floating bob with a waving tail.", loop=True), M("float_move", 24, "Glides forward with a wavy tail.", loop=True),
	       M("hurt", 14, "Flickers transparent and jolts back."), M("death", 30, "Fades into sparkles drifting upward."),
	       M("attack_chill_touch", 32, "Fades semi-transparent (0-14), swoops in and touches at 18, drifts back (19-32).", hit=18)],
	      [E("chill_touch_frost", 12, "impact", "front", "target", "attack_chill_touch@18", "Pale purple frosty wisps swirling at the touch point.")]),
	enemy("E09", "リッチ", "large", ["#5a3a8a", "#1a1030", "#8af0c0", "#ffffff"],
	      "墓地の奥に潜む骸骨の大魔導師。緑の魂火を宿した杖で、地面一帯に呪いの魔法陣を広げる。",
	      "A tall skeletal lich sorcerer in a tattered deep-purple robe with a bone crown, glowing green eyes, holding a staff topped with a floating green soul flame.",
	      A("aoe", "area", "weapon", "範囲（約100px）", "杖を掲げて敵陣の地面に呪いの魔法陣を描き、緑の魂火を噴き上げる。3回目は空から魂の流星を降らせる。", "curse: 0〜20f 詠唱／24f 魔法陣／30f 噴き上げ命中。meteor: 0〜22f 詠唱／34f 着弾"),
	      [M("idle", 36, "Floats slightly with robe swaying and staff flame flickering.", loop=True),
	       M("float_move", 30, "Glides forward, robe trailing.", loop=True), M("hurt", 16, "Robe flutters back, eyes flare."),
	       M("death", 44, "Frame 1: he staggers, robe flaring, crown tilting. Frame 2: his skeletal body collapsing inside the robe, knees hitting the ground. Frame 3: the robe crumpling into a heap, crown rolling off, soul flame weakening. Frame 4: only the empty robe heap, fallen crown and a faint wisp of soul flame on the ground, no upright figure. The collapse must progress gradually; the full figure stays inside the cell with margins at the top edge in every frame."),
	       M("roar", 40, "Boss entrance: raises the staff and cackles, green flames flare.", hit=24),
	       M("attack_curse_circle", 44, "Raises the staff and chants (0-20), a cursed circle appears under the targets at 24, green soul fire erupts at 30.", hit=30),
	       M("attack_soul_meteor", 50, "Frame 1: he lifts both arms, robe sleeves rising, fully inside the cell with feet visible. Frame 2: arms raised high, green soul flames gathering above his staff. Frame 3: he swings both arms downward hurling the soul fire forward. Frame 4: recovering his stance, staff lowered, feet fully visible inside the cell. His whole body including feet must stay inside the cell with empty margins in all frames; never crop his feet at the bottom edge.", hit=34)],
	      [E("curse_circle", 20, "main", "ground", "ground_target", "attack_curse_circle@24", "A sickly green rune circle with skull glyphs on the ground."),
	       E("soul_fire_eruption", 16, "impact", "front", "target", "attack_curse_circle@30", "Green ghostly flames erupting upward."),
	       E("soul_meteor", 28, "impact", "front", "sky_above_target", "attack_soul_meteor@26",
	       "Large green soul-fire meteors with long bright flame trails streaking down, bursting into a wide eruption of green flames and embers on impact.",
	       frame_labels_en=[
	        "a single small green meteor with a long flame trail entering from the top, no ground fire yet",
	        "several meteors streaking down, the first small impact flash appearing at the bottom",
	        "the main impact, a wide eruption of green flames bursting outward at the bottom with embers flying up",
	        "the eruption at full width, flames curling upward with drifting embers",
	        "the aftermath, low dying green flames and floating ember sparks fading out",
	       ], scale_mult=1.6),
	       E("lich_aura", 24, "main", "back", "self", "roar@10", "Dark purple aura with green motes around the lich.")], boss=True),
	# ---------- S4 溶岩要塞 ----------
	enemy("E10", "火蜥蜴", "medium", ["#ff7a2c", "#a8301a", "#ffd24a", "#ffffff"],
	      "溶岩の割れ目に棲む火の蜥蜴。背中の炎のトサカを揺らし、噛みついた相手を燃やす。",
	      "A red-orange fire salamander lizard with a flaming crest along its back, glowing yellow belly and a flame-tipped tail, low four-legged stance.",
	      A("melee", "single", "weapon", "密着（約25px）", "低く構えて噛みつき、炎を移して燃やす。", "0〜12f 構える／17f 噛みつき命中／燃え移り"),
	      base(walk_desc="Low four-legged crawl with a swishing flame tail.") + [
	          M("attack_flame_bite", 32, "Lowers its head (0-12), lunges and bites at 17 with flames flaring from the jaws, backs off (18-32).", hit=17)],
	      [E("flame_bite_burst", 12, "impact", "front", "target", "attack_flame_bite@17", "Small orange flame burst with embers."),
	       E("burn_embers", 20, "after", "front", "target", "attack_flame_bite@19", "Lingering embers and small flames (burn).")]),
	enemy("E11", "火炎精霊", "medium", ["#ffb03a", "#ff4a1a", "#fff2a0", "#ffffff"],
	      "炎がそのまま形をとった精霊。宙に浮かび、火の玉を投げ込んで周りを焼く。",
	      "A floating fire elemental spirit made of swirling flames with a bright core face, flame arms and no legs, a wispy flame tail.",
	      A("projectile", "area", "weapon", "遠距離（約130px）・着弾点の周囲約40px", "両手に火を集めて火の玉を投げ、着弾点で爆ぜる。", "0〜16f 火を集める／18f 投擲／28f 着弾爆発"),
	      [M("idle", 30, "Flames flicker and swirl while hovering.", loop=True), M("float_move", 24, "Drifts forward, flame tail streaming.", loop=True),
	       M("hurt", 14, "Flames gutter and shrink."), M("death", 30, "Flares bright and puffs out into smoke."),
	       M("attack_fireball", 34, "Gathers fire between its hands (0-16), hurls a fireball at 18, flames surge (19-34).", hit=28)],
	      [E("fireball_flight", 10, "main", "front", "projectile", "attack_fireball@18", "A roaring fireball with a flame trail."),
	       E("fireball_explosion", 14, "impact", "front", "target", "attack_fireball@28", "Orange fire explosion with smoke puffs.")]),
	enemy("E12", "溶岩巨人", "huge", ["#3a2a2a", "#ff5a1a", "#ffd24a", "#ffffff"],
	      "溶岩要塞の門番。黒い岩の体の割れ目から溶岩が光る巨人。拳で地面を割り、溶岩を噴き出させる。",
	      "A towering lava giant with a body of black volcanic rock plates, glowing orange lava in the cracks, molten fists and burning eyes.",
	      A("aoe", "area", "weapon", "範囲（約80px）", "両拳を振り上げて地面を叩き割り、割れ目から溶岩を噴き上げる。3回目は溶岩の塊を投げつける。", "slam: 0〜22f 振り上げ／28f 叩き割り命中。boulder: 0〜20f 持ち上げ／22f 投擲／34f 着弾"),
	      base(idle=36, walk_desc="Slow earth-shaking stride, lava dripping.", death=44, death_desc="Death by cooling and collapse. Frame 1: alive and upright, lava glowing. Frame 2: lava veins dimming to grey, body slumping forward, one knee dropping. Frame 3: torso breaking apart, arms crumbling, body falling to the ground in pieces. Frame 4: only a low pile of grey-black rubble with faint embers on the ground, no upright body at all; never a standing or small full body in frame 4.") + [
	          M("roar", 40, "Boss entrance: rises up, lava bursting from its cracks.", hit=22),
	          M("attack_magma_slam", 44, "Raises both fists (0-22), slams the ground at 28 splitting it, lava geysers, recovers (29-44).", hit=28),
	          M("attack_lava_boulder", 46, "Rips up a glowing lava boulder (0-20), hurls it at 22, it crashes at 34.", hit=34)],
	      [E("magma_geyser", 18, "impact", "ground", "ground_target", "attack_magma_slam@28", "Lava geysers bursting from cracks in the ground."),
	       E("lava_boulder", 12, "main", "front", "projectile", "attack_lava_boulder@22", "A molten boulder trailing smoke."),
	       E("boulder_impact", 16, "impact", "front", "target", "attack_lava_boulder@34", "Lava splash explosion with rock shards.")], boss=True),
	# ---------- S5 氷結山脈 ----------
	enemy("E13", "氷狼", "medium", ["#d8f0ff", "#5aa0d0", "#ffffff", "#ffffff"],
	      "雪山を駆ける白銀の狼。氷の牙で噛みつき、相手の足を凍えさせて鈍らせる。",
	      "A sleek silver-white ice wolf with frosty blue markings, icicle spikes on its back and glowing pale blue eyes.",
	      A("melee", "single", "weapon", "密着（約25px）", "飛びかかって氷の牙で噛み、霜で動きを鈍らせる。", "0〜12f 身をかがめる／16f 噛みつき命中／鈍足"),
	      base(walk_id="dash_run", walk_desc="Fast loping run, breath misting.") + [
	          M("attack_frost_fang", 30, "Crouches (0-12), leaps and bites at 16 with frost, lands (17-30).", hit=16)],
	      [E("frost_fang_bite", 10, "impact", "front", "target", "attack_frost_fang@16", "Icy bite arcs with ice crystals."),
	       E("slow_frost", 20, "after", "ground", "ground_target", "attack_frost_fang@18", "Frost patch spreading on the ground (slow).")]),
	enemy("E14", "氷魔導士", "medium", ["#9fe0ff", "#3a5aa0", "#ffffff", "#ffffff"],
	      "氷の杖を持つ魔導士。氷の槍を放ち、当たった相手を凍らせる。",
	      "An ice mage in a deep-blue hooded robe with frost fur trim, a pale face with a scarf, holding a crystal ice staff.",
	      A("projectile", "single", "weapon", "遠距離（約130px）", "杖に冷気を集め、氷の槍を撃ち出す。当たると凍りつく。", "0〜16f 冷気を集める／18f 発射／26f 命中・凍結"),
	      base() + [M("attack_ice_lance", 34, "Points the staff and gathers frost (0-16), fires an ice lance at 18, robe flutters (19-34).", hit=26)],
	      [E("ice_lance", 10, "main", "front", "projectile", "attack_ice_lance@18", "A sharp ice lance with frosty mist trail."),
	       E("freeze_block", 18, "impact", "front", "target", "attack_ice_lance@26", "Ice crystals forming around the target (freeze).")]),
	enemy("E15", "氷竜", "huge", ["#c8ecff", "#4a8ac0", "#ffffff", "#ffffff"],
	      "氷結山脈の頂に棲む白い竜。翼から吹雪を巻き起こし、氷のブレスで一帯を凍てつかせる。",
	      "A majestic ice dragon with pale blue-white scales, frosted crystal horns, translucent icy wings and a long tail with ice spikes.",
	      A("breath", "area", "weapon", "範囲（約120px）・前方を扇状に", "首をのけぞらせて冷気を溜め、氷のブレスを吹きつけて一帯を凍らせる。3回目は翼で吹雪を起こし、氷柱を降らせる。", "breath: 0〜22f 溜め／26f 吐き始め／32f 命中・鈍足。blizzard: 0〜24f 羽ばたき／36f 氷柱着弾"),
	      [M("fly_idle", 36, "Hovering in place in a fully airborne posture. Frame 1: body horizontal with wings raised, all four legs folded tightly beneath the belly, feet and claws pulled upward close to the body. Frame 2: wings mid-downstroke, body suspended with empty air below the belly. Frame 3: wings fully down, legs still folded up and partly hidden by the torso. Frame 4: wings rising. The lowest silhouette is the smooth belly and tail, never vertical weight-bearing legs; never standing, walking or touching ground. Wing flap positions must differ in every frame.", loop=True), M("fly", 30, "Flying forward through the air. Frame 1: fully airborne in a horizontal posture, wings raised high, all four legs folded tightly beneath the belly with feet and claws pulled upward. Frame 2: wings sweeping down in a powerful flap while the tucked legs stay close to the torso. Frame 3: gliding with wings spread, body horizontal, legs folded under the smooth belly. Frame 4: wings rising again. The dragon must be clearly airborne with no standing posture, no walking legs, no vertical legs reaching downward and no ground contact; wing positions must differ clearly in every frame.", loop=True),
	       M("hurt", 16, "Rears back with a hiss."), M("death", 48, "Frozen shattering. Frame 1: rearing in pain as frost covers the body. Frame 2: ice crystals growing over the torso. Frame 3: the frozen body cracking and breaking apart. Frame 4: only scattered ice shards and frost mist on the ground, no standing figure. The sequence must end destroyed; never return to a standing pose in frame 4."),
	       M("roar", 40, "Boss entrance: spreads its wings and roars, snow swirling.", hit=24),
	       M("attack_frost_breath", 48, "Rears its head and inhales (0-22), breathes a cone of ice at 26, hits at 32, closes its jaws (33-48).", hit=32),
	       M("attack_blizzard", 52, "Beats its wings (0-24), a blizzard brings icicles crashing down at 36.", hit=36)],
	      [E("frost_breath_cone", 18, "main", "front", "weapon", "attack_frost_breath@26", "A wide cone of icy breath with snow particles."),
	       E("frost_ground", 20, "impact", "ground", "ground_target", "attack_frost_breath@32", "Ice spreading over the ground with frost spikes (slow)."),
	       E("icicle_rain", 18, "impact", "front", "sky_above_target", "attack_blizzard@28", "Icicles falling and shattering.")], boss=True),
	# ---------- S6 暗黒城 ----------
	enemy("E16", "暗黒騎士", "large", ["#2a2a3a", "#7a4aa0", "#c8b0ff", "#ffffff"],
	      "暗黒城の衛兵。黒い全身鎧と大盾で攻撃を受け止め、大剣で斬り伏せる。",
	      "A dark knight in black full plate armor with purple trim, a horned helm with a glowing violet visor slit, a tower shield and a broad sword.",
	      A("melee", "single", "weapon", "近距離（約35px）", "大盾で受けながら前に出て、大剣で袈裟斬りにする。受けるダメージを減らす。", "0〜16f 構える／22f 斬撃命中"),
	      base(idle=32, walk_desc="Slow armored march behind the shield.") + [
	          M("attack_dark_cleave", 38, "Raises the sword behind the shield (0-16), cleaves diagonally at 22, settles behind the shield (23-38).", hit=22),
	          M("guard", 24, "Braces behind the tower shield, violet light on the rim.")],
	      [E("dark_cleave_arc", 12, "main", "front", "weapon", "attack_dark_cleave@20", "A heavy violet-black sword slash arc."),
	       E("shield_ward", 20, "main", "front", "self", "guard@4", "Violet ward glow on the shield (damage reduction).")]),
	enemy("E17", "影の刺客", "medium", ["#2a2030", "#a03a5a", "#e8e0ff", "#ffffff"],
	      "影から影へ渡る暗殺者。最初の一撃が特に鋭い双短剣の使い手。",
	      "A slim shadow assassin in a dark hooded outfit and mask, glowing red eyes, a long scarf and twin curved daggers.",
	      A("melee", "single", "weapon", "密着（約25px）", "影に沈んで背後から現れ、双短剣で交差斬り。初撃が強い。", "0〜10f 影に沈む／14f 出現／18f 交差斬り命中"),
	      base(walk_id="dash_run", walk_desc="Fast low dash with the scarf trailing.") + [
	          M("attack_shadow_strike", 32, "Melts into shadow (0-10), reappears at 14 and slashes crosswise at 18, vanishes back (19-32).", hit=18)],
	      [E("shadow_x_slash", 10, "impact", "front", "target", "attack_shadow_strike@18", "A sharp crimson X-shaped double slash."),
	       E("shadow_smoke", 14, "main", "back", "self", "attack_shadow_strike@2", "Black smoke puffs as it sinks into shadow.")]),
	enemy("E18", "死の騎士", "huge", ["#1a1a24", "#6aff9a", "#c0c0d0", "#ffffff"],
	      "暗黒城の主。骸骨の馬にまたがり、死の大鎌を振るう騎士。攻撃を受けると即座に斬り返す。",
	      "A death knight riding a skeletal nightmare horse, wearing spiked black armor with a ragged cape, ghostly green fire in the eyes, wielding a huge scythe.",
	      A("melee", "area", "weapon", "近距離（約50px）・前方を薙ぐ", "大鎌で前方を大きく薙ぎ払う。受けた攻撃には斬り返しで応じる。3回目は冥府の騎馬突撃。", "reap: 0〜20f 振りかぶり／26f 薙ぎ払い命中。charge: 0〜16f 馬が棹立ち／30f 突撃命中"),
	      base(idle=36, walk_desc="The skeletal horse trots, cape billowing.", death=48, death_desc="Horse collapses, the knight dissolves into green ghost fire.") + [
	          M("roar", 40, "Boss entrance: the horse rears and the knight raises the scythe.", hit=24),
	          M("attack_death_reap", 44, "Draws the scythe back (0-20), reaps in a wide arc at 26, spins it back (27-44).", hit=26),
	          M("attack_nether_charge", 48, "Horse rears (0-16), charges forward wreathed in green fire, impact at 30, wheels around (31-48).", hit=30),
	          M("counter", 20, "Instant parry and riposte slash.", hit=10)],
	      [E("reap_arc", 14, "main", "front", "weapon", "attack_death_reap@24", "A huge ghostly green scythe arc."),
	       E("nether_charge_trail", 20, "main", "back", "self", "attack_nether_charge@16", "Green ghost fire trail behind the charging horse."),
	       E("charge_impact", 14, "impact", "front", "target", "attack_nether_charge@30", "Green fire impact burst."),
	       E("counter_flash", 10, "impact", "front", "weapon", "counter@10", "A quick bright riposte slash.")], boss=True),
	# ---------- S7 古代機械都市 ----------
	enemy("E19", "機械兵", "medium", ["#c8a050", "#5a4a3a", "#7af0ff", "#ffffff"],
	      "古代都市を守る真鍮の機械兵。腕のピストンで連続パンチを繰り出す。",
	      "A brass clockwork soldier robot with riveted plates, a round head with a single cyan eye lens, piston arms and gear joints.",
	      A("melee", "single", "weapon", "密着（約25px）", "ピストンの腕で2連続のパンチ。", "0〜12f 蒸気を溜める／16f・22f 連撃命中"),
	      base(walk_desc="Clanking heavy walk. Frame 1: mid-stride with left leg forward, body leaning ahead. Frame 2: both feet passing under the body, wind-up key spinning. Frame 3: right leg forward mid-stride. Frame 4: feet passing again. Exactly one complete robot fully inside each cell; never any second partial robot or detached body parts in the frame.", death_desc="Sparks, gears pop out and it topples over.") + [
	          M("attack_piston_combo", 36, "Piston punch combo. Frame 1: right arm pulled back coiled, steam building. Frame 2: right fist punching far forward with the arm piston-extended, body rotating into the blow. Frame 3: left fist punching forward, right arm retracted. Frame 4: both arms back, steam venting. Exactly one complete robot fully inside each cell; never any second partial robot or detached parts.", hit=22, hits=[16, 22])],
	      [E("piston_punch_spark", 8, "impact", "front", "target", "attack_piston_combo@16", "Brass spark burst with a small steam puff."),
	       E("piston_punch_spark2", 8, "impact", "front", "target", "attack_piston_combo@22", "Second brass spark burst.")]),
	enemy("E20", "砲撃機", "medium", ["#a88040", "#4a4030", "#ffb03a", "#ffffff"],
	      "背中に大砲を積んだ四脚の機械。遠くから砲弾を撃ち込んでくる。",
	      "A four-legged clockwork artillery walker with a brass cannon on its back, smoking chimney and copper plating.",
	      A("projectile", "single", "weapon", "超遠距離（約150px）", "脚を踏ん張って砲身を上げ、砲弾を撃ち込む。", "0〜16f 照準／18f 発射／30f 着弾爆発"),
	      base(walk_desc="Clanking four-legged walk.") + [
	          M("attack_cannon_shot", 38, "Braces its legs and raises the cannon (0-16), fires at 18 with recoil and smoke, resets (19-38).", hit=30)],
	      [E("cannon_muzzle", 8, "main", "front", "weapon", "attack_cannon_shot@18", "Cannon muzzle flash and smoke ring."),
	       E("cannon_shell", 12, "main", "front", "projectile", "attack_cannon_shot@18", "An iron cannonball arcing with a smoke trail."),
	       E("shell_explosion", 14, "impact", "front", "target", "attack_cannon_shot@30", "Orange explosion with brass shrapnel.")]),
	enemy("E21", "古代機神", "huge", ["#d0a040", "#3a3a4a", "#7af0ff", "#ffffff"],
	      "古代機械都市の中枢を守る巨大な機神。胸の主砲から光線を放ち、肩の砲で一帯を砲撃する。",
	      "A colossal ancient machine god of brass and dark iron, a glowing cyan core in its chest, shoulder cannons, huge gear wings on its back.",
	      A("beam", "line", "weapon", "直線（約160px）", "胸の主砲に光を溜め、前方一直線を光線で薙ぐ。3回目は肩の砲で一帯を絨毯砲撃。", "beam: 0〜24f 充填／28f 発射／30〜40f 照射。barrage: 0〜18f 展開／30f 着弾"),
	      base(idle=36, walk_desc="Slow massive stride, gears turning.", death=48, death_desc="Core flickers out, plates fall off, it kneels and powers down.") + [
	          M("roar", 40, "Boss entrance: gear wings unfold and the core lights up.", hit=24),
	          M("attack_core_beam", 50, "Chest core charges (0-24), fires a beam at 28 sweeping forward (28-40), vents (41-50).", hit=32),
	          M("attack_barrage", 48, "Opens shoulder cannons (0-18), fires volleys that rain down at 30.", hit=30)],
	      [E("core_charge", 24, "anticipation", "front", "self", "attack_core_beam@0", "Cyan energy gathering into the chest core."),
	       E("core_beam", 14, "main", "front", "weapon", "attack_core_beam@28", "A thick cyan energy beam."),
	       E("barrage_shells", 18, "impact", "front", "sky_above_target", "attack_barrage@22", "Shells raining down and exploding.")], boss=True),
	# ---------- S8 深淵宮殿 ----------
	enemy("E22", "堕天兵", "medium", ["#4a3a6a", "#c8a0ff", "#f0e0ff", "#ffffff"],
	      "深淵に堕ちた天の兵士。黒ずんだ羽と槍を持ち、鎧の隙間を貫く一撃は防御を無視する。",
	      "A fallen angel soldier with dark tattered wings, cracked dark-violet armor and a halo fragment, holding a long spear.",
	      A("melee", "single", "weapon", "近距離（約40px）", "槍を引いて溜め、鎧を無視して貫く突き。", "0〜14f 構える／20f 突き命中"),
	      base(walk_desc="Marches with wings half-spread.") + [
	          M("attack_piercing_thrust", 34, "Draws the spear back (0-14), thrusts at 20 with a violet streak, withdraws (21-34).", hit=20)],
	      [E("pierce_streak", 10, "impact", "front", "target", "attack_piercing_thrust@20", "A violet piercing streak bursting through the target.")]),
	enemy("E23", "深淵術師", "medium", ["#3a1a5a", "#a35cff", "#7af0ff", "#ffffff"],
	      "深淵の魔力を操る術師。敵の足元に紫の呪いを張り、力を弱める。",
	      "An abyss sorcerer in a dark purple robe with eye patterns, a masked face, floating orbs of violet energy around the hands.",
	      A("aoe", "area", "ground", "範囲（約70px）", "両手の魔球から呪いを放ち、敵の足元に弱体化の紋を広げる。", "0〜18f 詠唱／24f 紋が広がる命中"),
	      base(walk_desc="Glides forward with orbs circling.") + [
	          M("attack_hex_field", 38, "Raises the orbs and chants (0-18), a violet hex sigil spreads under the targets at 24, fades (25-38).", hit=24)],
	      [E("hex_sigil", 20, "main", "ground", "ground_target", "attack_hex_field@20", "A violet eye-shaped hex sigil on the ground (weaken)."),
	       E("hex_orbs", 18, "anticipation", "front", "self", "attack_hex_field@0", "Violet orbs swirling and gathering.")]),
	enemy("E24", "深淵王", "huge", ["#2a1040", "#a35cff", "#ffd24a", "#ffffff"],
	      "深淵宮殿の玉座に君臨する王。冠と外套をまとい、周りの敵をまとめて弱らせる。",
	      "An abyss king with a towering dark crown, a flowing violet-black cloak with gold trim, glowing eyes in shadow, holding a scepter with a violet gem.",
	      A("aoe", "area", "weapon", "範囲（約120px）", "王笏を掲げて深淵の重圧を広げ、範囲内の敵をまとめて弱らせる。3回目は深淵の門を開き、闇の手を地面から伸ばす。", "pressure: 0〜20f 掲げる／28f 波動命中。gate: 0〜24f 門を開く／36f 闇の手命中"),
	      base(idle=36, walk_desc="Slow regal stride, cloak flowing.", death=48, death_desc="The crown falls, it dissolves into violet smoke.") + [
	          M("roar", 40, "Boss entrance: rises from the throne and spreads the cloak.", hit=24),
	          M("attack_abyss_pressure", 44, "Raises the scepter (0-20), a violet pressure wave pulses out at 28.", hit=28),
	          M("attack_abyss_gate", 52, "Opens a dark gate (0-24), shadow hands burst from the ground at 36.", hit=36)],
	      [E("pressure_wave", 18, "impact", "ground", "ground_target", "attack_abyss_pressure@28", "Violet ring wave flattening the ground (weaken)."),
	       E("shadow_hands", 20, "impact", "front", "target", "attack_abyss_gate@34", "Shadowy hands clawing up from the ground."),
	       E("king_aura", 24, "main", "back", "self", "roar@8", "Violet aura with gold sparks.")], boss=True),
	# ---------- S9 虚空神殿 ----------
	enemy("E25", "星獣", "large", ["#3a4a9a", "#7af0ff", "#ffffff", "#ffffff"],
	      "星空の模様をもつ神獣。星の障壁を張って攻撃を防ぎながら前進する。",
	      "A large celestial beast like a stag-lion with a starry night-sky pattern on its fur, crystal antlers and a glowing mane.",
	      A("melee", "single", "weapon", "近距離（約35px）", "星の角で突き上げる。自身に星の障壁を張る。", "0〜16f 頭を下げる／22f 突き上げ命中"),
	      base(idle=32, walk_desc="Proud stride, mane sparkling.") + [
	          M("attack_star_horn", 36, "Lowers the antlers (0-16), tosses upward at 22 with starlight, recovers (23-36).", hit=22),
	          M("barrier", 30, "Raises its head, a starry barrier forms around it.")],
	      [E("star_horn_burst", 12, "impact", "front", "target", "attack_star_horn@22", "Burst of small stars and cyan sparkles."),
	       E("star_barrier", 24, "main", "front", "self", "barrier@6", "A transparent starry dome barrier.")]),
	enemy("E26", "虚空狩人", "medium", ["#1a1a2a", "#7af0ff", "#c0f0ff", "#ffffff"],
	      "虚空を渡る素早い狩人。光の刃で目にも止まらぬ連撃を浴びせる。",
	      "A sleek void hunter in dark armor with cyan glowing lines, a visored helmet and twin light blades on its forearms.",
	      A("melee", "single", "weapon", "密着（約25px）", "瞬間移動で間合いを詰め、光の刃で3連撃。", "0〜8f 瞬間移動／12f・16f・20f 連撃命中"),
	      base(walk_id="dash_run", walk_desc="Very fast dash leaving afterimages.") + [
	          M("attack_void_flurry", 32, "Blinks forward (0-8), slashes at 12, 16 and 20, blinks back (21-32).", hit=20, hits=[12, 16, 20])],
	      [E("flurry_slashes", 12, "main", "front", "weapon", "attack_void_flurry@12", "Three rapid cyan light slashes."),
	       E("blink_afterimage", 10, "anticipation", "back", "self", "attack_void_flurry@0", "Cyan afterimage streak.")]),
	enemy("E27", "虚空竜", "huge", ["#0a0a1a", "#7af0ff", "#c8a0ff", "#ffffff"],
	      "虚空神殿に巣くう、星の闇をまとった竜。虚空のブレスで一帯を消し飛ばす。",
	      "A void dragon with a pitch-black body full of tiny stars like the night sky, glowing cyan cracks, nebula-colored wings and a crown of crystal horns.",
	      A("breath", "area", "weapon", "範囲（約130px）", "翼を広げて星の光を溜め、虚空のブレスで前方一帯を薙ぎ払う。3回目は空に虚空の裂け目を開き、星を降らせる。", "breath: 0〜24f 溜め／28f 吐き始め／34f 命中。starfall: 0〜24f 裂け目／38f 着弾"),
	      [M("fly_idle", 36, "Hovering in place. Frame 1: airborne with wings raised. Frame 2: wings mid-downstroke. Frame 3: wings fully down, body slightly lifted. Frame 4: wings rising. The dragon must look airborne with folded legs, never standing on legs; wing flap positions must differ in every frame.", loop=True), M("fly", 30, "Flying forward through the air. Frame 1: fully airborne, wings raised high above the body, legs tucked. Frame 2: wings sweeping downward in a powerful flap. Frame 3: gliding with wings spread wide, body horizontal. Frame 4: wings rising again. The dragon must be clearly flying with legs tucked and no ground-contact standing posture; the wing positions must differ clearly in every frame.", loop=True),
	       M("hurt", 16, "Roars and recoils, stars scattering."), M("death", 48, "Death by dispersing into stardust in four strictly progressive stages. Frame 1: alive and fully solid, wings spread. Frame 2: body convulsing and slumping lower, only the wing tips and tail tip dissolving into glowing star particles, body still mostly solid. Frame 3: more than half of the body dissolved into a swirling cloud of stars, only the chest and head still partly solid, visibly smaller and lower than frame 2. Frame 4: only a fading swirl of star particles and a faint outline of stardust low on the ground, no solid body parts at all. The dissolution must only ever increase: once a body part dissolves it never becomes solid again, and each frame is smaller and less solid than the one before."),
	       M("roar", 40, "Mighty void roar. Frame 1: inhaling, chest swelling, wings spreading. Frame 2: head rearing back. Frame 3: head thrust forward and up, jaws wide open in a full roar, wings spread at maximum. Frame 4: settling back with wings partially folded, mouth closing. The dragon must keep the same size and wings in every frame; never shrink, never lose the wings.", hit=24),
	       M("attack_void_breath", 50, "Inhales starlight (0-24), breathes a void stream at 28, hits at 34, closes (35-50).", hit=34),
	       M("attack_starfall", 54, "Opens a rift in the sky (0-24), stars fall onto the targets at 38.", hit=38)],
	      [E("void_breath", 24, "main", "front", "weapon", "attack_void_breath@28",
	       "A cone of void dragon breath: deep violet-blue liquid flame streaming horizontally to the right, narrow at the left origin and widening toward the right, its body made of swirling smoke filaments and cyan star sparkles with an irregular wispy silhouette and small transparent gaps between the filaments, a bright violet core line running through the middle. Never a solid filled rectangle or uniform blob.",
	       frame_labels_en=[
	        "at ignition, a short narrow jet just leaving the origin point at the left",
	        "extending rightward, the cone half-extended with visible swirling filaments",
	        "at full extension, the wide cone filling the stream with billowing wisps at its edges",
	        "beginning to dissipate, the far end breaking into separate curling wisps",
	        "almost dissipated, only sparse faint violet mist and a few star sparkles drifting",
	       ], scale_mult=1.5),
	       E("void_burst", 16, "impact", "front", "target", "attack_void_breath@34", "Implosion burst of dark energy."),
	       E("starfall", 20, "impact", "front", "sky_above_target", "attack_starfall@30", "Glowing stars falling and exploding.")], boss=True),
	# ---------- S10 終焉の聖域 ----------
	enemy("E28", "神殿守護者", "large", ["#f0e0b0", "#c8a040", "#fff8e0", "#ffffff"],
	      "終焉の聖域を守る白金の守護像。大盾で受け止め、受けるダメージを減らす。",
	      "A towering white-and-gold temple guardian statue with a serene mask, a halo ring, a massive ornate shield and a spear.",
	      A("melee", "single", "weapon", "近距離（約35px）", "大盾ごと押し込み、槍で突く。受けるダメージを減らす。", "0〜16f 構える／22f 突き命中"),
	      base(idle=32, walk_desc="Slow solemn advance, halo glowing.") + [
	          M("attack_holy_thrust", 36, "Braces behind the shield (0-16), thrusts the spear at 22, returns to guard (23-36).", hit=22),
	          M("guard", 24, "Raises the shield, golden light.")],
	      [E("holy_thrust_burst", 12, "impact", "front", "target", "attack_holy_thrust@22", "Golden holy light burst."),
	       E("holy_ward", 20, "main", "front", "self", "guard@4", "Golden ward on the shield.")]),
	enemy("E29", "終焉の使徒", "medium", ["#f0f0ff", "#ffd24a", "#c8a0ff", "#ffffff"],
	      "終焉を告げる使徒。光の輪から裁きの光を降らせ、広い範囲を焼く。",
	      "An apostle of the end in white and gold robes with six small light wings, a blindfold and a floating halo of light runes.",
	      A("aoe", "area", "sky", "広範囲（約120px）", "光輪を掲げ、空から裁きの光柱を降らせる。", "0〜20f 光輪が広がる／30f 光柱着弾"),
	      [M("idle", 30, "Floats serenely, halo rotating.", loop=True), M("float_move", 24, "Glides forward, wings fluttering.", loop=True),
	       M("hurt", 14, "Halo flickers, recoils."), M("death", 36, "Dissolves into feathers of light."),
	       M("attack_judgment_light", 40, "Raises the halo (0-20), pillars of light strike the targets at 30.", hit=30)],
	      [E("judgment_pillars", 20, "impact", "front", "sky_above_target", "attack_judgment_light@22", "Pillars of golden judgment light striking down."),
	       E("halo_spread", 20, "anticipation", "back", "self", "attack_judgment_light@0", "Expanding halo of light runes.")]),
	enemy("E30", "終焉神", "huge", ["#fff8e0", "#ffd24a", "#7a4aa0", "#ffffff"],
	      "終焉の聖域の最奥にいる神。光と闇の翼をもち、障壁で身を守りながら世界の終わりを告げる光で全てを焼き払う。",
	      "A god of the end with one wing of light and one of darkness, golden armor robes, a giant halo of runes behind it, faceless glowing visage, holding a scepter of light.",
	      A("beam", "area", "sky", "広範囲（約160px）", "光輪から終焉の光を放ち、広い範囲を焼き払う。障壁で身を守る。3回目は光と闇の翼を広げ、裁きの大爆発を起こす。", "ray: 0〜24f 光輪が回る／32f 照射命中。cataclysm: 0〜30f 翼を広げる／40f 大爆発"),
	      [M("idle", 40, "Floats, halo slowly rotating, wings shifting.", loop=True), M("float_move", 30, "Glides forward majestically.", loop=True),
	       M("hurt", 16, "The halo cracks briefly, it recoils."), M("death", 60, "The halo shatters, it fades into falling light and dark feathers."),
	       M("roar", 48, "Boss entrance: wings unfold, halo blazes, light pours down.", hit=28),
	       M("attack_end_ray", 50, "The halo spins up (0-24), rays of ending light fire at 32, fade (33-50).", hit=32),
	       M("attack_cataclysm", 60, "Spreads both wings (0-30), a cataclysmic explosion of light and dark at 40.", hit=40),
	       M("barrier", 30, "A rune barrier forms around it.")],
	      [E("end_ray", 16, "main", "front", "weapon", "attack_end_ray@30", "Golden rays of light with violet edges."),
	       E("cataclysm_blast", 24, "impact", "front", "target", "attack_cataclysm@40", "Huge explosion of golden light and violet darkness."),
	       E("god_barrier", 24, "main", "front", "self", "barrier@6", "Golden rune barrier sphere."),
	       E("god_aura", 30, "main", "back", "self", "roar@10", "Light and dark aura swirling.")], boss=True),
]


def main() -> None:
	masters = {e["id"]: e for e in json.load(open(f"{ROOT}/data/enemies.json", encoding="utf-8"))}
	errors = []
	for d in D:
		apply_fx_overrides(d["id"], d["effects"])
		m = masters[d["id"]]
		if m["name"] != d["name"]:
			errors.append(f"{d['id']} name {d['name']} != {m['name']}")
		d["role"] = m["role"]
		d["ability"] = m["ability_text"]
		ids = {x["id"] for x in d["motions"]}
		for need in ("idle", "hurt", "death"):
			if need == "idle" and any(k.endswith("idle") for k in ids):
				continue
			if need not in ids:
				errors.append(f"{d['id']} no {need}")
		if not any(k.startswith("attack") for k in ids):
			errors.append(f"{d['id']} no attack")
		if d["boss"] and "roar" not in ids:
			errors.append(f"{d['id']} boss without roar")
		for mo in d["motions"]:
			if "hit_frame" in mo and not (0 < mo["hit_frame"] < mo["frames"]):
				errors.append(f"{d['id']} {mo['id']} hit out of range")
		for e in d["effects"]:
			mid, fr = e["sync"].split("@")
			if mid not in ids:
				errors.append(f"{d['id']} effect {e['id']} syncs to missing {mid}")
			elif not (0 <= int(fr) < next(x["frames"] for x in d["motions"] if x["id"] == mid)):
				errors.append(f"{d['id']} effect {e['id']} frame out of range")
	if len(D) != 30:
		errors.append(f"count {len(D)}")
	if errors:
		print("\n".join(errors))
		sys.exit(1)
	with open(f"{ROOT}/data/enemy_designs.json", "w", encoding="utf-8", newline="\n") as f:
		json.dump(D, f, ensure_ascii=False, indent=2)
		f.write("\n")
	lines = ["# 敵のデザインバイブル（30体）", "", "`tools/bible/enemies.py` から生成（data/enemy_designs.json と同じ内容）。敵は右向き。ボスは登場の咆哮と、3回に1回の大技を持つ。", ""]
	for d in D:
		lines.append(f"## {d['id']} {d['name']}（{d['role']}・{d['ability']}{'・ボス' if d['boss'] else ''}）")
		lines.append("")
		lines.append(d["concept_ja"])
		lines.append("")
		lines.append(f"- 攻撃：{d['attack']['description_ja']}（{d['attack']['range_feel']}）")
		lines.append(f"- タイミング：{d['attack']['hit_timing_ja']}")
		lines.append("- モーション：" + "、".join(f"{m['id']} {m['frames']}f" + (f"（命中 {m['hit_frame']}f）" if "hit_frame" in m else "") for m in d["motions"]))
		lines.append("- 演出：" + "、".join(f"{e['id']}（{e['anchor']}・{e['sync']}）" for e in d["effects"]))
		lines.append("")
	with open(f"{ROOT}/docs/ENEMY_BIBLE.md", "w", encoding="utf-8", newline="\n") as f:
		f.write("\n".join(lines).rstrip() + "\n")
	print(f"ok: {len(D)} enemies, motions {sum(len(d['motions']) for d in D)}, effects {sum(len(d['effects']) for d in D)}")


if __name__ == "__main__":
	main()
