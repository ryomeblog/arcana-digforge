# -*- coding: utf-8 -*-
from common import *

G = []

DRAGON = QUAD + ["horn", "wing_front_upper", "wing_front_lower", "wing_back_upper", "wing_back_lower", "tail_4", "tail_blade"]
BIRD = ["body", "chest_core", "neck", "head", "beak", "crest", "eye_blink",
	"wing_front_inner", "wing_front_outer", "wing_back_inner", "wing_back_outer",
	"leg_front", "talon_front", "leg_back", "talon_back", "tail_feather_1", "tail_feather_2", "tail_feather_3"]

# ---------------------------------------------------------------- G27
G.append(dict(
	id="G27", archetype="beauty_idol", size="medium",
	palette=["#ffd23c", "#ff8a3c", "#ffffff", "#d1462f"],
	concept_ja="太陽石の輝きを宿したトップアイドル。太陽のマイクで熱いアンセムを歌い上げると、背後に日輪が昇って陽光が仲間を照らし、攻撃力を高める（攻撃力強化）。攻撃は陽光のシャウトで敵を焼く。",
	appearance_en="A radiant top idol girl, chibi proportions about 2.5 heads tall, long golden-orange hair in a high ponytail tied with a sunburst ornament, bright confident orange eyes and a wink, a sun-themed stage outfit: white and gold jacket with a short cape, a tiered orange skirt over shorts and leggings, gold boots, holding a microphone whose head is a small sun disk set with a glowing sunstone. Charismatic center-stage energy." + BEAUTY_SUFFIX,
	attack=A("projectile", "single", "weapon", "中距離（約80px）",
		"太陽のマイクに向かって力強くシャウトすると、陽光の音の波（橙色の弧）が飛んで敵を焼く。",
		"0〜12f マイクを口元へ、前かがみ／20f シャウト波命中（ロジック20f）／21〜36f 拳を突き上げる"),
	skills=[S("solar_anthem", "buff_anthem", "出撃時と以後12秒ごと（周囲の攻撃力強化）", "buff", "allies", "sky",
		"マイクを天に掲げて歌い上げると、背後に巨大な日輪が昇り、上空から陽光の帯が範囲内の味方へ降り注ぐ。強化中の味方は足元から橙色の炎のようなオーラが立ちのぼる。",
		"20f 日輪が昇り始める、36f 陽光が降る＝付与、36〜60f 歌い続けて決めポーズ")],
	parts=parts(GIRL, ["sun_mic", "ponytail_1", "ponytail_2", "short_cape", "hair_ornament"]),
	motions=[
		M("idle", 24, "Confident dance pose loop: hand on hip, points to the sky, ponytail swings, wink at frame 20.", loop=True),
		M("walk", 24, "Stage strut with a bounce, waving to allies, ponytail and cape flowing.", loop=True),
		M("attack_sunshout", 36, "Leans in with the mic close (0-12), shouts powerfully releasing an orange sound wave that hits at 20, thrusts her fist up (21-36).", hit=20),
		M("buff_anthem", 60, "Raises the sun mic to the sky (0-20) as a giant sun disk rises behind her, sings with her free arm sweeping wide, sunlight pours onto allies at 36, holds a finale pose (48-60)."),
		M("hurt", 12, "Staggers, shields eyes, then shakes her head and grins."),
		M("death", 36, "Bows deeply to the audience, then dissolves into golden sun sparkles rising like a sunset."),
		M("spawn", 45, "A golden spotlight beam slams down (0-12), she descends in it with a spin (12-34) and lands in a center-stage pose (34-45)."),
	],
	effects=[
		E("sun_shout_wave", 10, "main", "front", "projectile", "attack_sunshout@14", "Bright orange-yellow arc-shaped sound waves rippling forward with heat shimmer.", loop=True),
		E("sun_shout_hit", 14, "impact", "front", "target", "attack_sunshout@20", "Warm orange starburst with small sun-ray spikes."),
		E("sun_disk_backdrop", 40, "main", "back", "self", "buff_anthem@20", "A large radiant sun disk with rotating rays rising behind a performer, glowing gold edges."),
		E("sunbeam_flood", 24, "main", "sky", "sky_above_target", "buff_anthem@32", "Wide warm golden light beams pouring diagonally down from the sky onto the ground area."),
		E("atk_up_aura", 24, "linger", "front", "target", "buff_anthem@36", "Orange flame-like aura rising from an ally's feet with small sun sparkles.", loop=True),
		E("spawn_sunbeam", 20, "main", "sky", "self", "spawn@0", "Thick golden spotlight beam from above with dust motes sparkling."),
	],
	sfx=["buff_cast", "magic_cast_holy", "attack_magic", "unit_hit_01", "unit_die", "golem_spawn_02", "NEW:歓声＋シンセのアンセム一節（2秒）"],
))

