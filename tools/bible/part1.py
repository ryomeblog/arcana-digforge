# -*- coding: utf-8 -*-
from common import *

G = []

# ---------------------------------------------------------------- G01
G.append(dict(
	id="G01", archetype="golem", size="medium",
	palette=["#b7b2a8", "#8c8579", "#6fae5a", "#ffb347"],
	concept_ja="採掘所の石ころが最初に寄り集まって目覚めた、ずんぐり丸い見習いゴーレム。苔むした平たい石板を盾のように抱えて最前列に立ち、石板ごと体重を乗せて敵を押し潰す。表面の小石が剥がれ落ちて衝撃を逃がすため、受けるダメージが少しだけ減る。",
	appearance_en="A chubby, round little golem made of stacked grey river stones and pebbles, head-boulder fused directly to a barrel body, two small warm amber eyes glowing inside a horizontal crack, a tiny green sprout with two leaves on top of its head, moss patches on shoulders, stubby pebble legs, oversized rounded stone arms. It hugs a flat, mossy, slightly chipped stone slab in front of its body like a shield. Grey stone with warm brown crevices, friendly and sturdy.",
	attack=A("melee", "single", "weapon", "密着（約30px）。最前列の1体",
		"石板を頭上まで持ち上げ、前傾して正面の敵へ叩きつける「石板プレス」。命中で小石と土ぼこりが扇状に散る。",
		"0〜14f 石板を持ち上げ溜め（体が後ろに反る）／15〜21f 前へ倒れ込む／22f 叩きつけ命中・画面揺れ小／23〜36f 反動で起き上がる"),
	skills=[S("stone_skin", "guard_chip", "被弾のたび（常時発動の軽減）", "buff", "self", "self",
		"被弾の瞬間、体表の小石が数個はじけ飛んで衝撃を逃がす（被ダメージ10%軽減の可視化）。",
		"被弾の0f で小石が弾け、4f で淡い琥珀色の閃きが体表を走る")],
	parts=parts(CHUNKY, ["stone_slab_shield", "head_sprout", "moss_tuft_shoulder", "pebble_loose_1", "pebble_loose_2"]),
	motions=[
		M("idle", 24, "Slow heavy breathing: body squashes 2px and rises, the sprout on its head sways, loose pebbles on the shoulder bob, eyes blink once at frame 18. Slab held in front.", loop=True),
		M("walk", 24, "Heavy, cute waddle: body rocks left-right, stubby legs alternate, slab bobs in front; small dust puffs at each footfall (frames 6 and 18).", loop=True),
		M("attack_slab_press", 36, "Lifts the stone slab above its head while leaning back (0-14), tips forward with its whole body weight (15-21), slams the slab flat onto the enemy at frame 22 with a squash, then pushes itself back upright (23-36).", hit=22),
		M("guard_chip", 12, "Damage-reduction reaction: braces behind the slab, two or three pebbles pop off its body at frame 0-3, a faint amber glint runs across the stone skin; barely moves back."),
		M("hurt", 12, "Knocked back 4px, eyes squeeze shut into happy-sad arcs, sprout droops, slab wobbles, recovers."),
		M("death", 30, "Cracks spread across the body (0-10), the slab drops flat (12), the body crumbles into a neat pile of pebbles (14-24); the little sprout is the last to fall and lies on top of the pile, eyes fade out (25-30)."),
		M("spawn", 24, "Pebbles roll in from the right and clatter together into the body (0-14), the head-boulder plops on top (16), eyes light up amber and the sprout pops out (20-24)."),
	],
	effects=[
		E("slab_press_dust", 20, "impact", "front", "target", "attack_slab_press@22", "Fan of grey dust and small brown pebbles bursting outward and downward from where the slab hits, with a short white impact star."),
		E("stone_chip_guard", 12, "impact", "front", "self", "guard_chip@0", "Three or four small grey pebbles flying off the golem's body in little arcs, plus a thin amber shimmer line sweeping across a stone surface."),
		E("footstep_puff", 12, "linger", "ground", "self", "walk@6,walk@18", "Tiny round brown dust puff at a foot, dissipating."),
		E("rubble_collapse_dust", 24, "linger", "ground", "self", "death@12", "Low cloud of grey-brown dust rolling outward from a collapsing pebble pile, small pebbles bouncing."),
		E("spawn_pebble_gather", 18, "charge", "ground", "self", "spawn@0", "Swirl of small pebbles and dust gathering toward a center point, ending in a soft amber sparkle."),
	],
	sfx=["attack_bash", "attack_bash_01", "unit_hit_01", "magic_hit_earth", "golem_spawn_01", "unit_die"],
))

