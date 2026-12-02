# -*- coding: utf-8 -*-
from common import *

G = []

# ---------------------------------------------------------------- G11
G.append(dict(
	id="G11", archetype="golem_mage", size="medium",
	palette=["#3d6fe0", "#9cc3ff", "#1d3a8a", "#ffffff"],
	concept_ja="蒼玉の泉に宿る水の精が形を得た、祈る巫女像のような魔導ゴーレム。肩の蒼玉の水瓶を傾けると味方の頭上に小さな雨雲が生まれ、癒やしの青い雨が範囲内の仲間の傷を塞ぐ。",
	appearance_en="A graceful sapphire golem shaped like a robed priestess statue (not human: smooth gem-carved face with serene closed eyes), deep blue faceted sapphire body with carved robes that flow like water, a sapphire water urn carried on one shoulder with water spilling in a gentle ribbon, a halo of small floating water droplets around its head. Royal blue, light sky blue and white foam highlights.",
	attack=A("heal", "allies", "sky", "中距離（約100px）。対象周辺の味方（半径約60px）",
		"水瓶を両手で傾け、流れ出た水が螺旋を描いて上昇し、回復対象の頭上で雨雲になる。雲から光る青い雨粒が降り注ぎ、範囲内の味方に水の波紋ときらめき。",
		"0〜16f 水瓶を肩から下ろす／18〜30f 水が螺旋状に上昇／32f 雨雲完成・回復発生（ロジック32f）／32〜48f 雨が降り続け、像は祈る姿勢"),
	parts=parts(HUMANOID, ["water_urn", "urn_water_ribbon", "droplet_halo", "robe_front", "robe_back"]),
	motions=[
		M("idle", 24, "Serene hover-like sway, water droplets orbit its head, the urn's water ribbon ripples.", loop=True),
		M("walk", 24, "Glides forward with tiny steps hidden under flowing water robes, droplet halo trailing.", loop=True),
		M("heal_rain_call", 48, "Lowers the urn from its shoulder (0-16), tilts it with both hands so water spirals upward (18-30), the cloud forms and rain starts at 32, holds a praying pose while it rains (32-48).", hit=32),
		M("hurt", 12, "Body ripples like disturbed water, droplets scatter, re-forms."),
		M("death", 30, "Melts downward into a splash of water, leaving the empty urn and a few sapphire shards that sparkle and fade."),
	],
	effects=[
		E("urn_water_spiral", 14, "charge", "front", "weapon", "heal_rain_call@18", "Clear blue water pouring from an urn and spiraling upward in a glittering ribbon."),
		E("healing_raincloud", 32, "main", "sky", "sky_above_target", "heal_rain_call@30", "Small fluffy sky-blue rain cloud with a soft glowing underside forming and then hovering.", loop=True),
		E("healing_rain_drops", 16, "main", "front", "sky_above_target", "heal_rain_call@32", "Glowing blue raindrops falling in slanted lines from the cloud to the ground, about 120px wide.", loop=True),
		E("heal_splash_ally", 18, "impact", "front", "target", "heal_rain_call@34", "Blue water ripple rings at an ally's feet with small sparkles rising."),
	],
	sfx=["heal_cast", "attack_heal", "unit_hit_01", "unit_die", "NEW:水瓶から水が流れる「サァー」"],
))