# ---------------------------------------------------------------- G28
G.append(dict(
	id="G28", archetype="swordsman", size="medium",
	palette=["#9aa6ff", "#1c2350", "#f4f6ff", "#ffd76a"],
	concept_ja="天から落ちた星鉄で鍛えた刀を携える流星の剣士。前線を流れ星のように飛び越え、敵の後列（遠距離・魔法役）へ一直線に斬り込む（後列優先）。",
	appearance_en="A cool, swift young swordsman, chibi proportions, a navy hooded short cloak embroidered with tiny glowing star patterns, silver-blue hair peeking from the hood, one sharp eye glowing starlight white, a long scarf trailing behind, light dark-blue armor on the forearms and shins, wielding a slim single-edged sword of dark star-iron with glittering constellation-like specks along the blade. Silent and sharp. Periwinkle blue, deep navy, starlight white and small gold accents.",
	attack=A("melee", "single", "weapon", "跳躍突入：前線を越えて後列の敵（約100px先まで）へ。以降は密着",
		"身を沈めて高く跳び上がり、流れ星の軌跡を描いて前線を飛び越え、後列の敵へ急降下斬り。着地点で星屑が弾ける。突入後はその場で素早い斬撃を続ける。",
		"meteor_leap: 0〜14f 身を沈める／16〜30f 跳躍（流星化）／38f 急降下斬り命中（ロジック38f）／39〜54f 着地・抜刀残心。通常 slash: 14f 命中"),
	parts=parts(HUMANOID, ["star_sword", "hood", "cloak_1", "cloak_2", "scarf_1", "scarf_2", "eye_glow"]),
	motions=[
		M("idle", 24, "Still and watchful, hand resting on the sword hilt, scarf and cloak drift, the glowing eye glints.", loop=True),
		M("walk", 24, "Silent fast run, low posture, cloak streaming, star embroidery twinkling.", loop=True),
		M("attack_meteor_leap", 54, "Crouches deep (0-14), leaps high off-screen-top becoming a streak of starlight (16-30), dives down diagonally onto the back-row enemy hitting at 38, lands in a kneeling slash pose and rises (39-54).", hit=38),
		M("attack_slash", 30, "Quick horizontal draw-slash at 14 with a star-spark trail, resheathes partially.", hit=14),
		M("hurt", 12, "Cloak whips, slides back, eye narrows."),
		M("death", 30, "Steps back, looks up to the sky, and turns into a streak of starlight rising upward and vanishing."),
		M("spawn", 30, "A falling star streaks down onto the lane (0-12) and bursts; he rises from a kneel (14-30)."),
	],
	effects=[
		E("shooting_star_trail", 20, "main", "sky", "self", "attack_meteor_leap@16", "Long glittering trail of a shooting star in white and periwinkle blue with sparkles."),
		E("dive_impact_starburst", 20, "impact", "front", "target", "attack_meteor_leap@38", "Bright star-shaped burst with scattered star sparkles and a ring of blue light on the ground."),
		E("star_slash_arc", 10, "impact", "front", "weapon", "attack_slash@14", "Thin crescent slash dotted with tiny constellation sparkles."),
		E("spawn_falling_star", 16, "main", "sky", "self", "spawn@0", "Falling star streaking diagonally down and bursting on the ground."),
	],
	sfx=["attack_slash_03", "attack_slash_01", "magic_hit_star", "unit_hit_03", "unit_die", "golem_spawn_01", "NEW:流れ星の「ヒューン」"],
))

# ---------------------------------------------------------------- G29
G.append(dict(
	id="G29", archetype="demon", size="medium",
	palette=["#1a1030", "#6a3cc8", "#c69cff", "#000000"],
	concept_ja="虚空鉱の底なしの闇から這い出た虚無の悪魔。掌に小さな黒い特異点を生み出して敵陣へ放ち、開いた渦に周囲の敵を引き寄せて一か所にまとめ、最後に圧縮して弾けさせる（引き寄せ）。",
	appearance_en="A sleek, slender demon with dark indigo-black skin polished like void ore, long swept-back curved horns flecked with faint violet star specks, a hollow ring-shaped halo of black void with a violet rim floating behind its head, a flowing tattered cloak like a starless night sky, glowing violet eyes, long clawed hands cradling a tiny black sphere with a violet event-horizon rim. Mysterious and elegant, cool rather than grotesque. Deep indigo, violet, lilac glow and black.",
	attack=A("aoe", "area", "projectile", "中距離（約120px）。着弾点の半径約70pxを中心へ引き寄せ",
		"両手の間で黒い特異点を育て、敵陣へ放つ。着弾点で特異点が渦を巻く黒紫の穴に広がり、周囲の敵が線を引いて中心へ吸い寄せられ、最後に内側へ潰れて紫の閃光で弾ける。",
		"0〜24f 掌の間で特異点を育てる／30f 投擲／36f 着弾・渦展開（引き寄せ開始）／36〜52f 引き寄せ／40f ダメージ（ロジック40f）／52f 爆縮／53〜60f 手を下ろす"),
	parts=parts(HUMANOID, ["horn_front", "horn_back", "void_halo", "cloak_1", "cloak_2", "cloak_3", "void_orb"]),
	motions=[
		M("float_idle", 24, "Floats with toes off the ground, cloak drifting like smoke, the void halo slowly rotates, the little black sphere orbits its fingers.", loop=True),
		M("float_move", 24, "Glides forward smoothly without walking, cloak trailing.", loop=True),
		M("attack_void_singularity", 60, "Brings both hands together growing a black singularity between them (0-24), throws it forward at 30, holds a hand out controlling the vortex (36-52), clenches the fist at 52 to implode it, lowers hands (53-60).", hit=40),
		M("hurt", 12, "Body glitches into a smeared afterimage for a moment, then reforms."),
		M("death", 36, "Collapses inward into a tiny black dot with streaks of violet light sucked in, then the dot blinks out."),
		M("spawn", 36, "A vertical tear in space opens (0-12), it steps out of the darkness (12-30), the tear zips shut (30-36)."),
	],
	effects=[
		E("void_orb_charge", 24, "charge", "front", "weapon", "attack_void_singularity@0", "Small black sphere growing between two hands with violet light streaks being sucked into it."),
		E("void_orb_projectile", 8, "main", "front", "projectile", "attack_void_singularity@30", "Black sphere with a glowing violet rim flying with a warped distortion trail.", loop=True),
		E("singularity_vortex", 24, "main", "ground", "ground_target", "attack_void_singularity@36", "A swirling black-violet vortex hole (ellipse on the ground plane, slightly upright), spiraling arms of dark energy.", loop=True),
		E("pull_streaks", 16, "main", "front", "ground_target", "attack_void_singularity@38", "Speed lines and dust streaks converging toward a central point from both sides."),
		E("void_implosion_burst", 20, "impact", "front", "ground_target", "attack_void_singularity@52", "Vortex collapsing to a point then bursting in a sharp violet flash ring with black shards."),
		E("spawn_space_tear", 30, "main", "front", "self", "spawn@0", "Vertical jagged tear in space opening to reveal starless darkness with violet edges, then closing."),
	],
	sfx=["magic_cast_void", "magic_hit_void", "unit_hit_03", "unit_die", "golem_spawn_03"],
))