# ---------------------------------------------------------------- G02
G.append(dict(
	id="G02", archetype="golem", size="small",
	palette=["#d0794a", "#9a4f2c", "#4fa58f", "#ffd48a"],
	concept_ja="銅鉱石を叩き延ばして組み上げられた、やんちゃな拳闘士ゴーレム。銅のナックルで「ワン・ツー」と軽く打ち込み、3撃目に全身をひねって赤熱させた銅拳のアッパーを叩き込む（1.5倍）。手首の銅輪が1撃ごとに光り、3つ揃うと必殺の合図。",
	appearance_en="A compact, bouncy boxer golem built from hammered copper plates with visible round rivets and small teal-green patina spots at the joints. Round copper head with a short antenna rod topped by a tiny spark bulb, a slot-like grin and bright determined eyes, three copper rings around each wrist, huge round mallet-like copper fists, short sturdy legs in a boxing stance. Warm copper orange with darker copper shading and teal patina accents.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"左ジャブ→右ストレート→体をひねって赤熱した銅拳のアッパー、の3段。手首の銅輪が1撃ごとに1つ点灯し、3撃目で全点灯して拳が赤く灼ける。3撃目のみ大きな衝撃波と火花。",
		"jab_a: 12f命中／jab_b: 12f命中／uppercut: 0〜18f 体をひねって溜め（拳が赤熱）、26f 命中＋衝撃輪、27〜42f 振り抜き後の着地"),
	parts=parts(CHUNKY, ["antenna_rod", "antenna_spark", "wrist_rings_front", "wrist_rings_back", "rivet_glint"]),
	motions=[
		M("idle", 24, "Boxer bounce: hops lightly in place on alternating feet, fists up guarding its face, antenna spark flickers.", loop=True),
		M("walk", 24, "Bouncy jog forward with fists up, shoulders rolling like a boxer entering the ring.", loop=True),
		M("attack_jab_a", 30, "Quick jab with the front fist: wind-up 0-8, extend 10, hit 12, retract 13-30; one wrist ring lights up.", hit=12),
		M("attack_jab_b", 30, "Straight punch with the back fist, torso twists, hit at 12; second wrist ring lights up.", hit=12),
		M("attack_uppercut", 42, "Combo finisher: crouches and twists far back (0-18) while the fist glows red-hot and all three rings blaze, explodes upward with a rising uppercut hitting at 26, small hop in the air, lands 34-42.", hit=26),
		M("hurt", 12, "Head snaps back, antenna wobbles, stumbles one step, puts guard back up."),
		M("death", 30, "Spins once dizzily, rivets pop out one by one, collapses into a heap of copper plates with the antenna bulb blinking out last."),
	],
	effects=[
		E("combo_ring_glow", 12, "charge", "front", "weapon", "attack_jab_a@12,attack_jab_b@12", "A small glowing copper-orange ring lighting up around a wrist with a tiny spark pop."),
		E("punch_spark_small", 12, "impact", "front", "target", "attack_jab_a@12,attack_jab_b@12", "Small orange-white impact star with three short spark lines."),
		E("uppercut_heat_charge", 18, "charge", "front", "weapon", "attack_uppercut@0", "Copper fist heating up: red-orange glow intensifying, heat shimmer and tiny rising embers around the fist."),
		E("uppercut_impact_burst", 24, "impact", "front", "target", "attack_uppercut@26", "Big upward copper-orange starburst with a vertical shock ring, scattered sparks and a short upward speed streak."),
	],
	sfx=["attack_punch_01", "attack_punch_02", "attack_punch_03", "unit_hit_02", "unit_die"],
))

