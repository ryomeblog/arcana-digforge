# -*- coding: utf-8 -*-
from common import *

G = []

# ---------------------------------------------------------------- G22
G.append(dict(
	id="G22", archetype="swordsman", size="medium",
	palette=["#c98a4b", "#8a3b2a", "#f5d7a8", "#5a3a22"],
	concept_ja="青銅の鉱脈から生まれた若き剣闘士。腕甲と二振りの剣は今も青銅鉱の結晶とつながっている、「鉱石から人の姿を得た」最初の世代。二刀で途切れない連続斬りを浴びせる。",
	appearance_en="A young heroic gladiator swordsman, chibi proportions about 2.5 heads tall, short spiky auburn hair, bright determined amber eyes, a bronze crested helmet with an open face, bronze shoulder pauldron and arm guards whose edges are rough polished bronze-ore crystals, a short red cape, leather skirt armor over shorts, wrapped sandals, wielding two short bronze gladius-style swords. Energetic and brave. Bronze, cape red, warm skin tones and dark leather brown.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"右・左・交差の二刀3連斬り。3撃目は二本の剣をX字に交差させて斬り抜け、青銅色の火花が散る。",
		"3段命中：12f／22f／34f。0〜8f 踏み込み、35〜45f 剣を回して構え直す"),
	parts=parts(HUMANOID, ["sword_front", "sword_back", "helmet_crest", "cape_1", "cape_2", "ore_crystal_pauldron", "mouth"]),
	motions=[
		M("idle", 24, "Spins one sword casually in his hand, cape flutters, confident grin, blinks.", loop=True),
		M("walk", 24, "Confident striding march, swords lowered, cape swaying, helmet crest bobbing.", loop=True),
		M("attack_twin_combo", 45, "Steps in (0-8), right-hand slash at 12, left-hand backhand at 22, crosses both swords and slashes through in an X at 34, spins the swords and resets (35-45).", hit=12, hits=[12, 22, 34]),
		M("hurt", 12, "Knocked back with a grimace, cape whips forward, quickly raises swords."),
		M("death", 30, "Drops to one knee, swords fall from his hands, he gives a small determined smile then dissolves into bronze ore dust that glitters away."),
		M("spawn", 30, "Leaps out of a cracking bronze ore cluster (0-12), lands in a crouch (16), rises and crosses swords in a pose (20-30)."),
	],
	effects=[
		E("twin_slash_arcs", 10, "main", "front", "weapon", "attack_twin_combo@12,attack_twin_combo@22", "Single bronze-orange crescent slash arc with a white core."),
		E("combo_finisher_cross", 18, "impact", "front", "target", "attack_twin_combo@34", "Large X-shaped double slash in bronze and white with a burst of sparks."),
		E("slash_hit_sparks", 10, "impact", "front", "target", "attack_twin_combo@12,attack_twin_combo@22", "Small spray of bronze sparks."),
		E("spawn_ore_burst", 16, "impact", "front", "self", "spawn@0", "Bronze ore cluster cracking open with crystal fragments and dust bursting outward."),
	],
	sfx=["attack_slash_01", "attack_slash_02", "attack_slash_03", "unit_hit_01", "unit_die", "golem_spawn_01"],
))