# ---------------------------------------------------------------- G12
G.append(dict(
	id="G12", archetype="golem_knight", size="medium",
	palette=["#2fbf71", "#157a49", "#b8ffd8", "#e6d27a"],
	concept_ja="翠玉の結晶で鎧われた守りの騎士ゴーレム。六角形の翠玉の大盾を地面に突き立てると、六角の結晶が組み上がって周囲の味方をバリアで包む。攻撃は盾の縁の結晶で敵を払う。",
	appearance_en="An emerald knight golem in faceted green gemstone armor with gold trims, a rounded helm with a crest of upright crystal spikes and a glowing mint visor line, leaf-shaped gem ornaments on the shoulders, holding a large hexagonal emerald kite shield with a crystal core. Proud upright stance. Emerald green, deep green shading, mint highlights and pale gold trims.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"翠玉の大盾を横に薙いで、盾縁の結晶で敵を払い飛ばす。",
		"0〜10f 盾を引く／18f 命中（緑の結晶片が散る）／19〜36f 構え直し"),
	skills=[S("emerald_barrier", "barrier_raise", "出撃時と以後15秒ごと（周囲にバリア付与）", "buff", "allies", "ground",
		"盾を地面に突き立てると、足元から六角形の結晶板が波のように並んで広がり（半径約80px）、範囲内の味方それぞれを半透明の翠玉の六角バリアが包む。バリアが割れる時は六角の破片が散る。",
		"barrier_raise 20f 盾が接地、24〜40f 六角板が広がる、40f バリア付与")],
	parts=parts(HUMANOID, ["hex_shield", "helm_crystal_crest", "shoulder_leaf_gems", "visor_glow"]),
	motions=[
		M("idle", 24, "Shield held at the side, crest crystals twinkle, steady knightly breathing.", loop=True),
		M("walk", 24, "Disciplined march, shield in front, gems clinking softly.", loop=True),
		M("attack_shield_sweep", 36, "Draws the shield back (0-10), sweeps it horizontally edge-first, hitting at 18, resets (19-36).", hit=18),
		M("barrier_raise", 48, "Lifts the shield high (0-14), drives its point into the ground at 20, kneels as hexagonal crystal plates ripple outward (24-40), rises (40-48)."),
		M("hurt", 12, "Shield jolts, a crystal chip falls from the crest, slides back."),
		M("death", 30, "Kneels, the shield tips over, armor gems lose their glow and the golem breaks into green crystal fragments."),
	],
	effects=[
		E("shield_sweep_arc", 12, "impact", "front", "weapon", "attack_shield_sweep@18", "Short horizontal arc of green crystal light with small emerald chips."),
		E("barrier_hex_spread", 24, "main", "ground", "self", "barrier_raise@20", "Hexagonal emerald crystal tiles popping up in a wave across the ground from the shield outward, glowing mint edges."),
		E("ally_barrier_bubble", 24, "linger", "front", "target", "barrier_raise@40", "Translucent emerald hexagon-patterned bubble around an ally, gentle shimmer moving across it.", loop=True),
		E("barrier_break_shatter", 16, "impact", "front", "target", "on_barrier_break@0", "Green hexagon bubble cracking and bursting into hexagonal crystal shards that fade."),
	],
	sfx=["attack_bash_02", "buff_cast", "unit_hit_02", "unit_die", "NEW:結晶バリアが組み上がる「キンキン」", "NEW:バリア破砕音"],
))