# ---------------------------------------------------------------- G03
G.append(dict(
	id="G03", archetype="golem_mage", size="medium",
	palette=["#3b3b3b", "#1f1f1f", "#ff7a2f", "#ffd27a"],
	concept_ja="石炭の塊が燃えさしの熱で目覚めた、炉のようなゴーレム。肩に担いだ燻る大石炭岩を前方へ転がし、敵の足元で弾けさせて周囲ごと焼く（小範囲攻撃）。投げたあとは背中の煙突から新しい石炭が膨らんで次の岩になる。",
	appearance_en="A squat, stocky coal golem with a faceted matte-black body like chunks of coal, glowing ember-orange cracks running across it, a small chimney vent on its back puffing grey smoke, ember-slit eyes. It carries on its shoulders, held up by both hands behind its head, a huge round coal boulder almost as big as its own body, the boulder's cracks glowing orange. Short sturdy legs bent under the weight. Black coal with ember-orange glow and ash-grey smoke.",
	attack=A("aoe", "area", "projectile", "中距離（約120px）。転がる岩が最前列の敵に当たって半径約45pxで炸裂",
		"担いだ石炭岩を地面に下ろして両手で押し出し、岩が火の粉を引きながら地面を転がる。敵に当たると石炭の破片と火の粉が飛び散る小爆発になり、周囲の敵にもダメージ。",
		"0〜18f しゃがんで岩を肩から下ろす／20f 岩が接地／24f 両手で押し出し＝転がる岩（投射物）発生／30f 着弾想定（ロジック上の命中、距離により数f前後）／31〜36f 空手で踏ん張る／36〜48f 背中の煙突から新しい石炭が膨らみ、肩に担ぎ直す"),
	parts=parts(CHUNKY, ["coal_boulder_carried", "back_chimney", "smoke_puff", "ember_cracks_glow"]),
	motions=[
		M("idle_carry", 24, "Holds the glowing coal boulder over its shoulders; knees flex under the weight, the boulder's ember cracks pulse brighter and dimmer, chimney puffs a smoke ring at frame 16.", loop=True),
		M("walk_carry", 24, "Heavy trudging steps with the boulder wobbling on its shoulders, a smoke puff from the chimney on each step, ember sparks dropping.", loop=True),
		M("attack_rollrock", 48, "Crouches and swings the boulder down from the shoulders to the ground in front (0-20), braces and shoves it with both palms at frame 24 (the boulder detaches and becomes the projectile), stays in the pushing pose until 36, then a new coal lump swells out of the back chimney and grows into a boulder which it heaves back onto its shoulders (36-48).", hit=30),
		M("hurt", 12, "Jolts, the carried boulder bounces and drops a shower of embers, eyes squint."),
		M("death", 30, "The boulder rolls off behind it, ember cracks flicker and go dark one by one, the body cools to dull grey and collapses into a pile of ash and coal chunks with a last thin smoke curl."),
	],
	effects=[
		E("rolling_coal_boulder", 24, "main", "ground", "projectile", "attack_rollrock@24", "A big round black coal boulder rolling forward along the ground (rotation drawn across frames), glowing orange cracks, leaving a trail of small embers and black soot dust behind it.", loop=True),
		E("boulder_burst_aoe", 30, "impact", "front", "target", "attack_rollrock@30", "The coal boulder shattering in a small explosion: black coal shards flying in all directions, an orange fire burst with ember sparks, a ground-level shock ring about 90px wide."),
		E("ember_scatter_linger", 30, "linger", "ground", "ground_target", "attack_rollrock@32", "Small glowing embers scattered on the ground flickering and fading to grey ash."),
		E("boulder_regrow", 12, "charge", "back", "self", "attack_rollrock@36", "A coal lump bulging out of a chimney vent and swelling, with puffs of smoke and orange glow."),
	],
	sfx=["magic_hit_fire", "magic_hit_earth", "attack_magic", "unit_hit_03", "unit_die", "NEW:石炭岩が地面を転がるゴロゴロ音（0.3秒ループ）"],
))