# ---------------------------------------------------------------- G30
G.append(dict(
	id="G30", archetype="dragon", size="large",
	palette=["#ff8a3c", "#c4471c", "#ffd26a", "#fff2dc"],
	concept_ja="竜晶石の結晶卵から孵った若き晶竜。結晶の爪で前方の敵をまとめて薙ぎ払い（範囲斬撃）、3回に1回は空へ舞い上がって竜晶の炎を上空から地上へ吹き下ろし、斬り裂くように一帯を焼き払う。",
	appearance_en="A majestic yet appealing young dragon, quadruped, orange dragon-crystal scales with translucent faceted crystal plates along the spine and wing edges, glowing amber crystal horns, broad bat-like wings with crystalline membranes catching light, powerful forelimbs with long crystal claws, bright golden eyes, a long tail ending in a crystal blade, ember wisps from its nostrils. Proud and powerful. Dragon orange, deep burnt orange shading, amber crystal glow and cream underbelly.",
	attack=A("aoe", "area", "weapon", "近距離（約40px）・前方の幅約70pxを薙ぐ。3回に1回はブレス（範囲約120px）",
		"通常：後ろ脚で立ち上がり、結晶の爪で3本の斬撃を前方に重ねて範囲内の敵をまとめて薙ぎ払う。3回目：翼で舞い上がり、上空から地上へ竜晶の炎を斜めに吹き下ろす。炎の奔流が地面に当たって左右へ燃え広がり、着弾点で爆炎が上がる。",
		"claw: 0〜16f 立ち上がり／22f 3本爪命中（ロジック22f）／23〜40f 着地。breath: takeoff 24f→ 0〜24f 喉が光る溜め／26f 炎の奔流発射／36f 地面着弾（ロジック36f）／36〜50f 炎が燃え広がる／51〜60f 口を閉じる→land 20f"),
	skills=[S("crystal_sky_breath", "attack_sky_breath", "3回目の攻撃ごと（範囲斬撃の演出差し替え）", "breath", "area", "sky",
		"飛び上がって上空から地上へ炎の奔流を吹き下ろす。奔流→地面に燃え広がる炎→着弾の爆炎、の3段演出。",
		"36f 着弾")],
	parts=parts(DRAGON, ["crystal_spine_plates", "throat_glow", "nostril_ember"]),
	motions=[
		M("idle", 30, "Wings folded, chest rising and falling, ember wisps puff from the nostrils, tail tip flicks, crystal plates twinkle.", loop=True),
		M("walk", 24, "Four-legged prowl, shoulders rolling, wings half-folded and bouncing, tail swaying for balance.", loop=True),
		M("attack_crystal_claw", 40, "Rears up on hind legs spreading wings (0-16), rakes down with the front claws leaving three crystal slashes at 22, lands back on all fours (23-40).", hit=22),
		M("takeoff", 24, "Crouches, beats wings powerfully and lifts off into a hover above the lane (gust of dust)."),
		M("fly_hover", 24, "Hovering in the air with strong wing beats, body rising and falling, tail undulating.", loop=True),
		M("attack_sky_breath", 60, "In the air: rears its head back with throat glowing brighter (0-24), opens its jaws and pours a torrent of crystal flame diagonally down at the ground ahead (26-50), the flame hits the ground at 36, closes its mouth with an ember puff (51-60).", hit=36),
		M("land", 20, "Descends with backward wing beats and lands on all fours with a small dust burst."),
		M("hurt", 16, "Flinches with a short roar, wings flare, crystals flash."),
		M("death", 40, "Lets out a sad roar, crashes to its side, crystal plates dim one by one, and the body hardens into dragon crystal that cracks into glowing shards."),
		M("spawn", 45, "A large dragon-crystal egg cracks (0-18), the dragon bursts out spreading its wings (18-32) and roars (32-45)."),
	],
	effects=[
		E("claw_rake_arcs", 14, "main", "front", "weapon", "attack_crystal_claw@20", "Three parallel curved crystal-orange claw slash arcs about 70px wide, with crystal glints."),
		E("claw_hit_shards", 16, "impact", "front", "target", "attack_crystal_claw@22", "Crystal shards and orange sparks bursting from multiple hit points."),
		E("wing_gust_dust", 16, "linger", "ground", "self", "takeoff@8", "Dust clouds blown outward on the ground by wing beats."),
		E("breath_charge_glow", 24, "charge", "front", "self", "attack_sky_breath@0", "Glowing amber light building in a dragon's throat and chest with sparks drawn into its mouth."),
		E("sky_breath_torrent", 26, "main", "sky", "sky_above_target", "attack_sky_breath@26", "A thick torrent of orange-gold crystal flame pouring diagonally downward from the upper right to the ground at lower left, flame tongues and crystal sparkles inside.", loop=True),
		E("ground_fire_spread", 36, "linger", "ground", "ground_target", "attack_sky_breath@36", "Flames spreading outward left and right along the ground from the impact point (about 120px wide), then flickering and dying down.", loop=True),
		E("breath_impact_explosion", 24, "impact", "front", "ground_target", "attack_sky_breath@36", "Fiery explosion bursting up from the ground with crystal fragments and a ring of fire."),
		E("spawn_egg_crack", 24, "impact", "front", "self", "spawn@0", "Large orange crystal egg cracking with light leaking out, then bursting into shell fragments."),
	],
	sfx=["attack_slash_03", "breath_fire", "magic_hit_fire", "unit_hit_02", "unit_die", "boss_appear", "NEW:若竜の咆哮", "NEW:力強い羽ばたき"],
))