# ---------------------------------------------------------------- G13
G.append(dict(
	id="G13", archetype="golem_mage", size="medium",
	palette=["#a35cff", "#5b2a9a", "#ff8ef0", "#e9d6ff"],
	concept_ja="魔晶石の魔力が凝縮した魔導ゴーレム。胴の周りで回る浮遊ルーン環に魔力を溜め、呪紋の弾を撃ち込んで敵に紫の「魔力のひび」を刻み、魔法への耐性を削る。",
	appearance_en="An arcane golem of violet mana crystal whose head and hands float slightly detached from the body, held by magic, a glowing magenta crystal core in the chest, three thin rotating rings engraved with abstract glyph patterns (not letters) orbiting its torso at different angles, crystal shards trailing from its shoulders. Mysterious and powerful. Violet, deep purple and pink glow.",
	attack=A("projectile", "single", "projectile", "中距離（約120px）",
		"3つのルーン環が高速回転して一点に重なり、紫の呪紋弾を撃ち出す。命中した敵の胸に紫のひび割れ模様の紋章が刻まれ、明滅し続ける（魔法耐性低下）。",
		"0〜20f 環が加速して重なる／26f 呪紋弾発射（ロジック26f）／32f 着弾・紋章刻印／33〜42f 環が元の軌道に戻る"),
	parts=parts(CHUNKY, ["rune_ring_1", "rune_ring_2", "rune_ring_3", "chest_core", "shoulder_shards"]),
	motions=[
		M("float_idle", 24, "Body bobs, floating head and hands drift with slight delays, the three glyph rings rotate at different speeds.", loop=True),
		M("float_walk", 24, "Hovers forward a few pixels above the ground with a leaning glide, rings tilting with movement.", loop=True),
		M("attack_rune_bolt", 42, "Rings speed up and converge into a single bright ring in front of the chest (0-20), the hands push forward firing a glyph bolt at 26, rings separate and resume orbit (33-42).", hit=26),
		M("hurt", 12, "Rings scatter outward for a moment, floating parts jolt away from the body then snap back."),
		M("death", 30, "Rings crack and fall, the floating head and hands drop to the ground, the core flickers out and the body dissolves into violet sparkles."),
	],
	effects=[
		E("rune_ring_converge", 20, "charge", "front", "self", "attack_rune_bolt@0", "Three glowing violet glyph rings spinning and merging into one bright ring."),
		E("rune_bolt", 10, "main", "front", "projectile", "attack_rune_bolt@26", "A spinning violet glyph disc with a pink spiral trail.", loop=True),
		E("rune_bolt_impact", 14, "impact", "front", "target", "attack_rune_bolt@32", "Violet magical burst with glyph fragments scattering."),
		E("mana_crack_debuff", 24, "linger", "front", "target", "attack_rune_bolt@32", "A violet crack-shaped sigil glowing on an enemy's chest, flickering like breaking glass, with tiny pink particles leaking.", loop=True),
	],
	sfx=["attack_magic", "magic_cast_void", "magic_hit_void", "unit_hit_03", "unit_die", "NEW:ルーン環の回転音（シュンシュン）"],
))

# ---------------------------------------------------------------- G14
G.append(dict(
	id="G14", archetype="golem_knight", size="medium",
	palette=["#9fe6e0", "#e8fbff", "#3c9a94", "#c9a45b"],
	concept_ja="軽く強靭なミスリルを鍛え上げた騎士ゴーレム。細身の刺突剣（エストック）で鎧の継ぎ目を正確に貫き、敵の防御を一部無視する。貫いた光の線が敵の背中まで抜けるのが目印。",
	appearance_en="A sleek, elegant knight golem forged from pale mint-silver mithril, fluted armor plates with fine engraved lines, a tall plume of thin glowing mithril filaments on its helm, a T-slit visor with a cyan glow, a long slender estoc-like thrusting sword with a crystal hand guard, a small round buckler on the other arm. Graceful fencing stance. Pale mint, silver white, teal shading and small gold accents.",
	attack=A("melee", "single", "weapon", "密着〜短射程（約35px）",
		"剣先に光点が宿り、踏み込みの突きで敵を貫く。細い光の線が敵の体を抜けて背中側へ伸び、装甲にひびが入って破片が散る（防御一部無視）。",
		"0〜12f 半身に構え剣先に光点／14〜19f 踏み込み／20f 突き命中＋貫通線／21〜36f 剣を引き、払って構え直す"),
	parts=parts(HUMANOID, ["estoc_sword", "buckler", "helm_plume", "visor_glow"]),
	motions=[
		M("idle", 24, "Fencing ready stance, sword point steady, helm plume sways, slight weight shift.", loop=True),
		M("walk", 24, "Measured knightly advance, sword held low and forward, buckler up.", loop=True),
		M("attack_pierce_thrust", 36, "Turns sideways and draws the sword back while a star of light gathers on the tip (0-12), lunges (14-19) and thrusts through at 20, withdraws with a flourish (21-36).", hit=20),
		M("hurt", 12, "Parries late, knocked a step back, plume whips."),
		M("death", 30, "Drops to one knee, plants the sword, armor glow fades, mithril plates fall away into pale shards."),
	],
	effects=[
		E("thrust_tip_glint", 12, "charge", "front", "weapon", "attack_pierce_thrust@0", "A four-point star of mint light growing on a sword tip."),
		E("thrust_pierce_line", 12, "main", "front", "weapon", "attack_pierce_thrust@20", "A thin, bright mint-white straight line of light piercing horizontally through the target and extending beyond it, with a cone flare."),
		E("armor_pierce_crack", 16, "impact", "front", "target", "attack_pierce_thrust@20", "Armor-like plate fragments cracking and flying off the target, mint sparkles."),
	],
	sfx=["attack_slash_01", "unit_hit_02", "unit_die", "NEW:鎧を貫く「キィン・ズッ」"],
))