# ---------------------------------------------------------------- G23
G.append(dict(
	id="G23", archetype="beauty_maid", size="medium",
	palette=["#7af0ff", "#2b3a6b", "#ffffff", "#c8f6ff"],
	concept_ja="時を凍らせる時空晶の欠片から生まれた氷のメイド。銀のトレイを優雅に掲げ、凍てつく結晶のティーカップを投げつけて敵を一瞬で氷漬けにする（凍結）。礼儀正しく物静かだが、手加減はしない。",
	appearance_en="A cute, composed maid girl, chibi proportions about 2.5 heads tall, long pale-cyan hair in a neat low braid over one shoulder, calm half-lidded ice-blue eyes, a white frilled maid headdress decorated with small ice-crystal ornaments, a modest classic long-sleeved maid dress in navy and white with a high collar, ankle-length skirt and a white apron trimmed with snowflake lace, white gloves, dark buttoned boots. She holds a silver serving tray on one hand with teacups made of glowing cyan ice crystal; faint frosty breath." + BEAUTY_SUFFIX,
	attack=A("projectile", "single", "projectile", "中距離（約120px）",
		"トレイの上でくるりと一回転し、氷晶のティーカップを敵へ投げる。カップは回転しながら冷気の尾を引き、命中すると砕けて敵を薄青い氷塊に閉じ込める（凍結）。凍結が解けると氷が砕け散る。",
		"0〜18f トレイを掲げて一回転／22f カップを投げる／28f 命中・氷塊化（ロジック28f）／29〜45f 一礼して戻る"),
	parts=parts(GIRL, ["silver_tray", "ice_teacup", "headdress", "braid_1", "braid_2"]),
	motions=[
		M("idle", 24, "Stands poised with the tray balanced on one hand, braid sways, blinks slowly, a tiny frosty breath puff at frame 16.", loop=True),
		M("walk", 24, "Graceful gliding steps, long skirt swaying, tray perfectly level.", loop=True),
		M("attack_frost_teacup", 45, "Lifts the tray and twirls once in place, skirt flaring modestly (0-18), flicks an ice teacup forward at 22, it hits at 28, she finishes with a small curtsy (29-45).", hit=28),
		M("hurt", 12, "Tray tilts and she catches a teacup, a small startled expression, then composes herself."),
		M("death", 30, "Places a hand on her chest and bows deeply, her figure turns into clear ice from the feet up and gently shatters into snow sparkles."),
		M("spawn", 36, "Cyan crystal fragments swirl and assemble into her figure (0-24), she opens her eyes and curtsies (26-36)."),
	],
	effects=[
		E("teacup_projectile", 10, "main", "front", "projectile", "attack_frost_teacup@22", "A spinning teacup made of glowing cyan ice crystal with a swirling frosty trail and snowflake sparkles.", loop=True),
		E("freeze_shatter_hit", 14, "impact", "front", "target", "attack_frost_teacup@28", "Teacup shattering into ice shards with a burst of white frost."),
		E("frozen_block_debuff", 24, "linger", "front", "target", "attack_frost_teacup@28", "Pale cyan translucent ice block encasing an enemy, small icicles, cold mist drifting down.", loop=True),
		E("freeze_break", 14, "impact", "front", "target", "on_freeze_end@0", "Ice block cracking and bursting into many small ice pieces."),
		E("spawn_snow_swirl", 24, "charge", "front", "self", "spawn@0", "Swirl of snowflakes and cyan crystal shards spiraling into a figure shape."),
	],
	sfx=["magic_cast_ice", "magic_hit_ice", "unit_hit_01", "unit_die", "golem_spawn_02", "NEW:ティーカップのカチャリ音"],
))

# ---------------------------------------------------------------- G24
G.append(dict(
	id="G24", archetype="beast", size="large",
	palette=["#e2c48a", "#b08a4f", "#c46a3a", "#fff2d0"],
	concept_ja="砂岩の砂丘から生まれた大鱗獣（センザンコウ型）。重なった砂岩の鱗で前線を支え、ときに体を砂に崩して攻撃をすり抜け（回避）、太い尾で敵を薙ぎ払う。",
	appearance_en="A big, friendly armored pangolin-like beast made of sandstone, overlapping layered scales in tan, ochre and terracotta with carved desert wave patterns, a long thick tail covered in scales, a small pointed snout and gentle dark eyes, stubby clawed legs, fine sand trickling from the edges of its scales. Calm and sturdy. Sandy tan, ochre shading, terracotta accents and cream highlights.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"体を半回転させ、太い鱗の尾で正面の敵を叩きつける。命中で砂が爆ぜる。",
		"0〜16f 体をひねって尾を振りかぶる／24f 命中＋砂柱／25〜40f 正面に戻る"),
	skills=[S("sand_shift", "evade_sandshift", "回避判定に成功したとき", "buff", "self", "self",
		"被弾の瞬間に体がさらさらと砂に崩れ、攻撃がすり抜けたあと渦を巻いて元に戻る。",
		"0〜6f 砂化／8〜14f 渦／15〜20f 再構成")],
	parts=parts(QUAD, ["scale_layers_back", "snout", "tail_tip"]),
	motions=[
		M("idle", 24, "Sniffs the air with its snout, sand trickles from its scales, tail sways slowly.", loop=True),
		M("walk", 24, "Rolling waddle on short legs, scales clinking, tail dragging a little sand.", loop=True),
		M("attack_tail_slam", 40, "Twists its body half around raising the tail (0-16), swings it down onto the enemy at 24 with a sand burst, turns back (25-40).", hit=24),
		M("evade_sandshift", 20, "Dodge: the body crumbles into flowing sand (0-6), the attack passes through, the sand swirls (8-14) and re-forms the beast (15-20)."),
		M("hurt", 12, "Curls slightly, scales rattle, sand spills."),
		M("death", 36, "Curls into a ball, then slowly collapses into a smooth sand mound; a few scales remain on top."),
		M("spawn", 30, "A sand mound bulges and the beast bursts up out of it, shaking sand off (0-30)."),
	],
	effects=[
		E("tail_slam_sand_burst", 18, "impact", "front", "target", "attack_tail_slam@24", "Burst of sand and pebbles spraying up and out with a tan dust ring."),
		E("sand_dodge_swirl", 20, "main", "front", "self", "evade_sandshift@0", "A figure dissolving into a swirling stream of fine sand grains, then re-forming."),
		E("sand_trail", 12, "linger", "ground", "self", "walk@0", "Thin trail of sand grains spilling and settling.", loop=True),
		E("spawn_sand_eruption", 20, "impact", "ground", "self", "spawn@0", "Sand mound erupting upward in a fountain of sand."),
	],
	sfx=["attack_bash", "magic_hit_earth", "unit_hit_02", "unit_die", "golem_spawn_03", "NEW:砂がサラサラ崩れる回避音"],
))