# ---------------------------------------------------------------- G04
G.append(dict(
	id="G04", archetype="golem_knight", size="medium",
	palette=["#8a6f62", "#4c4f57", "#9fe8ff", "#c98b5a"],
	concept_ja="鉄鉱石を鍛えて生まれた重装の守護ゴーレム。胸に巻いた鉄鎖の先を光の鎖として近くの仲間へ伸ばし、仲間が受けた衝撃の一部を自分の体へ引き受ける。攻撃は扉のような鉄の大盾での体当たり。",
	appearance_en="A boxy, broad-shouldered iron golem made of riveted dark iron plates with smith hammer marks and rusty brown edges, a helm-shaped head with a single glowing pale-cyan visor slit, a heavy chain wrapped diagonally around its torso ending in a small anchor hook at its hip, and a huge iron tower shield shaped like a reinforced door with a forged ring emblem (no letters). Thick legs, sturdy and protective. Rusty iron brown and gunmetal grey with cyan eye glow.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"鉄扉の大盾を正面に構えて一歩踏み込み、盾ごと体当たりして敵を弾く「鉄扉バッシュ」。",
		"0〜12f 盾を引いて溜め／14〜19f 踏み込み／20f 命中・小ノックバック／21〜36f 盾を構え直す"),
	skills=[S("iron_bond", "guard_link", "出撃時と以後12秒ごと（範囲内の味方に鎖を張り直す）", "buff", "allies", "self",
		"胸の鎖が光の鎖となって背後と前方の味方（半径約80px）へ伸びてつながる。つながった味方が被弾すると鎖を伝って火花がアイアンへ流れ、アイアンが身震いして一部を肩代わりする。",
		"guard_link 14f で鎖発射、22f で接続完了。absorb_hit は味方被弾の0f で鎖が光り、6f でアイアン本体に火花到達")],
	parts=parts(CHUNKY, ["tower_shield", "chest_chain", "anchor_hook", "visor_glow", "shoulder_plate_front", "shoulder_plate_back"]),
	motions=[
		M("idle", 24, "Stands planted behind its door shield, a thin steam puff from the shoulder seams at frame 12, visor glow pulses, chain sways slightly.", loop=True),
		M("walk", 24, "Slow stomping march with the shield held forward, chain clinks and swings, heavy bob on each step.", loop=True),
		M("attack_shield_bash", 36, "Pulls the shield back to its chest (0-12), lunges one step forward (14-19) and rams the shield into the enemy at 20, then resets the guard.", hit=20),
		M("guard_link", 30, "Unhooks the anchor chain from its chest and swings it overhead; at frame 14 the chain turns into glowing links of light that shoot out to nearby allies, connects at 22, settles back into guard."),
		M("absorb_hit", 16, "When a linked ally is hit: the chain on its chest flashes, a spark arrives at frame 6, the iron golem shudders and digs its feet in, then steadies."),
		M("hurt", 12, "Shield rattles, slides back 3px, visor flickers."),
		M("death", 30, "Visor light gutters, it topples forward onto its own shield with a heavy crash, chain goes slack and links fall to the ground."),
	],
	effects=[
		E("shield_bash_impact", 18, "impact", "front", "target", "attack_shield_bash@20", "Flat rectangular metallic shock flash with grey-orange sparks spraying outward and a short dust kick."),
		E("guardian_chain_link", 24, "main", "back", "self", "guard_link@14", "Ethereal pale-cyan chain made of glowing iron links stretching from the golem's chest to an ally, gently swaying; drawn as tileable links.", loop=True),
		E("chain_absorb_pulse", 12, "impact", "back", "self", "absorb_hit@0", "A bright spark of light traveling along a glowing chain toward the viewer's right, ending in a small cyan flash."),
		E("iron_ground_shudder", 12, "linger", "ground", "self", "absorb_hit@6", "Short dust skid lines under the golem's feet showing it bracing."),
	],
	sfx=["attack_bash_01", "attack_bash_02", "buff_cast", "unit_hit_02", "unit_die", "NEW:鉄鎖がジャラッと張る金属音"],
))

# ---------------------------------------------------------------- G05
G.append(dict(
	id="G05", archetype="golem", size="small",
	palette=["#b9c0c6", "#7d868e", "#ffd36a", "#8fe0a6"],
	concept_ja="錫鉱石で作られた小さな整備士ゴーレム。注ぎ口の長い錫の油差しを抱えて戦場を見回し、いちばん傷の深い仲間へ金色の修理オイルを一滴、放物線で飛ばしてひび割れを塞ぐ。",
	appearance_en="A small, round, tinker-like tin golem with a slightly dented tin-bucket head wearing a tiny funnel as a hat, big round goggle-like eyes with friendly sparkles, a little wrench tucked into a belt strap, short arms hugging a long-spouted tin oil can, short legs with bolt-shaped knees. Shiny silver-grey tin with honey-gold oil droplets and soft green highlights.",
	attack=A("heal", "ally", "projectile", "中距離（約100px）。HP割合が最も低い味方1体",
		"油差しを標的の味方へ向け、胴をぎゅっと押して金色の修理オイルの雫を放物線で飛ばす。当たった仲間のひびが金と緑のきらめきで塞がり、小さな十字のきらめきが立ちのぼる。",
		"0〜10f 標的の頭上に小さなレンチ形の光（選定表示）／12〜20f 油差しを構えて押す／22f 雫が発射（ロジック上の回復はこの時点）／22〜32f 雫が放物線を描いて着弾／33〜36f 満足げにうなずく"),
	parts=parts(CHUNKY, ["oil_can", "oil_can_spout", "funnel_hat", "belt_wrench", "goggle_eyes"]),
	motions=[
		M("idle", 24, "Sways side to side, polishes the oil can with its sleeve-like hand, funnel hat bounces, blinks.", loop=True),
		M("walk", 24, "Toddling quick steps, oil can sloshing (a tiny drop bounces off the spout at frame 12).", loop=True),
		M("heal_oilshot", 36, "Spots the injured ally (head turns, 0-10), aims the long spout, squeezes the can's body at 20, a golden droplet launches at 22 in a high arc, nods happily 33-36.", hit=22),
		M("hurt", 12, "Funnel hat flies up and lands back on, eyes go wide, hugs the can tight."),
		M("death", 24, "Tips over backward, the oil can rolls away spilling a small golden puddle, eyes become spirals then fade."),
	],
	effects=[
		E("patient_marker", 10, "charge", "front", "target", "heal_oilshot@0", "Small golden wrench-shaped sparkle with a soft green glow bobbing above an ally's head."),
		E("repair_droplet", 12, "main", "front", "projectile", "heal_oilshot@22", "A glossy honey-gold oil droplet flying in an arc with a short sparkle trail.", loop=True),
		E("repair_splash_heal", 20, "impact", "front", "target", "heal_oilshot@32", "Golden splash on an ally, cracks sealing with lines of gold, mint-green plus-shaped sparkles rising upward."),
	],
	sfx=["attack_heal", "unit_hit_01", "unit_die", "NEW:油差しの「キュッ・ポトン」"],
))