# ---------------------------------------------------------------- G31
G.append(dict(
	id="G31", archetype="angel", size="large",
	palette=["#fff3b0", "#e8c770", "#a8d8ff", "#ffffff"],
	concept_ja="天界晶の光から生まれた守護天使の聖騎士。最初に受ける攻撃は、天界晶の盾の前で光の翼が閉じて完全に打ち消す（初撃無効）。その後は聖槍の突きで前線を守り抜く。",
	appearance_en="A tall, serene guardian angel knight, androgynous with a calm face and gentle closed eyes, chibi-scaled about 3 heads tall, pale gold and white armor inlaid with translucent pale-yellow celestial crystal plates, two large white feathered wings with crystal-tipped feathers, a halo made of floating crystal fragments, a large round radiant shield with a sun-like crystal center, and a long holy spear with a crystal blade. Dignified and protective. Pale celestial yellow, soft gold, sky blue accents and white.",
	attack=A("melee", "single", "weapon", "近距離（約40px）",
		"聖槍を引いて溜め、まっすぐに突き出す。槍の軌跡に金色の光の線が走り、命中点で聖なる光が弾ける。",
		"0〜14f 槍を引く／24f 突き命中（ロジック24f）／25〜40f 槍を回して構え直す"),
	skills=[S("celestial_aegis", "aegis_nullify", "戦闘中の最初の被弾（無効化）", "buff", "self", "self",
		"出撃時から盾の前に淡い金色のドームが張られている。最初の攻撃が当たる瞬間、光の翼が前に閉じて盾と重なり、金の六角紋が閃いて攻撃を完全に打ち消す。直後にドームが羽根になって散る。",
		"0f 翼が閉じる、4f 六角紋フラッシュ、12〜24f ドームが羽根になって消える")],
	parts=parts(HUMANOID, ["holy_spear", "round_shield", "wing_front_upper", "wing_front_lower", "wing_back_upper", "wing_back_lower", "crystal_halo"]),
	motions=[
		M("idle", 30, "Wings breathe open and closed slightly, the crystal halo rotates, feathers drift down occasionally.", loop=True),
		M("walk", 24, "Slow solemn steps with wings half-open, spear upright, shield forward.", loop=True),
		M("attack_holy_thrust", 40, "Draws the spear back (0-14), thrusts forward hitting at 24 with a line of golden light, spins the spear back into stance (25-40).", hit=24),
		M("aegis_nullify", 24, "Wings sweep forward and close in front of the shield (0-4), a golden hexagonal sigil flashes, the knight does not move at all; wings reopen (12-24)."),
		M("hurt", 12, "Wings flinch, halo crystals jitter, steps back with a calm expression."),
		M("death", 40, "Kneels and folds its hands in prayer, the body becomes light and rises upward, scattering into white feathers."),
		M("spawn", 48, "A pillar of light descends (0-16), the angel floats down within it wings closed (16-36), wings unfold wide and it lands (36-48)."),
	],
	effects=[
		E("aegis_ready_aura", 24, "linger", "front", "self", "spawn@47", "Faint translucent golden dome in front of a shield with slow-moving hexagon highlights, shown until the first hit.", loop=True),
		E("aegis_block_flash", 16, "impact", "front", "self", "aegis_nullify@4", "Brilliant golden hexagonal sigil flashing in front of the shield with radiating light and white feathers bursting."),
		E("aegis_dissolve_feathers", 16, "linger", "front", "self", "aegis_nullify@12", "A golden dome dissolving into floating white feathers that drift away."),
		E("holy_thrust_line", 10, "main", "front", "weapon", "attack_holy_thrust@22", "Straight golden light line extending from a spear tip."),
		E("holy_hit_burst", 14, "impact", "front", "target", "attack_holy_thrust@24", "White-gold holy starburst with soft light rays."),
		E("spawn_light_pillar", 30, "main", "sky", "self", "spawn@0", "Vertical pillar of warm golden light from the sky with feathers drifting inside."),
	],
	sfx=["magic_cast_holy", "magic_hit_holy", "attack_bash_02", "unit_hit_02", "unit_die", "golem_spawn_03"],
))