# ---------------------------------------------------------------- G25
G.append(dict(
	id="G25", archetype="demon", size="small",
	palette=["#ff5a2c", "#2b1a1a", "#ffd04a", "#8a2a1a"],
	concept_ja="ヒヒイロカネの熱で溶けた岩から生まれた溶岩の小悪魔。いたずら好きな笑顔で溶岩のフォークを地面に突き立てると、ひびが敵の足元まで走って溶岩が噴き出し、そのまま溶岩溜まりになって床ごと焼く（溶岩床）。",
	appearance_en="A mischievous little imp demon, chubby charcoal-black body with glowing orange magma cracks, small curved horns of cooled lava rock, tiny bat-like wings with ember-orange membranes, a pointed tail tipped with a small flame, wide toothy grin with two little fangs, bright yellow eyes, holding a three-pronged pitchfork made of glowing molten metal. Playful and cheeky, not scary. Charcoal black, magma orange, ember yellow and dark red." ,
	attack=A("aoe", "area", "ground", "中距離（約120px）。着弾点の半径約45px、溶岩床は数秒残留",
		"フォークを地面に突き立てると、赤く光るひびが地面を一直線に走り、敵の足元から溶岩が噴き上がる。噴出後はぐつぐつ煮立つ溶岩溜まりが残り、上にいる敵を焼き続ける。",
		"0〜20f フォークを振り上げてくるり／24f 地面に突き刺す／24〜32f ひびが走る／32f 溶岩噴出（ロジック32f）／36f〜 溶岩床／40〜48f 得意げに笑う"),
	parts=parts(HUMANOID, ["horn_front", "horn_back", "wing_front", "wing_back", "tail_1", "tail_2", "tail_flame", "pitchfork", "mouth"]),
	motions=[
		M("hover_idle", 24, "Hovers a little above the ground with quick tiny wing flaps, tail flame flickers, grins and spins the fork.", loop=True),
		M("hover_move", 24, "Flies low and bobbing forward, leaning in, tail wagging.", loop=True),
		M("attack_lava_fork", 48, "Raises the fork and twirls it (0-20), stabs it into the ground at 24, a glowing crack races to the enemy, lava erupts at 32, laughs holding its belly (40-48).", hit=32),
		M("hurt", 12, "Squeaks and tumbles in the air, wings flap frantically, rights itself."),
		M("death", 30, "Spins, pops into a puff of smoke with a few cooling black rock chunks dropping and the fork clattering down."),
		M("spawn", 30, "Rises out of a small bubbling lava puddle, shakes off drips and grins (0-30)."),
	],
	effects=[
		E("ground_crack_runner", 10, "main", "ground", "ground_target", "attack_lava_fork@24", "A glowing orange crack racing horizontally along the ground, small sparks popping up along it."),
		E("lava_geyser", 20, "impact", "front", "ground_target", "attack_lava_fork@32", "Lava geyser bursting up from the ground: bright orange-yellow molten column with blobs and black rock bits."),
		E("lava_pool_floor", 30, "linger", "ground", "ground_target", "attack_lava_fork@36", "Bubbling orange lava puddle on the ground with a crust of black rock and popping bubbles, gentle heat shimmer.", loop=True),
		E("spawn_lava_puddle", 20, "charge", "ground", "self", "spawn@0", "Small bubbling lava puddle swelling upward."),
	],
	sfx=["magic_cast_fire", "magic_hit_fire", "unit_hit_03", "unit_die", "NEW:溶岩がボコボコ泡立つループ", "NEW:小悪魔のくすくす笑い"],
))