# ---------------------------------------------------------------- G06
G.append(dict(
	id="G06", archetype="golem_assassin", size="small",
	palette=["#e4e8ec", "#9aa3b5", "#a77bff", "#ffffff"],
	concept_ja="銀鉱石を細く研ぎ上げた、身軽な影走りのゴーレム。腕の先が三日月形の銀刃になっている。戦闘最初の一撃は低い姿勢から銀光の残像を引く突進斬りで、通常の2倍のダメージを与える。",
	appearance_en="A slender, lightweight silver golem in a low predator crouch, polished mirror-like silver plates with bright highlights, a long fluttering scarf made of fine silver chain mail, forearms ending in crescent-moon-shaped silver blades, a sleek pointed visor head with a single glowing violet eye. Agile and sharp silhouette. Bright silver with cool blue-grey shading and violet glow.",
	attack=A("melee", "single", "weapon", "短射程（約25px）。初撃のみ約60px手前から突進",
		"初撃：刃に光が走り、銀の残像を3つ残して一気に間合いを詰め、X字に斬り抜ける（2倍）。以降は三日月刃の素早い横薙ぎ。",
		"first_dash: 0〜16f 低く沈む溜め（刃に光点）／18〜23f 残像を残して突進／24f 命中＋X字閃光／25〜40f 斬り抜けた先で振り返る。通常 slash: 14f 命中"),
	parts=parts(CHUNKY, ["crescent_blade_front", "crescent_blade_back", "chain_scarf_1", "chain_scarf_2", "chain_scarf_3", "visor_eye_glow"]),
	motions=[
		M("idle", 24, "Low crouch, weight shifting, chain scarf flowing behind in an invisible breeze, violet eye flickers.", loop=True),
		M("walk", 24, "Fast low sneaking run (assassin speed), body leaning forward, scarf streaming straight back.", loop=True),
		M("attack_first_dash", 40, "First strike only: sinks very low while a star glint runs along both blades (0-16), dashes forward leaving three silver afterimages (18-23), crosses both blades in an X slash through the target at 24, skids and turns (25-40).", hit=24),
		M("attack_slash", 30, "Quick horizontal crescent slash with the front blade, hits at 14, returns to crouch.", hit=14),
		M("hurt", 12, "Recoils backward in a flip-like hop, lands in crouch."),
		M("death", 24, "Blades crack, body freezes mid-step, shatters into glittering silver shards that scatter and fade."),
	],
	effects=[
		E("first_strike_ready_glint", 16, "charge", "front", "weapon", "idle@0", "Tiny four-point star glint sliding along a crescent blade, repeating while the first strike is still available.", loop=True),
		E("dash_afterimage", 10, "main", "back", "self", "attack_first_dash@18", "Three translucent silver-violet silhouettes of the golem fading in sequence behind it."),
		E("first_strike_flash_x", 20, "impact", "front", "target", "attack_first_dash@24", "Large bright silver X-shaped double crescent slash with violet edges and white sparkles, slightly larger than the target."),
		E("crescent_slash_arc", 12, "impact", "front", "weapon", "attack_slash@14", "Single thin silver crescent arc swept horizontally."),
	],
	sfx=["attack_slash_01", "attack_slash_03", "unit_hit_03", "unit_die", "NEW:銀刃の「シャキン」（初撃予兆）"],
))