# ---------------------------------------------------------------- G15
G.append(dict(
	id="G15", archetype="golem_assassin", size="small",
	palette=["#c6fff6", "#6fd8cf", "#ffffff", "#2f6f8a"],
	concept_ja="ハイミスリルの極薄の刃を両腕に宿した疾風のゴーレム。踵の噴気口から風を噴いて滑るように高速移動し、目にも止まらぬ4連斬りを浴びせる。",
	appearance_en="A lean, aerodynamic golem of iridescent pale-cyan high-mithril, smooth streamlined plates, a fin-shaped head with a horizontal visor eye that leaves a light trail, long thin twin blades extending from both forearms, small wind vents at the heels and back. Light, fast, sharp silhouette. Pale cyan with rainbow iridescence, teal shading and white highlights.",
	attack=A("melee", "single", "weapon", "短射程（約25px）",
		"両腕の刃で上・下・横・交差の4連斬り。斬撃ごとに細い水色の弧が重なり、最後の交差でまとめて光る。",
		"4段命中：8f／14f／20f／28f（ダメージは4分割）。0〜6f 低く構え、29〜40f 刃を払って跳ね戻る"),
	parts=parts(HUMANOID, ["forearm_blade_front", "forearm_blade_back", "head_fin", "heel_vent_front", "heel_vent_back"]),
	motions=[
		M("idle", 24, "Light bouncing on its toes, blades crossed low, heel vents puff tiny wind swirls.", loop=True),
		M("dash_run", 24, "Very fast leaning run, almost skating, heel vents jet wind streaks, visor trail stretches behind.", loop=True),
		M("attack_flurry", 40, "Four-hit blur: up slash 8, down slash 14, horizontal 20, crossing X finisher 28, then flicks the blades and hops back.", hit=8, hits=[8, 14, 20, 28]),
		M("hurt", 12, "Knocked into a sideways spin, recovers on one foot."),
		M("death", 24, "Stumbles mid-dash, slides along the ground, blades snap, breaks into iridescent shards carried away by a gust."),
	],
	effects=[
		E("speed_wind_trail", 12, "main", "back", "self", "dash_run@0", "Pale cyan wind streak lines and small swirls trailing behind a running figure.", loop=True),
		E("flurry_slash_arcs", 24, "main", "front", "weapon", "attack_flurry@8", "Four thin cyan crescent arcs appearing in quick sequence (up, down, horizontal, X), overlapping."),
		E("flurry_hit_sparks", 8, "impact", "front", "target", "attack_flurry@8,attack_flurry@14,attack_flurry@20,attack_flurry@28", "Tiny white-cyan hit star sparks, the last one larger."),
	],
	sfx=["attack_slash_01", "attack_slash_02", "attack_slash_03", "unit_hit_03", "unit_die", "NEW:風切り音（高速移動ループ）"],
))