# ---------------------------------------------------------------- G26
G.append(dict(
	id="G26", archetype="beauty_idol", size="medium",
	palette=["#dfe6ff", "#a89be8", "#fff6c8", "#5a4f9a"],
	concept_ja="月光石の淡い光から生まれた癒し系アイドル。三日月のマイクで静かなバラードを歌い、月光の音符を仲間に届けると、仲間の足元に三日月の輪が灯ってしばらくの間じわじわ回復する（継続回復）。",
	appearance_en="A gentle idol girl, chibi proportions about 2.5 heads tall, long silver-lavender hair with a crescent-moon hair clip, soft violet eyes with star highlights, small star earrings, a stage outfit of pastel lavender and white: a layered dress with a knee-length puffy skirt over white leggings, a sheer shawl printed with moon phases floating behind her, long gloves, short white boots, holding a crescent-moon-shaped handheld microphone set with a glowing moonstone." + BEAUTY_SUFFIX,
	attack=A("heal", "ally", "projectile", "中距離（約100px）。味方1体に継続回復",
		"三日月マイクを胸の前で両手で持って歌い、息を吹きかけるように月光の音符（光の雫）を味方へ送る。届くと味方の足元に回る三日月の輪が灯り、小さな星が立ちのぼり続ける。",
		"0〜20f 目を閉じて歌い出す（足元に音の波紋）／28f 音符を送る（ロジック28f）／36f 到着・継続回復の輪／37〜45f 微笑んで首をかしげる"),
	parts=parts(GIRL, ["moon_mic", "moon_shawl_1", "moon_shawl_2", "hair_clip"]),
	motions=[
		M("idle", 24, "Sways gently humming, shawl floats, holds the mic near her chest, slow blink and soft smile.", loop=True),
		M("walk", 24, "Light skipping steps, hair and shawl bouncing, waves a little to allies.", loop=True),
		M("heal_lullaby", 45, "Closes her eyes and sings into the moon mic (0-20), extends one hand and blows a glowing moon note toward the ally at 28, opens eyes and tilts her head with a smile (37-45).", hit=28),
		M("hurt", 12, "Flinches, hugs the mic, shawl flutters, recovers with a brave face."),
		M("death", 30, "Smiles and waves softly, then dissolves into pale moonlight petals drifting upward."),
		M("spawn", 36, "A moonbeam shines down, she descends slowly inside it (0-24) and lands with a little twirl and a peace-style hand pose without letters (24-36)."),
	],
	effects=[
		E("song_waves", 20, "charge", "front", "self", "heal_lullaby@0", "Soft lavender sound ripples spreading from a microphone, tiny star sparkles."),
		E("moon_note_projectile", 8, "main", "front", "projectile", "heal_lullaby@28", "A glowing pale-yellow droplet of moonlight shaped like a musical note symbol (no letters), sparkle trail.", loop=True),
		E("regen_moon_aura", 24, "linger", "ground", "target", "heal_lullaby@36", "A crescent-shaped ring of soft moonlight slowly rotating at an ally's feet with tiny stars rising.", loop=True),
		E("spawn_moonbeam", 24, "main", "sky", "self", "spawn@0", "A soft vertical beam of pale lavender moonlight from above with sparkles drifting down."),
	],
	sfx=["heal_cast", "attack_heal", "unit_hit_01", "unit_die", "golem_spawn_02", "NEW:オルゴール風の短いハミング"],
))