# ---------------------------------------------------------------- G07
G.append(dict(
	id="G07", archetype="golem", size="medium",
	palette=["#f2c94c", "#c98a1c", "#fff1b0", "#7a4a12"],
	concept_ja="金鉱石から生まれた陽気な鼓手ゴーレム。お腹がまるごと金の太鼓になっていて、ドンドンと刻むリズムが周囲の仲間の攻撃テンポを速める（攻撃速度10%増）。攻撃は撥で太鼓を打った音の輪を敵へ飛ばす。",
	appearance_en="A chubby, cheerful gold golem whose round belly is a big golden war drum with a pale stone drumhead and gold rope lacing, two drumsticks tipped with gold nuggets, a little crown-like cluster of gold nuggets on its head, closed-eye beaming smile, short strong legs in a marching stance. Glittering gold with deep amber shading and sparkle highlights.",
	attack=A("projectile", "single", "weapon", "中距離（約80px）",
		"両方の撥で腹太鼓を「ドドン」と打ち、金色の音の輪（同心円の衝撃波）を前方へ飛ばして最前列の敵を打つ。",
		"0〜12f 撥を振り上げる／16f・20f 2連打／20f 音の輪が発射／26f 着弾（ロジック命中20f）／27〜36f 撥を回してポーズ"),
	skills=[S("golden_rhythm", "buff_drumroll", "出撃時と以後10秒ごと（周囲の攻撃速度+10%）", "buff", "allies", "self",
		"高速のドラムロールを叩き、足元から金色の輪が3重に広がる（半径約80px）。範囲内の味方の足元に金のリボンがくるくる回り、軽い金色の速度線が出る。",
		"buff_drumroll 8〜40f 連打、16/28/40f に輪が1つずつ広がる")],
	parts=parts(CHUNKY, ["belly_drum", "drumstick_front", "drumstick_back", "nugget_crown"]),
	motions=[
		M("idle", 24, "Taps the belly drum lightly in rhythm, nodding its head, nugget crown glints at frame 12.", loop=True),
		M("walk", 24, "Proud marching-band strut, knees high, drumsticks swinging, a soft tap on the drum each step.", loop=True),
		M("attack_drum_shot", 36, "Raises both sticks high (0-12), strikes the drum twice at 16 and 20 releasing a golden sound ring at 20, twirls the sticks and poses (27-36).", hit=20),
		M("buff_drumroll", 48, "Rapid drumroll with blurred sticks (8-40), whole body vibrating happily, ends with a big double hit and a raised-stick pose."),
		M("hurt", 12, "Drum makes a dull wobble, golem staggers, crown tilts."),
		M("death", 30, "The drumhead tears with a pop, sticks drop, the golem sits down heavily and gold nuggets scatter from its crown, then it dims."),
	],
	effects=[
		E("sound_ring_projectile", 12, "main", "front", "projectile", "attack_drum_shot@20", "Two or three concentric golden ring arcs (like sound waves) flying horizontally, with small sparkles.", loop=True),
		E("sound_ring_hit", 14, "impact", "front", "target", "attack_drum_shot@26", "Golden ring bursting on contact into a starburst with wobbly vibration lines."),
		E("haste_aura_pulse", 24, "main", "ground", "self", "buff_drumroll@16,buff_drumroll@28,buff_drumroll@40", "Flat golden ring expanding outward along the ground (ellipse in perspective), with tiny musical-note-shaped sparkles (no letters)."),
		E("haste_ally_ribbon", 24, "linger", "ground", "target", "buff_drumroll@40", "Thin golden ribbon spiraling around an ally's feet with short gold speed lines, subtle and looping.", loop=True),
	],
	sfx=["buff_cast", "attack_melee_02", "unit_hit_01", "unit_die", "NEW:金の腹太鼓「ドン・ドドン」", "NEW:ドラムロール（1.2秒）"],
))