# ---------------------------------------------------------------- G16
G.append(dict(
	id="G16", archetype="golem_mage", size="medium",
	palette=["#8ff0a0", "#3aa66a", "#fff8b0", "#5a7a4a"],
	concept_ja="精霊石に森の小精霊たちが住みついた灯籠のゴーレム。胸の灯から小精霊を放ち、傷ついた仲間に寄り添わせて癒やす。傷の深い味方ほど精霊がたくさん集まり、光が大きく咲く（低HP味方への回復増幅）。",
	appearance_en="A gentle lantern-shaped golem of translucent mint-green spirit stone, its body like a mossy stone lantern with a glowing hollow chest where several tiny round wisp spirits (simple glowing orbs with dot eyes) float and play, a leafy stone mantle on its shoulders, soft round kind eyes, small mushrooms growing at its feet. Mint green, forest green and warm pale-yellow glow.",
	attack=A("heal", "ally", "projectile", "中距離（約100px）。味方1体（HPが低いほど回復量増）",
		"胸の灯の扉を開き、小精霊を味方へふわりと飛ばす。精霊が味方の周りを一周して光の花を咲かせる。対象のHPが低いと3匹の精霊が飛び、花も大きく咲く。",
		"通常 heal_wisp_release: 0〜18f 胸の扉が開く／26f 精霊発射（ロジック26f）／36f 到着して花。増幅版: 30f 発射、精霊3匹、42f 大輪"),
	parts=parts(CHUNKY, ["lantern_chest_door", "chest_glow", "wisp_1", "wisp_2", "wisp_3", "leaf_mantle", "foot_mushrooms"]),
	motions=[
		M("idle", 24, "Wisps drift around inside the glowing chest, the lantern light breathes softly, leaves on the mantle flutter.", loop=True),
		M("walk", 24, "Slow kindly stroll, wisps peeking out of the chest and bouncing with each step.", loop=True),
		M("heal_wisp_release", 40, "Opens the chest door like a lantern hatch (0-18), a wisp floats out and zooms toward the ally at 26, closes the door (30-40).", hit=26),
		M("heal_wisp_release_amplified", 48, "For a badly hurt ally: opens the chest wide with both hands, light flares, three wisps fly out together at 30, golem watches hopefully (31-48).", hit=30),
		M("hurt", 12, "Lantern light flickers, wisps hide inside, stumbles."),
		M("death", 30, "The light dims, wisps fly up and away waving goodbye, the lantern body turns to plain mossy stone and settles."),
	],
	effects=[
		E("wisp_heal_projectile", 10, "main", "front", "projectile", "heal_wisp_release@26,heal_wisp_release_amplified@30", "A tiny round glowing mint spirit with dot eyes flying in a wavy path, leaving a sparkle trail.", loop=True),
		E("wisp_heal_bloom", 20, "impact", "front", "target", "heal_wisp_release@36", "The wisp circling an ally once and blooming into a small glowing flower of light with rising petals."),
		E("wisp_amplified_bloom", 28, "impact", "front", "target", "heal_wisp_release_amplified@42", "Three wisps circling an ally and blooming into a large radiant flower of light, bigger and brighter, with a soft pale-yellow pillar glow."),
	],
	sfx=["attack_heal", "magic_cast_nature", "heal_cast", "unit_hit_01", "unit_die", "NEW:精霊の鈴の音"],
))

# ---------------------------------------------------------------- G17
G.append(dict(
	id="G17", archetype="golem_knight", size="large",
	palette=["#6b7a8a", "#3d4754", "#a8c8e8", "#ffcf6a"],
	concept_ja="最も硬いアダマンタイトで築かれた、城塞のような巨躯のゴーレム。足裏の杭を地面に打ち込んで踏みとどまり、どんな衝撃にも一歩も退かない（ノックバック耐性）。攻撃は巨大な拳を振り下ろす地響き。",
	appearance_en="A massive fortress-like golem of dark blue-grey adamantite blocks, shoulders shaped like castle battlements, a small helm-like head sunk between them with two tiny glowing amber eyes, huge fists wrapped in steel bands, thick pillar legs with retractable anchor spikes at the soles, small steam vents on its back. Immovable and imposing. Blue-grey, dark slate shading, steel-blue glints and amber eye glow.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"両拳を組んで頭上に掲げ、地面ごと叩きつける「城砕き」。命中点から地面にひびが走り、土煙が上がる。",
		"0〜20f 両拳を組んで持ち上げる／28f 命中＋地面のひび・画面揺れ中／29〜45f ゆっくり拳を戻す"),
	skills=[S("anchor_stance", "anchor_brace", "ノックバックを受けたとき（無効化）", "buff", "self", "ground",
		"足裏の杭が地面に打ち込まれて火花が散り、押し返す力が青灰色の波紋になって弾かれる。",
		"0f 杭が出る／4f 打ち込み火花／8f 波紋")],
	parts=parts(CHUNKY, ["battlement_shoulder_front", "battlement_shoulder_back", "anchor_spike_front", "anchor_spike_back", "back_steam_vents"]),
	motions=[
		M("idle", 30, "Almost still: steam puffs from the back vents at frame 15, eyes glow brighter and dimmer, a pebble on its shoulder rolls off.", loop=True),
		M("walk", 30, "Slow, earth-shaking stride, the whole body tilts with each step, small ground tremor dust at footfalls (frames 8 and 23).", loop=True),
		M("attack_hammer_fist", 45, "Clasps both fists and raises them high (0-20), brings them down with full weight at 28 causing ground cracks, slowly lifts them back (29-45).", hit=28),
		M("anchor_brace", 24, "Spikes shoot from the soles into the ground (0-4) with sparks, the body leans into the push and doesn't move, returns to stance."),
		M("hurt", 12, "Only a tiny shudder: eyes squint, a few chips of stone fall."),
		M("death", 36, "Like a building collapsing: battlements crumble first, then the body sinks straight down into a pile of huge blocks with a big dust cloud."),
	],
	effects=[
		E("hammer_fist_quake", 24, "impact", "ground", "target", "attack_hammer_fist@28", "Jagged ground cracks spreading from the impact point, chunks of earth popping up, a brown dust cloud."),
		E("anchor_spike_sparks", 10, "impact", "ground", "self", "anchor_brace@4", "Orange sparks and dirt bursting where metal spikes drive into the ground."),
		E("knockback_resist_ripple", 12, "impact", "front", "self", "anchor_brace@8", "A blue-grey ripple ring bouncing off the front of the body, like a force being repelled."),
		E("heavy_footstep_dust", 14, "linger", "ground", "self", "walk@8,walk@23", "Low wide dust puff with small stones hopping."),
	],
	sfx=["attack_punch_03", "magic_hit_earth", "unit_hit_02", "unit_die", "NEW:杭打ち「ガシン」"],
))