# ---------------------------------------------------------------- G32
G.append(dict(
	id="G32", archetype="knight", size="large",
	palette=["#6b7a8a", "#c9d3dc", "#2a3a5a", "#7fd0ff"],
	concept_ja="アダマンタイトを鋼に練り上げて生まれた「生きた鎧」の重騎士。鎧の中は空洞で、兜の奥に鉱石の核火が青く灯る。大盾を据えて防御を固めると装甲が鋼色に輝き、受けるダメージを抑える（防御強化）。",
	appearance_en="A heavy full-plate living armor knight with no visible face: a dark closed helm with two glowing blue ember eyes inside, broad steel-blue plate armor with rivets and engraved borders, a massive rectangular tower shield with an abstract mountain emblem (no letters), a short heavy flanged mace, a tattered dark navy tabard. Huge, solid, dependable. Steel blue-grey, bright steel highlights, dark navy cloth and blue eye glow.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"盾の陰から重い鎚矛を振り下ろす。命中で鋼の火花。",
		"0〜14f 鎚矛を振りかぶる／24f 命中／25〜40f 盾の陰に戻す"),
	skills=[S("steel_fortify", "fortify_stance", "出撃後と以後12秒ごと（防御強化・一定時間）", "buff", "self", "self",
		"大盾を地面に据えて身を沈めると、鎧の縁を鋼色の光が走って全身が輝く。強化中の被弾は青白い火花で弾かれる演出。",
		"18f 盾を据える、22f 鋼の輝き開始")],
	parts=parts(HUMANOID, ["tower_shield", "mace", "helm", "helm_eye_glow", "tabard_front", "tabard_back"]),
	motions=[
		M("idle", 24, "Stands rigid behind the shield, eye embers flicker, tabard sways; the empty helm tilts slightly.", loop=True),
		M("walk", 24, "Heavy clanking march, shield forward, armor plates shifting.", loop=True),
		M("attack_mace_smash", 40, "Raises the mace over the shield's edge (0-14), smashes down at 24, pulls back behind the shield (25-40).", hit=24),
		M("fortify_stance", 40, "Plants the shield firmly at 18 and lowers its stance, steel light runs along armor edges from 22, settles into the fortified pose."),
		M("fortify_idle", 24, "Held fortified pose behind a planted shield, armor shining faintly.", loop=True),
		M("hurt", 12, "Armor clangs, the helm jolts, the eye embers flare."),
		M("death", 36, "Armor pieces fall apart one by one with clangs, leaving an empty pile; the blue core ember floats up out of the helm and fades."),
		M("spawn", 30, "Pieces of armor fly in and click together from the boots up, helm last, eyes ignite (0-30)."),
	],
	effects=[
		E("mace_impact", 16, "impact", "front", "target", "attack_mace_smash@24", "Heavy steel-grey impact burst with blue-white sparks."),
		E("fortify_steel_shine", 24, "linger", "front", "self", "fortify_stance@22", "Steel-blue light running along the edges of armor plates and a faint shining outline around the knight.", loop=True),
		E("guard_spark", 10, "impact", "front", "self", "on_hit_fortified@0", "Blue-white sparks bouncing off a shield surface."),
		E("armor_assemble_spawn", 20, "main", "front", "self", "spawn@0", "Pieces of steel armor flying in with motion lines and blue sparks as they lock together."),
	],
	sfx=["attack_bash_01", "buff_cast", "unit_hit_02", "unit_die", "golem_spawn_03", "NEW:重装鎧のガシャン足音"],
))

# ---------------------------------------------------------------- G33
G.append(dict(
	id="G33", archetype="machine", size="medium",
	palette=["#3d6fe0", "#c9a45b", "#e8f7ff", "#1b2a5a"],
	concept_ja="蒼玉を蓄電核にした雷の機巧人形。背中のコイル塔に雷を溜め、指先から放つ雷撃が最初の敵から次の敵へ、さらに次へと跳ね回る（連鎖雷撃）。",
	appearance_en="An elegant clockwork automaton mage (a mechanical doll, not human): brass frame and deep-blue lacquered armor plates, a tall coil spire on its back crowned with three floating sapphire rings, mechanical articulated hands with sparking fingertips, a long coat-tail made of overlapping blue metal plates, a smooth face plate with a single round sapphire lens eye. Precise and dramatic. Sapphire blue, brass gold, electric white and dark navy.",
	attack=A("beam", "line", "weapon", "中距離（約120px）。最前列の敵→最大2体へ連鎖",
		"背のコイル塔に青白い雷が溜まり、指先を突き出すと稲妻が最前列の敵を撃ち、そこから次の敵、さらに次の敵へ跳ねる（連鎖ごとに少し細くなる）。",
		"0〜22f コイル塔の輪が回転し放電音／28f 主雷撃命中（ロジック28f）／31f 1回目の連鎖／34f 2回目の連鎖／35〜45f 指先から煙"),
	parts=parts(HUMANOID, ["coil_spire", "sapphire_ring_1", "sapphire_ring_2", "sapphire_ring_3", "coat_tail_plates", "lens_eye"]),
	motions=[
		M("idle", 24, "Coil rings rotate slowly, small arcs crackle between them, the automaton's head ticks and tilts.", loop=True),
		M("walk", 24, "Precise mechanical steps with tiny joint ticks, coat-tail plates swaying.", loop=True),
		M("attack_chain_lightning", 45, "Coil rings spin fast and fill with lightning (0-22), thrusts one hand forward with fingers spread, main bolt hits at 28, chain jumps at 31 and 34, flicks smoking fingertips (35-45).", hit=28, hits=[28, 31, 34]),
		M("hurt", 12, "Short-circuit jitter, sparks pop from joints, lens eye flickers."),
		M("death", 36, "Sparks fizzle, the coil spire tilts and collapses, joints lock up and the automaton slumps forward as the lens eye goes dark."),
		M("spawn", 30, "Stands motionless, then the lens eye powers on, rings start spinning with a crackle and it bows mechanically (0-30)."),
	],
	effects=[
		E("coil_charge", 22, "charge", "back", "self", "attack_chain_lightning@0", "Three sapphire rings on a coil spire spinning with crackling blue-white electricity building up."),
		E("lightning_bolt_main", 8, "main", "front", "weapon", "attack_chain_lightning@28", "Jagged bright blue-white lightning bolt from fingertips to a target."),
		E("chain_arc_jump", 8, "main", "front", "target", "attack_chain_lightning@31,attack_chain_lightning@34", "Thinner jagged lightning arc jumping from one target to the next one behind it."),
		E("lightning_hit_flash", 10, "impact", "front", "target", "attack_chain_lightning@28,attack_chain_lightning@31,attack_chain_lightning@34", "White-blue electric starburst with small zigzag sparks."),
	],
	sfx=["magic_cast_lightning", "magic_hit_lightning", "unit_hit_03", "unit_die", "golem_spawn_01"],
))