# ---------------------------------------------------------------- G08
G.append(dict(
	id="G08", archetype="golem", size="medium",
	palette=["#2a2238", "#6a4f9a", "#ff4a3a", "#c9b8ff"],
	concept_ja="火山のガラス、黒曜石が冷え固まって生まれた戦士ゴーレム。全身が鋭い黒曜の棘に覆われ、殴られると棘が赤く閃いて即座に刃の腕で斬り返す。内側には今もかすかに溶岩の脈が流れている。",
	appearance_en="A hulking, angular warrior golem of glossy black-violet obsidian volcanic glass with sharp reflective facets, jagged glass spikes along the shoulders and spine, one forearm ending in a natural obsidian blade, faint magma-red veins glowing deep inside the glass, small fierce red eyes. Heavy but sharp silhouette. Black-violet with lilac glass highlights and magma red glow.",
	attack=A("melee", "single", "weapon", "密着（約30px）",
		"黒曜の刃腕を大きく振りかぶって斜めに叩き斬る。命中でガラス片が飛び散る。被弾時は棘が赤く光り、間髪入れずに裏拳気味の斬り返し（反撃）。",
		"glass_cleave: 0〜12f 振りかぶり／20f 命中／21〜36f 残心。counter_slash: 被弾0f で棘が赤く閃く→10f 反撃命中→11〜30f 戻り"),
	skills=[S("glass_counter", "counter_slash", "被弾時（反撃）", "melee", "single", "weapon",
		"棘が一斉に赤く閃いた直後、刃腕で攻撃者を素早く斬り返す。赤紫の鋭い弧。",
		"0〜6f 棘フラッシュ／10f 命中")],
	parts=parts(CHUNKY, ["obsidian_blade_arm", "shoulder_spikes", "back_spikes", "magma_vein_glow"]),
	motions=[
		M("idle", 24, "Shoulders rise and fall, the inner magma veins pulse slowly, glass facets glint as light slides across them.", loop=True),
		M("walk", 24, "Heavy deliberate stride, blade arm low and ready, spikes catching highlights.", loop=True),
		M("attack_glass_cleave", 36, "Raises the obsidian blade arm high behind its head (0-12), brings it down diagonally hitting at 20, follow-through low (21-36).", hit=20),
		M("counter_slash", 30, "Reflex counter: spikes flash red (0-6), whips the blade arm in a fast backhand slash hitting at 10, settles.", hit=10),
		M("hurt", 12, "Recoils slightly, spikes flare red for a moment (counter cue)."),
		M("death", 30, "A crack runs down the center, magma veins flash then go out, the body shatters into a heap of black glass shards with a final glint."),
	],
	effects=[
		E("glass_cleave_arc", 14, "main", "front", "weapon", "attack_glass_cleave@18", "Wide diagonal slash arc of black-violet glass edged with lilac light."),
		E("glass_shatter_hit", 18, "impact", "front", "target", "attack_glass_cleave@20", "Burst of sharp black glass shards and lilac sparkles flying from the hit point."),
		E("counter_spike_flash", 8, "charge", "front", "self", "counter_slash@0", "All shoulder and back spikes flashing bright magma red with a sharp glint."),
		E("counter_slash_arc", 12, "impact", "front", "weapon", "counter_slash@10", "Fast thin red-violet crescent slash with a bright core line."),
	],
	sfx=["attack_slash_02", "attack_slash_03", "unit_hit_02", "unit_die", "NEW:黒曜石がキィンと鳴るガラス音（反撃予兆）"],
))

# ---------------------------------------------------------------- G09
G.append(dict(
	id="G09", archetype="golem_mage", size="medium",
	palette=["#bfe9ff", "#6fb8e0", "#ffffff", "#3f7fb5"],
	concept_ja="澄んだ水晶の結晶が寄り集まってできた魔導ゴーレム。掲げた手の上に浮かぶ水晶核から冷たい結晶片を降らせ、着弾点に霜の結晶陣を広げて範囲内の敵の足を鈍らせる。",
	appearance_en="An elegant crystal golem with clusters of transparent pale-blue quartz prisms forming its shoulders and a crown, a smooth frosted-glass body core with tiny inner sparkles, slender arms, one hand raised with a faceted crystal orb floating above the palm, calm glowing eyes. Pale icy blue, deeper blue shading and white highlights.",
	attack=A("aoe", "area", "projectile", "中距離（約120px）。着弾点の半径約50px",
		"手の上の水晶核が強く光り、3本の結晶片が弧を描いて敵の周りに突き刺さる。着弾点に六角形の霜の結晶陣が広がり、範囲内の敵の足元が凍って鈍足になる。",
		"0〜20f 水晶核が回転しながら光を溜める／24f 結晶片3本発射／30f 着弾＋霜の陣（ロジック命中30f）／31〜45f 手を下ろして余韻"),
	parts=parts(CHUNKY, ["crystal_crown", "shoulder_crystals_front", "shoulder_crystals_back", "floating_orb"]),
	motions=[
		M("idle", 24, "The crystal orb slowly orbits above its raised palm, prisms twinkle in sequence, soft chime-like bob.", loop=True),
		M("walk", 24, "Gliding, careful steps with the orb trailing above its hand, crystals catching light.", loop=True),
		M("attack_crystal_rain", 45, "Lifts the orb high, it spins and gathers icy light (0-20), flicks the hand forward at 24 releasing three crystal shards in an arc, shards land at 30, lowers hand gracefully (31-45).", hit=30),
		M("hurt", 12, "Crystals ring and shudder, a few chips fall, orb dips."),
		M("death", 30, "Hairline cracks spread, crystal shoulders fall off one by one, body breaks apart into sparkling crystal fragments, orb drops and fades."),
	],
	effects=[
		E("crystal_orb_charge", 20, "charge", "front", "weapon", "attack_crystal_rain@0", "Faceted crystal orb spinning with pale-blue light gathering into it, small snowflake sparkles drawn inward."),
		E("crystal_shard_volley", 8, "main", "front", "projectile", "attack_crystal_rain@24", "Three pointed pale-blue crystal shards flying in a downward arc with frosty trails."),
		E("shard_impact_burst", 16, "impact", "front", "ground_target", "attack_crystal_rain@30", "Crystal shards stabbing into the ground with an icy burst, frost puffs and small ice chips."),
		E("frost_slow_field", 48, "linger", "ground", "ground_target", "attack_crystal_rain@30", "A flat hexagonal frost-crystal pattern spreading on the ground (ellipse), pale-blue mist creeping over it, slowly fading.", loop=True),
		E("frost_feet_debuff", 24, "linger", "front", "target", "attack_crystal_rain@30", "Thin ice crust and tiny ice crystals clinging around an enemy's feet, small frost sparkles.", loop=True),
	],
	sfx=["magic_cast_ice", "magic_hit_ice", "unit_hit_01", "unit_die"],
))