# ---------------------------------------------------------------- G37
G.append(dict(
	id="G37", archetype="beast", size="large",
	palette=["#bfe9ff", "#eaf6ff", "#5aa0d0", "#7a6a5a"],
	concept_ja="氷河の水晶から生まれた巨大なマンモス。背と頭を覆う水晶の氷殻は、殴りかかった敵の手足を凍てつかせて鈍らせる（被弾時鈍足）。攻撃は水晶の牙で地面ごと氷柱を突き上げる。",
	appearance_en="A huge, gentle woolly mammoth-like beast with frosty white and pale-blue shaggy fur, armor plates of clear ice-crystal on its back and forehead, gigantic curved tusks of transparent crystal, small kind dark eyes, icicles hanging from its fur, a long trunk, cold mist drifting from its breath, wide pillar-like feet. Majestic and protective. Ice blue, frost white, deeper blue shading and a little warm brown in the fur roots.",
	attack=A("melee", "single", "weapon", "近距離（約40px）",
		"頭を大きく振り上げ、水晶の牙を地面へ突き立てると、敵の足元から氷柱が突き上がる。",
		"0〜20f 鼻を上げて頭を振りかぶる／30f 牙が地面に刺さり氷柱命中（ロジック30f）／31〜48f 頭を上げて鼻を鳴らす"),
	skills=[S("glacier_shell", "frost_retaliation", "被弾時（攻撃者を鈍足に）", "debuff", "single", "self",
		"殴られた瞬間に水晶の氷殻が青白く光り、冷気の衝撃が攻撃者へ弾けて足元を凍らせる。",
		"0f 氷殻フラッシュ、6f 冷気が攻撃者に到達")],
	parts=parts(QUAD, ["trunk_1", "trunk_2", "trunk_3", "tusk_front", "tusk_back", "ear", "back_ice_plates", "fur_skirt"]),
	motions=[
		M("idle", 30, "Trunk sways and curls, ears flap slowly, frosty breath puffs at frame 20, icicles glint.", loop=True),
		M("walk", 30, "Slow heavy stomping walk, fur swaying, frost footprints left behind.", loop=True),
		M("attack_tusk_upheave", 48, "Raises the trunk and swings the head back (0-20), drives the crystal tusks into the ground at 30 sending ice spikes up under the enemy, lifts its head and trumpets (31-48).", hit=30),
		M("frost_retaliation", 18, "When struck: the ice shell flashes pale blue (0-4), a cold burst pushes out toward the attacker (6), mammoth snorts."),
		M("hurt", 14, "Rears slightly with a low trumpet, fur ruffles, icicles fall."),
		M("death", 45, "Kneels down slowly, frost spreads over its body until it becomes an ice statue, then the statue crumbles into snow and crystals."),
		M("spawn", 45, "A wall of glacier ice cracks open and the mammoth pushes through it, shaking off snow and trumpeting (0-45)."),
	],
	effects=[
		E("tusk_ice_spikes", 24, "impact", "ground", "ground_target", "attack_tusk_upheave@30", "Cluster of sharp ice-crystal spikes thrusting up from the ground, then shattering into frost."),
		E("frost_retaliation_burst", 14, "impact", "front", "self", "frost_retaliation@0", "Pale-blue cold shockwave bursting from an icy shell with snowflakes."),
		E("slowed_frost_debuff", 24, "linger", "front", "target", "frost_retaliation@6", "Frost crawling up an enemy's legs with small ice crystals and slow-moving cold mist.", loop=True),
		E("frost_footprints", 30, "linger", "ground", "self", "walk@0", "Round icy footprints on the ground that frost over and fade.", loop=True),
		E("spawn_glacier_break", 30, "impact", "front", "self", "spawn@0", "Glacier ice wall cracking and bursting into ice blocks and snow."),
	],
	sfx=["magic_hit_ice", "attack_bash_03", "magic_cast_ice", "unit_hit_02", "unit_die", "golem_spawn_03", "NEW:マンモスの鳴き声（パオォ）"],
))