# ---------------------------------------------------------------- G34
G.append(dict(
	id="G34", archetype="swordsman", size="medium",
	palette=["#e0445a", "#3a0f1e", "#d8d8e0", "#8a1f33"],
	concept_ja="紅玉の深紅に魅入られた吸血の剣士。紅玉の魔剣は斬った相手の生命力を赤い光の粒として吸い上げ、持ち主の傷を癒やす（吸血）。夜会の貴公子のような所作の剣士。",
	appearance_en="An elegant young vampire swordsman, chibi proportions, swept silver-white hair, crimson eyes, a confident smirk showing two tiny fangs, a high-collared black and wine-red long coat with ruby buttons and silver trims, a white cravat, black gloves, polished boots, wielding a slender sabre whose blade is translucent ruby-red crystal with a bat-wing-shaped guard. Noble and dramatic. Ruby red, deep wine black, silver and crimson.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"紅玉の魔剣で優雅に斜めに斬り上げる。命中した敵から紅いきらめきの粒が流れ出し、剣士へ吸い込まれて傷が癒える（流血表現なし、宝石の光の粒で表す）。",
		"0〜12f 剣をくるりと回して構える／22f 斬撃命中（ロジック22f）／24〜34f 光の粒が剣士へ流れ込む／35〜40f 前髪をかき上げる"),
	parts=parts(HUMANOID, ["ruby_sabre", "coat_tail_1", "coat_tail_2", "cravat", "mouth"]),
	motions=[
		M("idle", 24, "Twirls the ruby sabre lazily, coat tails sway, smirks and blinks.", loop=True),
		M("walk", 24, "Unhurried noble stride, sabre resting on his shoulder, coat flowing.", loop=True),
		M("attack_crimson_slash", 40, "Spins the sabre into a ready stance (0-12), slashes diagonally upward at 22, ruby glints stream from the target into him (24-34), brushes back his hair (35-40).", hit=22),
		M("hurt", 12, "Recoils, covers his face with the coat sleeve dramatically, recovers."),
		M("death", 30, "Frame 1: he drops to one knee using the sabre as support, weakened. Frame 2: his body begins dissolving into small ruby-red bat silhouettes, lower half already scattered. Frame 3: only his head and shoulders remain, the rest a swirling cloud of bats. Frame 4: only a swirl of tiny ruby bats flying away, no human body parts remaining at all."),
		M("spawn", 30, "A swirl of small ruby bat silhouettes gathers and forms him, coat flaring, sabre drawn (0-30)."),
	],
	effects=[
		E("crimson_slash_arc", 12, "main", "front", "weapon", "attack_crimson_slash@20", "Rising diagonal ruby-red crescent slash with a dark wine edge and glitter."),
		E("life_drain_stream", 12, "main", "front", "target", "attack_crimson_slash@24", "Stream of glowing ruby-red sparkle particles flowing from the target toward the swordsman (no blood, gem-like glints)."),
		E("lifesteal_heal_glow", 14, "impact", "front", "self", "attack_crimson_slash@34", "Soft crimson glow enveloping the swordsman with rising rose-red sparkles."),
		E("spawn_bat_swirl", 24, "main", "front", "self", "spawn@0", "Swirl of tiny ruby-red bat-shaped silhouettes spiraling inward."),
	],
	sfx=["attack_slash_02", "attack_slash_03", "unit_hit_02", "unit_die", "golem_spawn_02", "NEW:生命力を吸う「シュワァ」"],
))