# ---------------------------------------------------------------- G18
G.append(dict(
	id="G18", archetype="golem", size="large",
	palette=["#e8a33c", "#9a6a24", "#43d1c0", "#fff0c0"],
	concept_ja="伝説金属オリハルコンで鋳造された攻城ゴーレム。片腕が蒸気ピストン式の破城槌になっており、敵兵には重い突きを、敵拠点には蒸気を限界まで溜めた渾身の一撃を叩き込む（拠点ダメージ1.5倍）。",
	appearance_en="A bulky siege golem of golden-orange orichalcum with ornate ancient engravings (abstract spirals) glowing teal, one arm a massive steam-piston battering ram with a blunt hexagonal ram head, the other arm a big three-fingered hand, brass steam pipes and vents on its back, sturdy wide legs, a visor-like head with teal glowing eyes. Golden orange, bronze shading, teal ancient glow and white steam.",
	attack=A("melee", "single", "weapon", "密着（約30px）。敵拠点には専用モーション",
		"通常は破城槌の腕でまっすぐ突く。敵拠点が射程内のときは一歩下がって背中の蒸気を限界まで溜め、槌を蒸気噴射で撃ち出して城壁へ叩き込む（拠点特効1.5倍）。",
		"ram_strike: 0〜14f 腕を引く／24f 命中。siege_ram: 0〜30f 後退して蒸気充填（配管が赤熱）／36f ピストン発射／40f 拠点命中・金の衝撃輪／41〜60f 蒸気を吐いて復帰"),
	skills=[S("siege_ram", "attack_siege_ram", "攻撃対象が敵拠点のとき", "melee", "single", "weapon",
		"蒸気を極限まで溜めた破城槌の一撃。拠点に巨大な金色の衝撃輪と瓦礫。",
		"40f 命中")],
	parts=parts(CHUNKY, ["ram_arm_piston", "ram_head", "back_pipes", "steam_vent", "engraving_glow"]),
	motions=[
		M("idle", 24, "Piston arm hisses and slowly compresses, engravings pulse teal, a steam puff at frame 18.", loop=True),
		M("walk", 24, "Heavy rolling stride, ram arm swinging forward like a pendulum, pipes rattling.", loop=True),
		M("attack_ram_strike", 40, "Pulls the ram arm back (0-14), drives it straight forward hitting at 24, steam bursts from the elbow, retracts (25-40).", hit=24),
		M("attack_siege_ram", 60, "Against the enemy fortress: steps back and plants its feet (0-12), back pipes glow red-hot while steam builds (12-30), fires the piston ram at 36 with a huge steam jet, hits the wall at 40, vents steam everywhere (41-60).", hit=40),
		M("hurt", 12, "Pipes rattle, a jet of steam escapes, steps back."),
		M("death", 36, "Pipes burst one after another, the piston arm drops, the golem kneels and freezes like an ancient statue as the teal glow fades."),
	],
	effects=[
		E("ram_impact_burst", 16, "impact", "front", "target", "attack_ram_strike@24", "Golden-orange impact burst with hexagonal shock outline and steam puff."),
		E("siege_steam_charge", 24, "charge", "back", "self", "attack_siege_ram@12", "Thick white steam building around pipes that glow red-orange, pressure shimmer."),
		E("siege_ram_shockwave", 30, "impact", "front", "target", "attack_siege_ram@40", "Huge golden shock rings and flying stone debris from a fortress wall, teal ancient glyph-like spark lines."),
		E("steam_vent_puff", 16, "linger", "back", "self", "attack_ram_strike@24,attack_siege_ram@41", "Puffy white steam clouds billowing upward and fading."),
	],
	sfx=["attack_bash_03", "base_hit", "unit_hit_02", "unit_die", "NEW:蒸気ピストン「プシュー・ドガン」"],
))