# ---------------------------------------------------------------- G38
G.append(dict(
	id="G38", archetype="phoenix", size="large",
	palette=["#ff8a3c", "#ffd23c", "#c4471c", "#fff2dc"],
	concept_ja="竜晶石の芯に灯った不滅の火から生まれた不死鳥。炎の翼で急降下して敵を焼き斬る。一度倒れても、灰の中の竜晶核が脈打ち、火柱とともに燃え上がって蘇る（一度復活）。",
	appearance_en="A majestic phoenix bird with plumage of flame orange and gold, feather tips made of faceted orange dragon-crystal, long flowing tail feathers that turn into fire at the ends, a crest of living flame, fierce golden eyes, a faceted glowing crystal core visible in its chest, sharp golden talons. Noble and radiant. Flame orange, gold, burnt orange shading and cream highlights.",
	attack=A("melee", "single", "self", "近距離（約40px）。低空から急降下",
		"高度を上げて翼をたたみ、炎の尾を引いて敵へ急降下、炎をまとった爪で斬り裂いてから再び舞い上がる。",
		"0〜18f 上昇して翼をたたむ／20〜28f 急降下／30f 命中（ロジック30f）／31〜48f 羽ばたいて元の高度へ"),
	skills=[S("phoenix_rebirth", "rebirth", "HPが0になった1回目（復活）", "heal", "self", "ground",
		"death_to_ashes で灰の山になり、灰の中で竜晶核が3回脈打つ。火柱が立ち上がって不死鳥が羽ばたき出て、炎の衝撃輪が広がる。2回目の撃破は death_final。",
		"rebirth 0〜30f 核の脈動、36f 火柱、48f 不死鳥出現、52f 衝撃輪")],
	parts=parts(BIRD, ["flame_crest", "tail_fire_tips"]),
	motions=[
		M("idle_hover", 24, "Hovers just above the lane with slow graceful wing beats, tail feathers flowing like flames, embers falling.", loop=True),
		M("fly", 24, "Flies forward low over the lane, wings sweeping, long tail streaming behind.", loop=True),
		M("attack_flame_dive", 48, "Rises and folds its wings (0-18), dives at the enemy trailing fire (20-28), slashes with flaming talons at 30, beats its wings to climb back (31-48).", hit=30),
		M("hurt", 14, "Feathers ruffle, a burst of embers, it wobbles in the air."),
		M("death_to_ashes", 36, "First defeat: cries out, flames die down, the bird crumples to the ground and turns into a pile of grey ash with a glowing crystal core."),
		M("rebirth", 60, "The core in the ashes pulses three times (0-30), a pillar of fire erupts (36), the phoenix bursts out spreading its wings (48) with a fiery shockwave (52), returns to hover (52-60)."),
		M("death_final", 36, "Second defeat: the flames fade softly, it turns into drifting glowing feathers that rise and vanish."),
		M("spawn", 40, "A burst of flame on the lane opens like a flower and the phoenix rises out of it with a cry (0-40)."),
	],
	effects=[
		E("dive_flame_trail", 12, "main", "back", "self", "attack_flame_dive@20", "Thick streak of fire trailing behind a diving bird."),
		E("dive_impact_flare", 20, "impact", "front", "target", "attack_flame_dive@30", "Fiery claw-slash flare with sparks and a burst of flame."),
		E("ash_pile_ember", 30, "linger", "ground", "self", "death_to_ashes@30", "Pile of grey ash with a glowing orange crystal core pulsing inside.", loop=True),
		E("rebirth_flame_pillar", 30, "main", "front", "self", "rebirth@36", "Tall roaring pillar of orange-gold fire shooting up from the ground."),
		E("rebirth_shockwave", 20, "impact", "ground", "self", "rebirth@52", "Ring of fire expanding outward along the ground with feathers of flame."),
		E("ember_feather_particles", 24, "linger", "back", "self", "idle_hover@0", "Small glowing feathers and embers drifting down.", loop=True),
	],
	sfx=["breath_fire", "magic_hit_fire", "rebirth", "unit_hit_02", "unit_die", "golem_spawn_03", "NEW:不死鳥の鳴き声"],
))