# ---------------------------------------------------------------- G35
G.append(dict(
	id="G35", archetype="beauty_idol", size="medium",
	palette=["#7af0ff", "#ff9ad5", "#fff27a", "#ffffff"],
	concept_ja="光を七色に分ける時空晶のプリズムから生まれたステージアイドル。プリズムのペンライトを振ると虹色のスポットライトが仲間を照らし、炎・氷・雷などの属性への耐性の膜を与える（属性耐性付与）。攻撃はプリズムの虹ビーム。",
	appearance_en="A sparkly, energetic idol girl, chibi proportions about 2.5 heads tall, short bob hair in cyan with rainbow gradient tips, big bright eyes with star-shaped highlights, a small prism-crystal tiara, a holographic idol outfit: white cropped-length jacket over a full-coverage top, iridescent trims, a pleated skirt over shorts and leggings, knee-high white boots, holding a prism-crystal penlight wand that casts rainbow light." + BEAUTY_SUFFIX,
	attack=A("beam", "single", "weapon", "中距離（約80px）",
		"ペンライトを振り抜いて決めポーズ、先端のプリズムから細い虹色のビームが一直線に敵を撃つ。",
		"0〜12f ステップ＆ターン／20f ビーム命中（ロジック20f）／21〜36f ウインクでポーズ"),
	skills=[S("prism_spotlight", "buff_spotlight", "出撃時と以後15秒ごと（周囲に属性耐性付与）", "buff", "allies", "sky",
		"くるっと回ってペンライトを空へ向けると、上空から虹色のスポットライトが範囲内の味方を順に照らし、味方の体に虹色の薄い膜がまとう。",
		"24f ペンライトを空へ、28〜44f スポットライトが味方を照らす、36f 付与")],
	parts=parts(GIRL, ["prism_penlight", "tiara", "jacket_tail"]),
	motions=[
		M("idle", 24, "A small idol dance loop: side step, penlight sway, hip-free cute bounce, wink at frame 18.", loop=True),
		M("walk", 24, "Skippy dance-walk with penlight waving, hair bouncing.", loop=True),
		M("attack_prism_beam", 36, "Frame 1: she spins once and raises the penlight. Frame 2: she points the penlight forward, a wide rainbow beam blast erupting from its tip toward the right, beam edges soft and glowing, fading gently into transparency with no hard edges. Frame 3: the rainbow beam at full power, a bright cone of soft light streaming rightward, she braces with both hands on the penlight. Frame 4: beam gone, she winks and strikes a cute ending pose. The beam is always soft-edged glowing light, never a solid opaque shape.", hit=20),
		M("buff_spotlight", 48, "Frame 1: she twirls and points the penlight to the sky. Frame 2: a soft cone of golden-white light shines down on her from above like a stage spotlight, its edges faint and diffuse, blending smoothly into the background, sparkling dust motes inside the light. Frame 3: she poses happily inside the gentle spotlight glow, light soft and semi-transparent, no hard edges, no panel shape. Frame 4: the light fades out completely, she finishes with a heart-shaped hand gesture. The spotlight is always a faint diffuse glow, never an opaque trapezoid panel."),
		M("hurt", 12, "Stumbles mid-dance, tiara slips, she fixes it with a determined pout."),
		M("death", 30, "Idol's final curtain. Frame 1: waving goodbye to the audience. Frame 2: body beginning to sparkle and dissolve at the edges. Frame 3: half dissolved into rainbow sparkles, torso fragmenting. Frame 4: only a cloud of rainbow sparkles remaining, no standing figure. The sequence must end fully dispersed; never return to a normal standing pose in frame 4."),
		M("spawn", 36, "Frame 1: a burst of rainbow sparkles with no character yet. Frame 2: she materializes inside the sparkles in a crouched compact pose, semi-transparent. Frame 3: she stands fully formed at normal size, sparkles dissipating around her. Frame 4: she hops once in place at the same normal size, landing in her idol pose. Her body size stays consistent across all frames, no jumping scale changes."),
	],
	effects=[
		E("prism_beam", 16, "main", "front", "weapon", "attack_prism_beam@18",
			"A thick powerful horizontal beam of light with clearly separated parallel rainbow bands (red, orange, yellow, green, blue, violet stripes visibly layered along the beam) around a brilliant white-hot core, prismatic sparkles and luminous mist trailing around it. The rainbow stripes must be visibly distinct, never a uniform pink-white mass.",
			frame_labels_en=[
				"at ignition, the beam already formed at about 60 percent length",
				"at full length and full brightness, rainbow bands clearly separated",
				"at full strength, the core flaring brighter with prismatic sparkles scattering",
				"dissipating into breaking bands of colored light and sparse glints",
			], scale_mult=1.8),
		E("prism_beam_hit", 12, "impact", "front", "target", "attack_prism_beam@20", "Small rainbow starburst with prism shards."),
		E("rainbow_spotlight", 24, "main", "sky", "sky_above_target", "buff_spotlight@28", "A cone of rainbow stage spotlight shining down from above onto an ally, sparkles floating in the light."),
		E("resist_film_aura", 24, "linger", "front", "target", "buff_spotlight@36", "Thin iridescent soap-bubble-like film shimmering around an ally.", loop=True),
		E("spawn_prism_flash", 20, "impact", "front", "self", "spawn@0", "Bright white flash splitting into radiating rainbow beams."),
	],
	sfx=["buff_cast", "attack_magic", "unit_hit_01", "unit_die", "golem_spawn_02", "NEW:キラキラした歓声風シンセ"],
))