# ---------------------------------------------------------------- G10
G.append(dict(
	id="G10", archetype="golem_mage", size="medium",
	palette=["#e0445a", "#8a1f33", "#ff9a3c", "#5a3a24"],
	concept_ja="紅玉の奥に炎を宿した、ランタンのような魔導ゴーレム。胸の紅玉炉から火の玉を撃ち出し、命中した敵にまとわりつく紅い炎がしばらく燃え続ける（継続炎ダメージ）。",
	appearance_en="A ruby golem whose torso is a lantern-like cage of dark bronze bands framing a large faceted glowing ruby furnace-heart in its chest, chunky ruby crystal shoulders, a small candle-like flame flickering atop its rounded head, warm red glowing eyes, sturdy bronze-banded legs. Deep ruby red and crimson, warm orange flame light, dark bronze frame.",
	attack=A("projectile", "single", "self", "中距離（約120px）",
		"胸の紅玉炉が明るく脈打ち、胸から紅い火の玉を撃ち出す。命中で小さな炎がはじけ、そのまま敵の体に紅い炎がまとわりついて数秒燃え続ける。",
		"0〜20f 炉が脈打ち熱を溜める（体が後ろに反る）／26f 火の玉発射（ロジック命中26f）／32f 着弾／33〜40f 煙を吐いて戻る"),
	parts=parts(CHUNKY, ["chest_ruby_furnace", "furnace_cage_bands", "head_candle_flame", "ruby_shoulder_front", "ruby_shoulder_back"]),
	motions=[
		M("idle", 24, "The ruby heart pulses warmly, the head flame flickers and leans, small embers rise.", loop=True),
		M("walk", 24, "Steady walk with the lantern body swaying gently, chest glow bobbing.", loop=True),
		M("attack_ruby_fireball", 40, "Leans back while the chest furnace pulses brighter three times (0-20), thrusts the chest forward firing a ruby fireball at 26, exhales a small smoke puff from the head flame (33-40).", hit=26),
		M("hurt", 12, "Head flame gutters sideways, chest glow flickers, steps back."),
		M("death", 30, "The head flame shrinks and goes out with a smoke wisp, the ruby heart cracks and dims, body slumps and cools to grey."),
	],
	effects=[
		E("furnace_charge", 20, "charge", "front", "self", "attack_ruby_fireball@0", "Glowing ruby heart pulsing brighter with heat shimmer and ember sparks drawn in."),
		E("ruby_fireball", 12, "main", "front", "projectile", "attack_ruby_fireball@26", "Round ruby-red fireball with a faceted gem core and a flickering orange flame tail.", loop=True),
		E("fireball_impact_small", 16, "impact", "front", "target", "attack_ruby_fireball@32", "Small round fire burst in red and orange with ember sparks."),
		E("burning_debuff", 24, "linger", "front", "target", "attack_ruby_fireball@32", "Small ruby-red flames licking up an enemy's body with rising embers, looping for the burn duration.", loop=True),
	],
	sfx=["magic_cast_fire", "magic_hit_fire", "unit_hit_03", "unit_die", "NEW:燃焼継続の「パチパチ」ループ"],
))