# ---------------------------------------------------------------- G19
G.append(dict(
	id="G19", archetype="golem_mage", size="large",
	palette=["#ff5a2c", "#b8241a", "#ffcc4a", "#3a1a10"],
	concept_ja="緋色に輝く神金属ヒヒイロカネで鋳られた、炎の祭司ゴーレム。背負った炎の光輪から火球を天へ打ち上げ、敵陣の広い範囲に緋色の火の雨を降らせて地面ごと燃え上がらせる（広範囲攻撃・炎上）。",
	appearance_en="A tall priest-like golem cast from glowing scarlet hihiirokane metal, layered shrine-robe-like metal plates with molten-gold lines, a blazing ring halo of fire floating behind its back, a ceremonial staff topped with a flame-shaped jewel, a dignified mask-like face with golden eyes. Scarlet, deep red shading, molten gold and dark iron accents.",
	attack=A("aoe", "area", "sky", "長めの中距離（約120px）。着弾範囲 幅約140px",
		"杖を天に掲げると背の光輪が回転し、火球を5発空へ打ち上げる。火球は敵陣の上空で反転し、緋色の火の雨となって広い範囲に降り注ぎ、着弾点の地面が燃え続ける。",
		"0〜20f 杖を掲げ光輪が加速／22〜34f 火球を順に打ち上げ（上空へ消える）／44f 火の雨着弾開始（ロジック44f）／44〜56f 連続着弾／57〜60f 杖を下ろす"),
	parts=parts(HUMANOID, ["flame_halo", "staff", "staff_flame_jewel", "robe_plates_front", "robe_plates_back"]),
	motions=[
		M("idle", 24, "The flame halo rotates slowly behind it, staff jewel flickers, molten lines pulse.", loop=True),
		M("walk", 24, "Solemn procession-like walk, staff tapping the ground, halo following.", loop=True),
		M("attack_scarlet_rain", 60, "Raises the staff to the sky while the halo spins faster (0-20), launches five fireballs upward one by one (22-34), keeps the staff raised as fire rains down on the enemy area (44-56), lowers the staff (57-60).", hit=44),
		M("hurt", 12, "Halo flickers and shrinks, body sways back."),
		M("death", 36, "The halo sputters out, molten lines cool from gold to dark red to black, the golem kneels and becomes a dark metal statue that cracks."),
	],
	effects=[
		E("halo_ignite_charge", 20, "charge", "back", "self", "attack_scarlet_rain@0", "A ring of fire spinning faster and brighter, flames stretching outward."),
		E("fireball_launch_up", 12, "main", "front", "weapon", "attack_scarlet_rain@22", "Small scarlet fireballs shooting straight upward from a staff with flame tails, exiting the top."),
		E("scarlet_fire_rain", 18, "main", "sky", "sky_above_target", "attack_scarlet_rain@40", "Many scarlet fireballs falling diagonally from the sky over a wide area (about 140px), long flame tails.", loop=True),
		E("fire_rain_impacts", 16, "impact", "front", "ground_target", "attack_scarlet_rain@44", "Several small fire bursts popping along the ground with ember splashes."),
		E("burning_ground", 36, "linger", "ground", "ground_target", "attack_scarlet_rain@48", "Low scarlet flames flickering across a wide strip of ground, embers rising, slowly dying out.", loop=True),
	],
	sfx=["magic_cast_fire", "magic_hit_fire", "unit_hit_03", "unit_die", "NEW:火の雨が降るヒュルヒュル音"],
))