# ---------------------------------------------------------------- G36
G.append(dict(
	id="G36", archetype="beauty_maid", size="medium",
	palette=["#8ff0a0", "#3b7d4a", "#fff3d6", "#ffa8c8"],
	concept_ja="精霊石の森の庭園に仕える、元気な庭師メイド。大きなじょうろで傷ついた仲間ひとりに命の水をたっぷり注ぐと、足元から大輪の花が咲いて大きく回復する（単体大回復）。",
	appearance_en="A cheerful gardener maid girl, chibi proportions about 2.5 heads tall, fluffy forest-green twin-tail hair decorated with leaves and small pink flowers, warm green eyes, a classic maid dress in moss green and cream with a long skirt, puffed sleeves and a white apron embroidered with leaves, gardening gloves, brown boots, holding a large brass watering can inlaid with glowing mint spirit stones, glowing mint water spilling from the rose spout." + BEAUTY_SUFFIX,
	attack=A("heal", "ally", "ground", "中距離（約100px）。味方1体に大回復",
		"じょうろを両手で大きく振り、光る命の水を弧を描いて味方の足元へ注ぐ。地面から大輪の花がぐんぐん咲き開き、花の光が仲間を包み込んで花びらが舞い上がる。",
		"0〜18f じょうろを振りかぶる／20〜34f 水が弧を描いて届く／36f 大輪が咲き回復（ロジック36f）／37〜54f 花びらが舞い、両手でガッツポーズ"),
	parts=parts(GIRL, ["watering_can", "watering_can_water", "twintail_front", "twintail_back", "hair_flowers"]),
	motions=[
		M("idle", 24, "Hums while watering a tiny sprout at her feet, twin tails bounce, smiles.", loop=True),
		M("walk", 24, "Brisk cheerful steps, watering can swinging in one hand.", loop=True),
		M("heal_bloom_shower", 54, "Swings the watering can back (0-18), pours a glowing arc of water toward the ally (20-34), a giant flower bursts into bloom under them at 36, she cheers with both fists (37-54).", hit=36),
		M("hurt", 12, "Splashes herself with water, startled 'eep' face, shakes it off."),
		M("death", 30, "Sits down tiredly and smiles, then her figure scatters into flower petals blown away."),
		M("spawn", 36, "A big flower bud grows from the ground and opens; she hops out of the center (0-36)."),
	],
	effects=[
		E("watering_arc_stream", 16, "main", "front", "weapon", "heal_bloom_shower@20", "Arc of glowing mint water droplets pouring from a rose spout in a long curve."),
		E("giant_bloom_heal", 30, "impact", "ground", "ground_target", "heal_bloom_shower@34", "A huge pink-and-white flower blooming open from the ground under an ally, petals unfolding, soft green-gold light rising."),
		E("petal_rise_sparkles", 24, "linger", "front", "target", "heal_bloom_shower@40", "Pink petals and green leaf sparkles spiraling upward around an ally."),
		E("spawn_bud_bloom", 24, "main", "ground", "self", "spawn@0", "Flower bud growing up from the ground and opening wide."),
	],
	sfx=["heal_cast", "magic_hit_nature", "unit_hit_01", "unit_die", "golem_spawn_02", "NEW:じょうろの水音"],
))