# ---------------------------------------------------------------- G39
G.append(dict(
	id="G39", archetype="beauty_maid", size="medium",
	palette=["#dfe6ff", "#2b2f6b", "#c8b8ff", "#f6e7a8"],
	concept_ja="月の宮殿に仕えるメイド長にして、癒しの賢者。ムーンの歌声とフォレストの献身を受け継いだ合成体。三日月の燭台杖を床に立てると夜空色の月光の結界が広がり、範囲内の仲間を長い時間癒やし続ける（範囲継続回復）。",
	appearance_en="An elegant, gentle head maid, chibi proportions about 2.5 heads tall but with a mature graceful air, long silver hair in an elegant updo with a crescent-moon hairpin, kind violet-silver eyes, a long navy and silver maid dress with a high collar, a layered apron embroidered with moon phases, a short starry capelet, white gloves, holding a tall staff shaped like a crescent-moon candelabra with three small moonstone candles glowing lavender." + BEAUTY_SUFFIX,
	attack=A("heal", "allies", "ground", "中距離（約100px）。範囲（幅約140px）の味方に継続回復",
		"燭台杖を掲げて3本のろうそくに月の火を灯し、杖の石突きで床をトンと打つ。足元から三日月の紋章と夜空色の結界が地面に広がり、範囲内の味方に月光の粒が立ちのぼり続ける。",
		"0〜24f 燭台に火が灯る／30f 床を打つ／36f 結界展開・回復開始（ロジック36f）／37〜60f 一礼して結界を維持"),
	parts=parts(GIRL, ["candelabra_staff", "candle_flame_1", "candle_flame_2", "candle_flame_3", "capelet", "hair_updo"]),
	motions=[
		M("idle", 24, "Refined posture with the candelabra staff at her side, candle flames flicker, capelet stirs, a gentle smile and slow blink.", loop=True),
		M("walk", 24, "Graceful gliding walk, long skirt flowing, candles leaving faint light trails.", loop=True),
		M("heal_moon_sanctum", 60, "Raises the staff and the three candles light one by one (0-24), taps the staff on the ground at 30, a crescent sigil and night-sky field spread at 36, she curtsies and holds the field (37-60).", hit=36),
		M("hurt", 12, "Candles gutter, she steadies the staff with both hands, composed."),
		M("death", 36, "Curtsies one last time, the candles go out one by one, and she dissolves into moonlight petals."),
		M("spawn", 45, "A doorway of moonlight opens on the lane (0-15), she steps out (15-35) and curtsies (35-45)."),
	],
	effects=[
		E("candelabra_light_up", 24, "charge", "front", "weapon", "heal_moon_sanctum@0", "Three small lavender moon flames igniting one by one on a crescent candelabra."),
		E("moon_sanctum_field", 48, "linger", "ground", "ground_target", "heal_moon_sanctum@36", "A wide ellipse on the ground filled with night-sky blue and tiny stars, a glowing crescent sigil in the center, softly rotating.", loop=True),
		E("moonlight_motes", 24, "linger", "front", "ground_target", "heal_moon_sanctum@36", "Soft pale moonlight motes rising slowly from the ground across the field.", loop=True),
		E("regen_ally_glow", 24, "linger", "front", "target", "heal_moon_sanctum@36", "Gentle lavender outline glow around an ally with a small crescent spark above.", loop=True),
		E("spawn_moon_door", 30, "main", "front", "self", "spawn@0", "Arched doorway of moonlight opening, then fading."),
	],
	sfx=["heal_cast", "magic_cast_holy", "unit_hit_01", "unit_die", "golem_spawn_02", "NEW:燭台の澄んだベル"],
))

# ---------------------------------------------------------------- G40
G.append(dict(
	id="G40", archetype="knight", size="large",
	palette=["#ffd23c", "#ffffff", "#d1462f", "#c98a1c"],
	concept_ja="太陽石の盾を掲げる日輪の聖騎士。アダマンの不動とサンの陽光を受け継いだ合成体。盾から放つ日輪の結界で周囲の味方を包み、味方への攻撃に割って入って盾で受け止める（周囲を守る）。",
	appearance_en="A heroic young paladin knight, chibi proportions, golden sun-crest helmet with an open face showing determined orange eyes and short blond hair, white and gold plate armor set with sunstone gems, a flowing red-gold cape, a huge round sunburst shield with a radiant sunstone center, a short broad sword. Brave and warm. Sun gold, white, crimson cape and deep gold shading.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"盾で敵の攻撃をいなしてから短剣のように幅広の剣で突き上げ、陽光の火花を散らす。",
		"0〜12f 盾を前に出して踏み込む／24f 剣で斬り上げ命中（ロジック24f）／25〜40f 盾を構え直す"),
	skills=[S("sun_aegis", "sun_aegis_raise", "出撃時と以後15秒ごと（周囲の味方を守る結界）", "buff", "allies", "self",
		"盾を天に掲げると日輪が輝き、黄金の半球結界が周囲（半径約90px）を包む。結界内の味方が狙われると騎士が割り込んで盾で受ける。",
		"sun_aegis_raise 30f 結界展開／guard_intercept 0f で前方へ滑り込み、8f で受け止めフラッシュ")],
	parts=parts(HUMANOID, ["sun_shield", "broad_sword", "sun_helmet", "cape_1", "cape_2", "cape_3"]),
	motions=[
		M("idle", 24, "Stands tall with the shield on his arm, cape flowing, sunstone glints, determined glance forward.", loop=True),
		M("walk", 24, "Brave march, shield raised, cape billowing behind.", loop=True),
		M("attack_sun_strike", 40, "Advances behind the shield (0-12), swings the sword upward from behind it hitting at 24 with sun sparks, shield back up (25-40).", hit=24),
		M("sun_aegis_raise", 54, "Raises the sunburst shield high over his head (0-24), it blazes and a golden dome expands around allies at 30, plants his feet and holds (30-54)."),
		M("guard_intercept", 20, "Slides forward in front of an ally with the shield up, takes the hit at 8 with a flash, steadies."),
		M("hurt", 12, "Grits teeth, pushed back a step, cape whips."),
		M("death", 40, "Drops to one knee, the sun on the shield dims like a sunset, he bows his head and fades into warm light."),
		M("spawn", 45, "A sunrise glow rises behind the lane (0-20), he leaps in and lands with the shield raised (20-45)."),
	],
	effects=[
		E("sun_strike_flare", 14, "impact", "front", "target", "attack_sun_strike@24", "Golden rising slash flare with sun-ray sparks."),
		E("sun_dome_barrier", 30, "linger", "front", "self", "sun_aegis_raise@30", "Large translucent golden hemisphere dome with radiating sun-ray lines, gently pulsing.", loop=True),
		E("intercept_flash", 12, "impact", "front", "self", "guard_intercept@8", "Bright gold flash on a shield face with light rays and sparks."),
		E("spawn_sunrise", 30, "main", "back", "self", "spawn@0", "Half sun rising behind with warm rays sweeping outward."),
	],
	sfx=["attack_bash_02", "attack_slash_01", "magic_cast_holy", "buff_cast", "unit_hit_02", "unit_die", "golem_spawn_03"],
))