# ---------------------------------------------------------------- G21
G.append(dict(
	id="G21", archetype="golem", size="small",
	palette=["#e9f3f7", "#bfe9ff", "#c9a6ff", "#8a9aaa"],
	concept_ja="石英の音叉を背負った調律師ゴーレム。音叉を小槌で打ち鳴らす澄んだ響きが、仲間にまとわりついた鈍りの靄を振り払う（攻撃速度低下解除）。攻撃は共鳴波で敵を揺さぶる。",
	appearance_en="A slim small golem made of clear white quartz crystal limbs and a frosted body, a large tuning-fork-shaped quartz crystal carried on its back like an instrument, a small crystal mallet in one hand, a pointed quartz-cluster head with calm, focused eyes, faint lilac reflections. Delicate and musical. Clear white, pale ice blue and lilac glints.",
	attack=A("projectile", "single", "weapon", "中距離（約80px）",
		"音叉を構えて小槌で打ち、透明な共鳴波（重なる弧）を敵へ飛ばして揺さぶる。",
		"0〜12f 音叉を前に構える／16f 打鍵／22f 共鳴波命中（ロジック22f）／23〜36f 響きの余韻でゆらゆら"),
	skills=[S("clear_chime", "cleanse_chime", "味方に攻撃速度低下がかかったとき（クールダウン8秒）", "buff", "allies", "self",
		"音叉を高く掲げて強く打つと、澄んだ光の輪が地面に広がり、味方にまとわりつく灰色の鈍りの靄が砕けて光の粒になって消える。",
		"20f 打鍵、24f 輪が広がり解除")],
	parts=parts(CHUNKY, ["tuning_fork", "crystal_mallet", "quartz_head_cluster"]),
	motions=[
		M("idle", 24, "Tilts its head as if listening, taps the fork lightly, fork shimmers with a faint vibration.", loop=True),
		M("walk", 24, "Neat light steps, fork bobbing on its back, tiny crystal chimes.", loop=True),
		M("attack_resonance_wave", 36, "Swings the fork to the front (0-12), strikes it at 16 sending vibrating arcs forward, sways with the hum (23-36).", hit=22),
		M("cleanse_chime", 45, "Raises the fork overhead (0-18), strikes it hard at 20, a ring of light spreads at 24, holds pose with eyes closed (25-45)."),
		M("hurt", 12, "Fork vibrates out of tune, golem wobbles dizzily."),
		M("death", 30, "Fork cracks with a sour note, golem sits down and shatters into clear quartz pieces."),
	],
	effects=[
		E("resonance_wave_projectile", 10, "main", "front", "projectile", "attack_resonance_wave@16", "Translucent white-lilac concentric arcs vibrating as they travel.", loop=True),
		E("resonance_hit", 12, "impact", "front", "target", "attack_resonance_wave@22", "Wobbly vibration lines and a clear crystal-like flash on the target."),
		E("cleanse_ring", 24, "main", "ground", "self", "cleanse_chime@24", "Clear white ring of light expanding along the ground with a faint rainbow edge."),
		E("debuff_shatter_on_ally", 14, "impact", "front", "target", "cleanse_chime@26", "Grey sluggish mist around an ally cracking like glass and bursting into white sparkles."),
	],
	sfx=["attack_magic", "buff_cast", "unit_hit_01", "unit_die", "NEW:音叉の澄んだ「キィーン」"],
))