# ---------------------------------------------------------------- G41
G.append(dict(
	id="G41", archetype="mage", size="medium",
	palette=["#9aa6ff", "#1c2350", "#f4e3a1", "#ffffff"],
	concept_ja="星鉄の天体観測儀から生まれた星詠みの魔導師。白い仮面の奥で星の運行を読み、天球儀の杖で夜空に星座陣を描いて、星鉄の隕石を敵陣へ呼び落とす（星落とし）。",
	appearance_en="A mysterious astral mage of indeterminate gender, a deep indigo hooded robe covered in faintly glowing constellation embroidery, a smooth porcelain-white mask with a single star-shaped eye slit, small planets and thin armillary rings orbiting around them, a tall staff topped with an armillary sphere of star-iron, hands in pale gloves, the robe hem dissolving into starry night. Enigmatic and wise. Periwinkle, deep indigo, pale gold and white.",
	attack=A("aoe", "area", "sky", "長めの中距離（約120px）。着弾点の半径約60px",
		"杖を掲げると敵陣の上空に星座の魔法陣が描かれ、そこから星鉄の隕石が尾を引いて斜めに落下。着弾でクレーターと星屑の爆発、しばらく星のかけらが地面で瞬く。",
		"0〜24f 天球儀が回り星座陣を描く／30f 隕石出現／30〜44f 落下／46f 着弾（ロジック46f）／47〜60f 杖を下ろす"),
	parts=parts(HUMANOID, ["mask", "hood", "robe_front", "robe_back", "armillary_staff", "orbit_planet_1", "orbit_planet_2", "orbit_ring"]),
	motions=[
		M("idle", 24, "Floats slightly, planets orbit, the armillary sphere on the staff rotates, robe hem ripples like the night sky.", loop=True),
		M("walk", 24, "Drifts forward with slow, measured steps hidden under the robe, orbiting planets following.", loop=True),
		M("attack_star_fall", 60, "Raises the staff and the armillary spins, drawing a constellation circle in the sky (0-24), points the staff down at the enemy at 30, a meteor falls (30-44) and strikes at 46, lowers the staff (47-60).", hit=46),
		M("hurt", 12, "Orbiting planets scatter wide then return, robe recoils."),
		M("death", 40, "Stardust dissolution in four gradual stages with clearly shrinking silhouette height. Frame 1: she stands at full height, dimming, small cracks of starlight appearing across her body. Frame 2: her upper body begins dissolving into drifting stardust particles, she slumps forward to a clearly lower bowing pose, edges turning translucent. Frame 3: only her lower half remains solid at half height, the torso fully scattered into a cloud of stardust above it. Frame 4: only her empty robe and a few faint star sparks lie flat on the ground, no standing figure at all. Each frame must be visibly shorter and more dissolved than the previous one: full height, bowing, half-dissolved, empty robe. Never jump directly from standing to the robe pile."),
		M("spawn", 45, "Lines of light connect stars in the air into a constellation of a figure (0-30), which fills in to become the mage (30-45)."),
	],
	effects=[
		E("star_sigil_charge", 30, "charge", "sky", "sky_above_target", "attack_star_fall@0", "A circular constellation magic sigil drawn by connecting glowing stars, rotating slowly high above the battlefield (abstract shapes, no letters)."),
		E("meteor_descent", 16, "main", "sky", "sky_above_target", "attack_star_fall@30", "A star-iron meteor with a glowing white-gold head and a long periwinkle tail falling diagonally from the upper right toward the ground.", loop=True),
		E("meteor_impact_crater", 28, "impact", "front", "ground_target", "attack_star_fall@46", "Meteor striking the ground: big star-shaped flash, debris, a shock ring and a glowing crater."),
		E("star_shard_scatter", 30, "linger", "ground", "ground_target", "attack_star_fall@48", "Small glittering star shards scattered on the ground twinkling and fading."),
		E("spawn_constellation", 30, "main", "front", "self", "spawn@0", "Stars appearing and connecting with thin light lines into a humanoid outline."),
	],
	sfx=["magic_cast_star", "magic_hit_star", "unit_hit_01", "unit_die", "golem_spawn_02"],
))
