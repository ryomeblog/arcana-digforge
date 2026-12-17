# ゴーレム・デザインバイブル（全50体）

> 機械可読版: `data/golem_designs.json`（本書と同内容。画像生成プロンプト・パーツ分割・モーション/演出のフレーム同期を含む）。名前・役割・レアリティ・固有能力・入手方法は `data/golems.json` のとおりで変更していない。

## 世界観（一文）

**モグラが掘り出した鉱石は自陣の鍛造炉で「魂の火」を灯され、その鉱石が秘めていた記憶の姿で目覚める——ありふれた石は素朴なゴーレムに、伝説の鉱石ほど剣士・アイドル・竜・魔王といった物語の存在になる。** だから全員の体や武器のどこかに必ず素材鉱石（`ore`）の結晶・金属・光が残っており、倒れると鉱石の欠片・砂・光に還る。

## レアリティ帯の方針

|レア|方針|この帯の顔ぶれ|
|---|---|---|
|N|素朴な鉱石のゴーレム。素材感と愛嬌、ずんぐりした2〜2.5頭身。演出は小さく分かりやすく。|ストーン、コッパー、コール、アイアン、ティン、シルバー、ゴールド、オブシディアン、クリスタル、ルビー|
|R|洗練された鉱石の戦士・魔導ゴーレム。装飾・発光・浮遊パーツが加わり、演出に「溜め→本体→着弾→残留」が揃い始める。|サファイア、エメラルド、マナ、ミスリル、ハイミスリル、スピリット、アダマン、オリハルコン、ヒヒイロ、クォーツ|
|SR|人型・魔物が登場。剣士、メイド/アイドル、獣、小悪魔、生きた鎧、機巧人形。登場演出（spawn）を全員に付与。|ブロンズ、フロスト、サンド、マグマ、ムーン、スチール、サンダー、ブラッド、プリズム、フォレスト|
|SSR|ドラゴン・悪魔・伝説級剣士・トップアイドル。空・地面・背景レイヤーを使う大型演出、ブレス・隕石・復活など。|サン、スター、ヴォイド、ドラゴン、セレスティアル、グレイシャー、フェニックス、ルナセージ、ソーラーガード、アストラル|
|UR|神話級。竜帝・魔王・熾天使アイドル・剣聖・巨神・機神。画面の空色を変える、戦場を覆うなど一段上の演出と60f以上の登場演出。|ジェネシス、エクリプス、タイタン、クロノス、アビス、セラフィム、ラグナロク、ネビュラ、エターナル、オメガ|

美少女キャラクター（メイド・アイドル）は全年齢向け：露出・性的表現なし（ロングスカートや重ね履き、ハイカラー）。かっこよさ・可愛さ・所作で魅せる。モンスターにはしない。

## アーキタイプ分布

|アーキタイプ|体数|N|R|SR|SSR|UR|該当|
|---|---:|---:|---:|---:|---:|---:|---|
|素体ゴーレム（`golem`）|7|5|2||||G01 ストーン、G02 コッパー、G05 ティン、G07 ゴールド、G08 オブシディアン、G18 オリハルコン、G21 クォーツ|
|魔導ゴーレム（`golem_mage`）|7|3|4||||G03 コール、G09 クリスタル、G10 ルビー、G11 サファイア、G13 マナ、G16 スピリット、G19 ヒヒイロ|
|騎士ゴーレム（`golem_knight`）|4|1|3||||G04 アイアン、G12 エメラルド、G14 ミスリル、G17 アダマン|
|刃ゴーレム（`golem_assassin`）|2|1|1||||G06 シルバー、G15 ハイミスリル|
|巨神ゴーレム（`golem_titan`）|1|||||1|G43 タイタン|
|美少女・メイド（`beauty_maid`）|4|||2|1|1|G23 フロスト、G36 フォレスト、G39 ルナセージ、G44 クロノス|
|美少女・アイドル（`beauty_idol`）|4|||2|1|1|G26 ムーン、G27 サン、G35 プリズム、G46 セラフィム|
|剣士（`swordsman`）|4|||2|1|1|G22 ブロンズ、G28 スター、G34 ブラッド、G42 エクリプス|
|ドラゴン（`dragon`）|3||||1|2|G20 ジェネシス、G30 ドラゴン、G48 ネビュラ|
|神鳥（`phoenix`）|1||||1||G38 フェニックス|
|悪魔（`demon`）|4|||1|1|2|G25 マグマ、G29 ヴォイド、G45 アビス、G47 ラグナロク|
|天使（`angel`）|1||||1||G31 セレスティアル|
|騎士（`knight`）|2|||1|1||G32 スチール、G40 ソーラーガード|
|獣（`beast`）|3|||1|1|1|G24 サンド、G37 グレイシャー、G49 エターナル|
|魔導師（`mage`）|1||||1||G41 アストラル|
|機神・機巧（`machine`）|2|||1||1|G33 サンダー、G50 オメガ|

大分類：ゴーレム系 21体 ／ 美少女 8体 ／ 剣士 4体 ／ 悪魔 4体 ／ ドラゴン 3体 ／ 獣 3体 ／ 騎士 2体 ／ 機神・機巧 2体 ／ 天使 1体 ／ 神鳥 1体 ／ 魔導師 1体

### 役割 × レアリティ × アーキタイプ

|役割|N|R|SR|SSR|UR|
|---|---|---|---|---|---|
|タンク|ストーン（素体ゴーレム）<br>アイアン（騎士ゴーレム）|アダマン（騎士ゴーレム）|サンド（獣）<br>スチール（騎士）|セレスティアル（天使）<br>グレイシャー（獣）<br>ソーラーガード（騎士）|タイタン（巨神ゴーレム）<br>エターナル（獣）|
|戦士|コッパー（素体ゴーレム）<br>オブシディアン（素体ゴーレム）|ミスリル（騎士ゴーレム）<br>オリハルコン（素体ゴーレム）|ブロンズ（剣士）<br>ブラッド（剣士）|ドラゴン（ドラゴン）<br>フェニックス（神鳥）|ラグナロク（悪魔）|
|メイジ|コール（魔導ゴーレム）<br>クリスタル（魔導ゴーレム）<br>ルビー（魔導ゴーレム）|マナ（魔導ゴーレム）<br>ヒヒイロ（魔導ゴーレム）|フロスト（美少女・メイド）<br>マグマ（悪魔）<br>サンダー（機神・機巧）|ヴォイド（悪魔）<br>アストラル（魔導師）|アビス（悪魔）<br>ネビュラ（ドラゴン）|
|ヒーラー|ティン（素体ゴーレム）|サファイア（魔導ゴーレム）<br>スピリット（魔導ゴーレム）|ムーン（美少女・アイドル）<br>フォレスト（美少女・メイド）|ルナセージ（美少女・メイド）|セラフィム（美少女・アイドル）|
|アサシン|シルバー（刃ゴーレム）|ハイミスリル（刃ゴーレム）||スター（剣士）|エクリプス（剣士）|
|支援|ゴールド（素体ゴーレム）|エメラルド（騎士ゴーレム）<br>クォーツ（素体ゴーレム）|プリズム（美少女・アイドル）|サン（美少女・アイドル）|クロノス（美少女・メイド）|
|万能|||||ジェネシス（ドラゴン）<br>オメガ（機神・機巧）|

## 集計

- モーション総数：**321**（総フレーム 10240f、30fps 換算で約 341 秒分）
- 演出（VFX）総数：**240**
- 効果音：既存IDを流用、新規作成が必要な音 **47** 件（`NEW:` で記載）

|レア|モーション|演出|
|---|---:|---:|
|N|59|41|
|R|55|38|
|SR|64|42|
|SSR|72|55|
|UR|71|64|

## 制作上の約束事

- **向き**：プレイヤーユニットは全員「左向き」（敵陣は左端、自陣は右端）。ブレス・隕石は画面右上→左下へ斜めに落ちる。
- **フレーム**：30fps。`hit_frame` はロジック上の命中・回復・付与タイミング（GameClock の攻撃判定と合わせる）。複数段は `hit_frames`。投射物は距離で見た目の着弾が数f前後してよい。
- **最低ライン**：idle 24f+、walk/fly 24f+、hurt 12f+、death 24f+、攻撃・技 30f+（重い技 45〜90f）。SR 以上は全員 spawn（登場）を持つ。
- **パーツ**：カットアウト（関節単位のパーツ分割）。`front`＝カメラ手前側、`back`＝奥側。美少女は髪・スカート・エプロンを揺れもの用に分割。
- **演出の段階** `phase`：`charge`（溜め・魔法陣・構え）→`main`（飛翔体・斬撃・ブレス・ビーム）→`impact`（着弾・被ダメ）→`linger`（燃える地面・凍結・毒溜まり等の残留／状態異常のループ）。
- **レイヤー** `layer`：`back`（キャラの後ろ）／`front`（キャラの前）／`ground`（地面に貼り付く楕円）／`sky`（戦場上空、ユニットより手前・UIより奥）。
- **アンカー** `anchor`：`self`／`weapon`（武器・手の位置）／`projectile`（飛翔体に追従）／`target`（対象ユニット）／`ground_target`（対象の足元地面）／`sky_above_target`（対象の上空）。
- **同期** `sync`：`モーションID@フレーム`。`on_xxx@0` はイベント起点（バリア破壊・凍結解除など）。
- **画像生成**：`appearance_en` は画風指示（`tools/assets/style.md`）込みでそのまま渡せる。演出の `description_en` には共通で「手描き2DアニメVFX、透過背景、文字なし」を付けて生成する。

---

## G01 ストーン — N・タンク・素体ゴーレム

- 固有能力：**被ダメージ10%軽減** ／ 入手：ガチャ ／ 素材鉱石：O01 石ころ ／ サイズ：medium ／ パレット：`#b7b2a8` `#8c8579` `#6fae5a` `#ffb347`

採掘所の石ころが最初に寄り集まって目覚めた、ずんぐり丸い見習いゴーレム。苔むした平たい石板を盾のように抱えて最前列に立ち、石板ごと体重を乗せて敵を押し潰す。表面の小石が剥がれ落ちて衝撃を逃がすため、受けるダメージが少しだけ減る。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px）。最前列の1体）

- 石板を頭上まで持ち上げ、前傾して正面の敵へ叩きつける「石板プレス」。命中で小石と土ぼこりが扇状に散る。
- タイミング：0〜14f 石板を持ち上げ溜め（体が後ろに反る）／15〜21f 前へ倒れ込む／22f 叩きつけ命中・画面揺れ小／23〜36f 反動で起き上がる
- 能力演出 `guard_chip`（被弾のたび（常時発動の軽減））：被弾の瞬間、体表の小石が数個はじけ飛んで衝撃を逃がす（被ダメージ10%軽減の可視化）。 — 被弾の0f で小石が弾け、4f で淡い琥珀色の閃きが体表を走る

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Slow heavy breathing: body squashes 2px and rises, the sprout on its head sways, loose pebbles on the shoulder bob, eyes blink once at frame 18. Slab held in front.|
|`walk`|24|○||Heavy, cute waddle: body rocks left-right, stubby legs alternate, slab bobs in front; small dust puffs at each footfall (frames 6 and 18).|
|`attack_slab_press`|36||22|Lifts the stone slab above its head while leaning back (0-14), tips forward with its whole body weight (15-21), slams the slab flat onto the enemy at frame 22 with a squash, then pushes itself back upright (23-36).|
|`guard_chip`|12|||Damage-reduction reaction: braces behind the slab, two or three pebbles pop off its body at frame 0-3, a faint amber glint runs across the stone skin; barely moves back.|
|`hurt`|12|||Knocked back 4px, eyes squeeze shut into happy-sad arcs, sprout droops, slab wobbles, recovers.|
|`death`|30|||Cracks spread across the body (0-10), the slab drops flat (12), the body crumbles into a neat pile of pebbles (14-24); the little sprout is the last to fall and lies on top of the pile, eyes fade out (25-30).|
|`spawn`|24|||Pebbles roll in from the right and clatter together into the body (0-14), the head-boulder plops on top (16), eyes light up amber and the sprout pops out (20-24).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`slab_press_dust`|impact|20|front|target|attack_slab_press@22|Fan of grey dust and small brown pebbles bursting outward and downward from where the slab hits, with a short white impact star.|
|`stone_chip_guard`|impact|12|front|self|guard_chip@0|Three or four small grey pebbles flying off the golem's body in little arcs, plus a thin amber shimmer line sweeping across a stone surface.|
|`footstep_puff`|linger|12|ground|self|walk@6,walk@18|Tiny round brown dust puff at a foot, dissipating.|
|`rubble_collapse_dust`|linger|24|ground|self|death@12|Low cloud of grey-brown dust rolling outward from a collapsing pebble pile, small pebbles bouncing.|
|`spawn_pebble_gather`|charge|18|ground|self|spawn@0|Swirl of small pebbles and dust gathering toward a center point, ending in a soft amber sparkle.|

**効果音**：`attack_bash`、`attack_bash_01`、`unit_hit_01`、`magic_hit_earth`、`golem_spawn_01`、`unit_die`

## G02 コッパー — N・戦士・素体ゴーレム

- 固有能力：**3撃目が1.5倍** ／ 入手：ガチャ ／ 素材鉱石：O04 銅鉱石 ／ サイズ：small ／ パレット：`#d0794a` `#9a4f2c` `#4fa58f` `#ffd48a`

銅鉱石を叩き延ばして組み上げられた、やんちゃな拳闘士ゴーレム。銅のナックルで「ワン・ツー」と軽く打ち込み、3撃目に全身をひねって赤熱させた銅拳のアッパーを叩き込む（1.5倍）。手首の銅輪が1撃ごとに光り、3つ揃うと必殺の合図。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 左ジャブ→右ストレート→体をひねって赤熱した銅拳のアッパー、の3段。手首の銅輪が1撃ごとに1つ点灯し、3撃目で全点灯して拳が赤く灼ける。3撃目のみ大きな衝撃波と火花。
- タイミング：jab_a: 12f命中／jab_b: 12f命中／uppercut: 0〜18f 体をひねって溜め（拳が赤熱）、26f 命中＋衝撃輪、27〜42f 振り抜き後の着地

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Boxer bounce: hops lightly in place on alternating feet, fists up guarding its face, antenna spark flickers.|
|`walk`|24|○||Bouncy jog forward with fists up, shoulders rolling like a boxer entering the ring.|
|`attack_jab_a`|30||12|Quick jab with the front fist: wind-up 0-8, extend 10, hit 12, retract 13-30; one wrist ring lights up.|
|`attack_jab_b`|30||12|Straight punch with the back fist, torso twists, hit at 12; second wrist ring lights up.|
|`attack_uppercut`|42||26|Combo finisher: crouches and twists far back (0-18) while the fist glows red-hot and all three rings blaze, explodes upward with a rising uppercut hitting at 26, small hop in the air, lands 34-42.|
|`hurt`|12|||Head snaps back, antenna wobbles, stumbles one step, puts guard back up.|
|`death`|30|||Spins once dizzily, rivets pop out one by one, collapses into a heap of copper plates with the antenna bulb blinking out last.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`combo_ring_glow`|charge|12|front|weapon|attack_jab_a@12,attack_jab_b@12|A small glowing copper-orange ring lighting up around a wrist with a tiny spark pop.|
|`punch_spark_small`|impact|12|front|target|attack_jab_a@12,attack_jab_b@12|Small orange-white impact star with three short spark lines.|
|`uppercut_heat_charge`|charge|18|front|weapon|attack_uppercut@0|Copper fist heating up: red-orange glow intensifying, heat shimmer and tiny rising embers around the fist.|
|`uppercut_impact_burst`|impact|24|front|target|attack_uppercut@26|Big upward copper-orange starburst with a vertical shock ring, scattered sparks and a short upward speed streak.|

**効果音**：`attack_punch_01`、`attack_punch_02`、`attack_punch_03`、`unit_hit_02`、`unit_die`

## G03 コール — N・メイジ・魔導ゴーレム

- 固有能力：**小範囲攻撃** ／ 入手：ガチャ ／ 素材鉱石：O03 石炭 ／ サイズ：medium ／ パレット：`#3b3b3b` `#1f1f1f` `#ff7a2f` `#ffd27a`

石炭の塊が燃えさしの熱で目覚めた、炉のようなゴーレム。肩に担いだ燻る大石炭岩を前方へ転がし、敵の足元で弾けさせて周囲ごと焼く（小範囲攻撃）。投げたあとは背中の煙突から新しい石炭が膨らんで次の岩になる。

**攻撃の流れ**（aoe／area／発生:projectile／中距離（約120px）。転がる岩が最前列の敵に当たって半径約45pxで炸裂）

- 担いだ石炭岩を地面に下ろして両手で押し出し、岩が火の粉を引きながら地面を転がる。敵に当たると石炭の破片と火の粉が飛び散る小爆発になり、周囲の敵にもダメージ。
- タイミング：0〜18f しゃがんで岩を肩から下ろす／20f 岩が接地／24f 両手で押し出し＝転がる岩（投射物）発生／30f 着弾想定（ロジック上の命中、距離により数f前後）／31〜36f 空手で踏ん張る／36〜48f 背中の煙突から新しい石炭が膨らみ、肩に担ぎ直す

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle_carry`|24|○||Holds the glowing coal boulder over its shoulders; knees flex under the weight, the boulder's ember cracks pulse brighter and dimmer, chimney puffs a smoke ring at frame 16.|
|`walk_carry`|24|○||Heavy trudging steps with the boulder wobbling on its shoulders, a smoke puff from the chimney on each step, ember sparks dropping.|
|`attack_rollrock`|48||30|Crouches and swings the boulder down from the shoulders to the ground in front (0-20), braces and shoves it with both palms at frame 24 (the boulder detaches and becomes the projectile), stays in the pushing pose until 36, then a new coal lump swells out of the back chimney and grows into a boulder which it heaves back onto its shoulders (36-48).|
|`hurt`|12|||Jolts, the carried boulder bounces and drops a shower of embers, eyes squint.|
|`death`|30|||The boulder rolls off behind it, ember cracks flicker and go dark one by one, the body cools to dull grey and collapses into a pile of ash and coal chunks with a last thin smoke curl.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`rolling_coal_boulder`|main（ループ）|24|ground|projectile|attack_rollrock@24|A big round black coal boulder rolling forward along the ground (rotation drawn across frames), glowing orange cracks, leaving a trail of small embers and black soot dust behind it.|
|`boulder_burst_aoe`|impact|30|front|target|attack_rollrock@30|The coal boulder shattering in a small explosion: black coal shards flying in all directions, an orange fire burst with ember sparks, a ground-level shock ring about 90px wide.|
|`ember_scatter_linger`|linger|30|ground|ground_target|attack_rollrock@32|Small glowing embers scattered on the ground flickering and fading to grey ash.|
|`boulder_regrow`|charge|12|back|self|attack_rollrock@36|A coal lump bulging out of a chimney vent and swelling, with puffs of smoke and orange glow.|

**効果音**：`magic_hit_fire`、`magic_hit_earth`、`attack_magic`、`unit_hit_03`、`unit_die`、新規:石炭岩が地面を転がるゴロゴロ音（0.3秒ループ）

## G04 アイアン — N・タンク・騎士ゴーレム

- 固有能力：**味方の被弾を一部肩代わり** ／ 入手：ガチャ ／ 素材鉱石：O06 鉄鉱石 ／ サイズ：medium ／ パレット：`#8a6f62` `#4c4f57` `#9fe8ff` `#c98b5a`

鉄鉱石を鍛えて生まれた重装の守護ゴーレム。胸に巻いた鉄鎖の先を光の鎖として近くの仲間へ伸ばし、仲間が受けた衝撃の一部を自分の体へ引き受ける。攻撃は扉のような鉄の大盾での体当たり。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 鉄扉の大盾を正面に構えて一歩踏み込み、盾ごと体当たりして敵を弾く「鉄扉バッシュ」。
- タイミング：0〜12f 盾を引いて溜め／14〜19f 踏み込み／20f 命中・小ノックバック／21〜36f 盾を構え直す
- 能力演出 `guard_link`（出撃時と以後12秒ごと（範囲内の味方に鎖を張り直す））：胸の鎖が光の鎖となって背後と前方の味方（半径約80px）へ伸びてつながる。つながった味方が被弾すると鎖を伝って火花がアイアンへ流れ、アイアンが身震いして一部を肩代わりする。 — guard_link 14f で鎖発射、22f で接続完了。absorb_hit は味方被弾の0f で鎖が光り、6f でアイアン本体に火花到達

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Stands planted behind its door shield, a thin steam puff from the shoulder seams at frame 12, visor glow pulses, chain sways slightly.|
|`walk`|24|○||Slow stomping march with the shield held forward, chain clinks and swings, heavy bob on each step.|
|`attack_shield_bash`|36||20|Pulls the shield back to its chest (0-12), lunges one step forward (14-19) and rams the shield into the enemy at 20, then resets the guard.|
|`guard_link`|30|||Unhooks the anchor chain from its chest and swings it overhead; at frame 14 the chain turns into glowing links of light that shoot out to nearby allies, connects at 22, settles back into guard.|
|`absorb_hit`|16|||When a linked ally is hit: the chain on its chest flashes, a spark arrives at frame 6, the iron golem shudders and digs its feet in, then steadies.|
|`hurt`|12|||Shield rattles, slides back 3px, visor flickers.|
|`death`|30|||Visor light gutters, it topples forward onto its own shield with a heavy crash, chain goes slack and links fall to the ground.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`shield_bash_impact`|impact|18|front|target|attack_shield_bash@20|Flat rectangular metallic shock flash with grey-orange sparks spraying outward and a short dust kick.|
|`guardian_chain_link`|main（ループ）|24|back|self|guard_link@14|Ethereal pale-cyan chain made of glowing iron links stretching from the golem's chest to an ally, gently swaying; drawn as tileable links.|
|`chain_absorb_pulse`|impact|12|back|self|absorb_hit@0|A bright spark of light traveling along a glowing chain toward the viewer's right, ending in a small cyan flash.|
|`iron_ground_shudder`|linger|12|ground|self|absorb_hit@6|Short dust skid lines under the golem's feet showing it bracing.|

**効果音**：`attack_bash_01`、`attack_bash_02`、`buff_cast`、`unit_hit_02`、`unit_die`、新規:鉄鎖がジャラッと張る金属音

## G05 ティン — N・ヒーラー・素体ゴーレム

- 固有能力：**最もHP割合の低い味方を回復** ／ 入手：ガチャ ／ 素材鉱石：O05 錫鉱石 ／ サイズ：small ／ パレット：`#b9c0c6` `#7d868e` `#ffd36a` `#8fe0a6`

錫鉱石で作られた小さな整備士ゴーレム。注ぎ口の長い錫の油差しを抱えて戦場を見回し、いちばん傷の深い仲間へ金色の修理オイルを一滴、放物線で飛ばしてひび割れを塞ぐ。

**攻撃の流れ**（heal／ally／発生:projectile／中距離（約100px）。HP割合が最も低い味方1体）

- 油差しを標的の味方へ向け、胴をぎゅっと押して金色の修理オイルの雫を放物線で飛ばす。当たった仲間のひびが金と緑のきらめきで塞がり、小さな十字のきらめきが立ちのぼる。
- タイミング：0〜10f 標的の頭上に小さなレンチ形の光（選定表示）／12〜20f 油差しを構えて押す／22f 雫が発射（ロジック上の回復はこの時点）／22〜32f 雫が放物線を描いて着弾／33〜36f 満足げにうなずく

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Sways side to side, polishes the oil can with its sleeve-like hand, funnel hat bounces, blinks.|
|`walk`|24|○||Toddling quick steps, oil can sloshing (a tiny drop bounces off the spout at frame 12).|
|`heal_oilshot`|36||22|Spots the injured ally (head turns, 0-10), aims the long spout, squeezes the can's body at 20, a golden droplet launches at 22 in a high arc, nods happily 33-36.|
|`hurt`|12|||Funnel hat flies up and lands back on, eyes go wide, hugs the can tight.|
|`death`|24|||Tips over backward, the oil can rolls away spilling a small golden puddle, eyes become spirals then fade.|

**演出（3）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`patient_marker`|charge|10|front|target|heal_oilshot@0|Small golden wrench-shaped sparkle with a soft green glow bobbing above an ally's head.|
|`repair_droplet`|main（ループ）|12|front|projectile|heal_oilshot@22|A glossy honey-gold oil droplet flying in an arc with a short sparkle trail.|
|`repair_splash_heal`|impact|20|front|target|heal_oilshot@32|Golden splash on an ally, cracks sealing with lines of gold, mint-green plus-shaped sparkles rising upward.|

**効果音**：`attack_heal`、`unit_hit_01`、`unit_die`、新規:油差しの「キュッ・ポトン」

## G06 シルバー — N・アサシン・刃ゴーレム

- 固有能力：**初撃2倍** ／ 入手：ガチャ ／ 素材鉱石：O07 銀鉱石 ／ サイズ：small ／ パレット：`#e4e8ec` `#9aa3b5` `#a77bff` `#ffffff`

銀鉱石を細く研ぎ上げた、身軽な影走りのゴーレム。腕の先が三日月形の銀刃になっている。戦闘最初の一撃は低い姿勢から銀光の残像を引く突進斬りで、通常の2倍のダメージを与える。

**攻撃の流れ**（melee／single／発生:weapon／短射程（約25px）。初撃のみ約60px手前から突進）

- 初撃：刃に光が走り、銀の残像を3つ残して一気に間合いを詰め、X字に斬り抜ける（2倍）。以降は三日月刃の素早い横薙ぎ。
- タイミング：first_dash: 0〜16f 低く沈む溜め（刃に光点）／18〜23f 残像を残して突進／24f 命中＋X字閃光／25〜40f 斬り抜けた先で振り返る。通常 slash: 14f 命中

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Low crouch, weight shifting, chain scarf flowing behind in an invisible breeze, violet eye flickers.|
|`walk`|24|○||Fast low sneaking run (assassin speed), body leaning forward, scarf streaming straight back.|
|`attack_first_dash`|40||24|First strike only: sinks very low while a star glint runs along both blades (0-16), dashes forward leaving three silver afterimages (18-23), crosses both blades in an X slash through the target at 24, skids and turns (25-40).|
|`attack_slash`|30||14|Quick horizontal crescent slash with the front blade, hits at 14, returns to crouch.|
|`hurt`|12|||Recoils backward in a flip-like hop, lands in crouch.|
|`death`|24|||Blades crack, body freezes mid-step, shatters into glittering silver shards that scatter and fade.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`first_strike_ready_glint`|charge（ループ）|16|front|weapon|idle@0|Tiny four-point star glint sliding along a crescent blade, repeating while the first strike is still available.|
|`dash_afterimage`|main|10|back|self|attack_first_dash@18|Three translucent silver-violet silhouettes of the golem fading in sequence behind it.|
|`first_strike_flash_x`|impact|20|front|target|attack_first_dash@24|Large bright silver X-shaped double crescent slash with violet edges and white sparkles, slightly larger than the target.|
|`crescent_slash_arc`|impact|12|front|weapon|attack_slash@14|Single thin silver crescent arc swept horizontally.|

**効果音**：`attack_slash_01`、`attack_slash_03`、`unit_hit_03`、`unit_die`、新規:銀刃の「シャキン」（初撃予兆）

## G07 ゴールド — N・支援・素体ゴーレム

- 固有能力：**周囲の攻撃速度10%増** ／ 入手：ガチャ ／ 素材鉱石：O08 金鉱石 ／ サイズ：medium ／ パレット：`#f2c94c` `#c98a1c` `#fff1b0` `#7a4a12`

金鉱石から生まれた陽気な鼓手ゴーレム。お腹がまるごと金の太鼓になっていて、ドンドンと刻むリズムが周囲の仲間の攻撃テンポを速める（攻撃速度10%増）。攻撃は撥で太鼓を打った音の輪を敵へ飛ばす。

**攻撃の流れ**（projectile／single／発生:weapon／中距離（約80px））

- 両方の撥で腹太鼓を「ドドン」と打ち、金色の音の輪（同心円の衝撃波）を前方へ飛ばして最前列の敵を打つ。
- タイミング：0〜12f 撥を振り上げる／16f・20f 2連打／20f 音の輪が発射／26f 着弾（ロジック命中20f）／27〜36f 撥を回してポーズ
- 能力演出 `buff_drumroll`（出撃時と以後10秒ごと（周囲の攻撃速度+10%））：高速のドラムロールを叩き、足元から金色の輪が3重に広がる（半径約80px）。範囲内の味方の足元に金のリボンがくるくる回り、軽い金色の速度線が出る。 — buff_drumroll 8〜40f 連打、16/28/40f に輪が1つずつ広がる

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Taps the belly drum lightly in rhythm, nodding its head, nugget crown glints at frame 12.|
|`walk`|24|○||Proud marching-band strut, knees high, drumsticks swinging, a soft tap on the drum each step.|
|`attack_drum_shot`|36||20|Raises both sticks high (0-12), strikes the drum twice at 16 and 20 releasing a golden sound ring at 20, twirls the sticks and poses (27-36).|
|`buff_drumroll`|48|||Rapid drumroll with blurred sticks (8-40), whole body vibrating happily, ends with a big double hit and a raised-stick pose.|
|`hurt`|12|||Drum makes a dull wobble, golem staggers, crown tilts.|
|`death`|30|||The drumhead tears with a pop, sticks drop, the golem sits down heavily and gold nuggets scatter from its crown, then it dims.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`sound_ring_projectile`|main（ループ）|12|front|projectile|attack_drum_shot@20|Two or three concentric golden ring arcs (like sound waves) flying horizontally, with small sparkles.|
|`sound_ring_hit`|impact|14|front|target|attack_drum_shot@26|Golden ring bursting on contact into a starburst with wobbly vibration lines.|
|`haste_aura_pulse`|main|24|ground|self|buff_drumroll@16,buff_drumroll@28,buff_drumroll@40|Flat golden ring expanding outward along the ground (ellipse in perspective), with tiny musical-note-shaped sparkles (no letters).|
|`haste_ally_ribbon`|linger（ループ）|24|ground|target|buff_drumroll@40|Thin golden ribbon spiraling around an ally's feet with short gold speed lines, subtle and looping.|

**効果音**：`buff_cast`、`attack_melee_02`、`unit_hit_01`、`unit_die`、新規:金の腹太鼓「ドン・ドドン」、新規:ドラムロール（1.2秒）

## G08 オブシディアン — N・戦士・素体ゴーレム

- 固有能力：**被弾時に反撃** ／ 入手：ガチャ ／ 素材鉱石：O09 黒曜石 ／ サイズ：medium ／ パレット：`#2a2238` `#6a4f9a` `#ff4a3a` `#c9b8ff`

火山のガラス、黒曜石が冷え固まって生まれた戦士ゴーレム。全身が鋭い黒曜の棘に覆われ、殴られると棘が赤く閃いて即座に刃の腕で斬り返す。内側には今もかすかに溶岩の脈が流れている。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 黒曜の刃腕を大きく振りかぶって斜めに叩き斬る。命中でガラス片が飛び散る。被弾時は棘が赤く光り、間髪入れずに裏拳気味の斬り返し（反撃）。
- タイミング：glass_cleave: 0〜12f 振りかぶり／20f 命中／21〜36f 残心。counter_slash: 被弾0f で棘が赤く閃く→10f 反撃命中→11〜30f 戻り
- 能力演出 `counter_slash`（被弾時（反撃））：棘が一斉に赤く閃いた直後、刃腕で攻撃者を素早く斬り返す。赤紫の鋭い弧。 — 0〜6f 棘フラッシュ／10f 命中

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Shoulders rise and fall, the inner magma veins pulse slowly, glass facets glint as light slides across them.|
|`walk`|24|○||Heavy deliberate stride, blade arm low and ready, spikes catching highlights.|
|`attack_glass_cleave`|36||20|Raises the obsidian blade arm high behind its head (0-12), brings it down diagonally hitting at 20, follow-through low (21-36).|
|`counter_slash`|30||10|Reflex counter: spikes flash red (0-6), whips the blade arm in a fast backhand slash hitting at 10, settles.|
|`hurt`|12|||Recoils slightly, spikes flare red for a moment (counter cue).|
|`death`|30|||A crack runs down the center, magma veins flash then go out, the body shatters into a heap of black glass shards with a final glint.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`glass_cleave_arc`|main|14|front|weapon|attack_glass_cleave@18|Wide diagonal slash arc of black-violet glass edged with lilac light.|
|`glass_shatter_hit`|impact|18|front|target|attack_glass_cleave@20|Burst of sharp black glass shards and lilac sparkles flying from the hit point.|
|`counter_spike_flash`|charge|8|front|self|counter_slash@0|All shoulder and back spikes flashing bright magma red with a sharp glint.|
|`counter_slash_arc`|impact|12|front|weapon|counter_slash@10|Fast thin red-violet crescent slash with a bright core line.|

**効果音**：`attack_slash_02`、`attack_slash_03`、`unit_hit_02`、`unit_die`、新規:黒曜石がキィンと鳴るガラス音（反撃予兆）

## G09 クリスタル — N・メイジ・魔導ゴーレム

- 固有能力：**範囲鈍足** ／ 入手：ガチャ ／ 素材鉱石：O10 水晶 ／ サイズ：medium ／ パレット：`#bfe9ff` `#6fb8e0` `#ffffff` `#3f7fb5`

澄んだ水晶の結晶が寄り集まってできた魔導ゴーレム。掲げた手の上に浮かぶ水晶核から冷たい結晶片を降らせ、着弾点に霜の結晶陣を広げて範囲内の敵の足を鈍らせる。

**攻撃の流れ**（aoe／area／発生:projectile／中距離（約120px）。着弾点の半径約50px）

- 手の上の水晶核が強く光り、3本の結晶片が弧を描いて敵の周りに突き刺さる。着弾点に六角形の霜の結晶陣が広がり、範囲内の敵の足元が凍って鈍足になる。
- タイミング：0〜20f 水晶核が回転しながら光を溜める／24f 結晶片3本発射／30f 着弾＋霜の陣（ロジック命中30f）／31〜45f 手を下ろして余韻

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||The crystal orb slowly orbits above its raised palm, prisms twinkle in sequence, soft chime-like bob.|
|`walk`|24|○||Gliding, careful steps with the orb trailing above its hand, crystals catching light.|
|`attack_crystal_rain`|45||30|Lifts the orb high, it spins and gathers icy light (0-20), flicks the hand forward at 24 releasing three crystal shards in an arc, shards land at 30, lowers hand gracefully (31-45).|
|`hurt`|12|||Crystals ring and shudder, a few chips fall, orb dips.|
|`death`|30|||Hairline cracks spread, crystal shoulders fall off one by one, body breaks apart into sparkling crystal fragments, orb drops and fades.|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`crystal_orb_charge`|charge|32|front|weapon|attack_crystal_rain@0|Faceted crystal orb spinning with pale-blue light gathering into it, small snowflake sparkles drawn inward.|
|`crystal_shard_volley`|main|8|front|projectile|attack_crystal_rain@24|Three pointed pale-blue crystal shards flying in a downward arc with frosty trails.|
|`shard_impact_burst`|impact|16|front|ground_target|attack_crystal_rain@30|Crystal shards stabbing into the ground with an icy burst, frost puffs and small ice chips.|
|`frost_slow_field`|linger（ループ）|48|ground|ground_target|attack_crystal_rain@30|A flat hexagonal frost-crystal pattern spreading on the ground (ellipse), pale-blue mist creeping over it, slowly fading.|
|`frost_feet_debuff`|linger（ループ）|24|front|target|attack_crystal_rain@30|Thin ice crust and tiny ice crystals clinging around an enemy's feet, small frost sparkles.|

**効果音**：`magic_cast_ice`、`magic_hit_ice`、`unit_hit_01`、`unit_die`

## G10 ルビー — N・メイジ・魔導ゴーレム

- 固有能力：**継続炎ダメージ** ／ 入手：ガチャ ／ 素材鉱石：O11 紅玉 ／ サイズ：medium ／ パレット：`#e0445a` `#8a1f33` `#ff9a3c` `#5a3a24`

紅玉の奥に炎を宿した、ランタンのような魔導ゴーレム。胸の紅玉炉から火の玉を撃ち出し、命中した敵にまとわりつく紅い炎がしばらく燃え続ける（継続炎ダメージ）。

**攻撃の流れ**（projectile／single／発生:self／中距離（約120px））

- 胸の紅玉炉が明るく脈打ち、胸から紅い火の玉を撃ち出す。命中で小さな炎がはじけ、そのまま敵の体に紅い炎がまとわりついて数秒燃え続ける。
- タイミング：0〜20f 炉が脈打ち熱を溜める（体が後ろに反る）／26f 火の玉発射（ロジック命中26f）／32f 着弾／33〜40f 煙を吐いて戻る

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||The ruby heart pulses warmly, the head flame flickers and leans, small embers rise.|
|`walk`|24|○||Steady walk with the lantern body swaying gently, chest glow bobbing.|
|`attack_ruby_fireball`|40||26|Leans back while the chest furnace pulses brighter three times (0-20), thrusts the chest forward firing a ruby fireball at 26, exhales a small smoke puff from the head flame (33-40).|
|`hurt`|12|||Head flame gutters sideways, chest glow flickers, steps back.|
|`death`|30|||The head flame shrinks and goes out with a smoke wisp, the ruby heart cracks and dims, body slumps and cools to grey.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`furnace_charge`|charge|20|front|self|attack_ruby_fireball@0|Glowing ruby heart pulsing brighter with heat shimmer and ember sparks drawn in.|
|`ruby_fireball`|main（ループ）|12|front|projectile|attack_ruby_fireball@26|Round ruby-red fireball with a faceted gem core and a flickering orange flame tail.|
|`fireball_impact_small`|impact|16|front|target|attack_ruby_fireball@32|Small round fire burst in red and orange with ember sparks.|
|`burning_debuff`|linger（ループ）|24|front|target|attack_ruby_fireball@32|Small ruby-red flames licking up an enemy's body with rising embers, looping for the burn duration.|

**効果音**：`magic_cast_fire`、`magic_hit_fire`、`unit_hit_03`、`unit_die`、新規:燃焼継続の「パチパチ」ループ

## G11 サファイア — R・ヒーラー・魔導ゴーレム

- 固有能力：**範囲回復** ／ 入手：ガチャ ／ 素材鉱石：O12 蒼玉 ／ サイズ：medium ／ パレット：`#3d6fe0` `#9cc3ff` `#1d3a8a` `#ffffff`

蒼玉の泉に宿る水の精が形を得た、祈る巫女像のような魔導ゴーレム。肩の蒼玉の水瓶を傾けると味方の頭上に小さな雨雲が生まれ、癒やしの青い雨が範囲内の仲間の傷を塞ぐ。

**攻撃の流れ**（heal／allies／発生:sky／中距離（約100px）。対象周辺の味方（半径約60px））

- 水瓶を両手で傾け、流れ出た水が螺旋を描いて上昇し、回復対象の頭上で雨雲になる。雲から光る青い雨粒が降り注ぎ、範囲内の味方に水の波紋ときらめき。
- タイミング：0〜16f 水瓶を肩から下ろす／18〜30f 水が螺旋状に上昇／32f 雨雲完成・回復発生（ロジック32f）／32〜48f 雨が降り続け、像は祈る姿勢

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Serene hover-like sway, water droplets orbit its head, the urn's water ribbon ripples.|
|`walk`|24|○||Glides forward with tiny steps hidden under flowing water robes, droplet halo trailing.|
|`heal_rain_call`|48||32|Lowers the urn from its shoulder (0-16), tilts it with both hands so water spirals upward (18-30), the cloud forms and rain starts at 32, holds a praying pose while it rains (32-48).|
|`hurt`|12|||Body ripples like disturbed water, droplets scatter, re-forms.|
|`death`|30|||Melts downward into a splash of water, leaving the empty urn and a few sapphire shards that sparkle and fade.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`urn_water_spiral`|charge|14|front|weapon|heal_rain_call@18|Clear blue water pouring from an urn and spiraling upward in a glittering ribbon.|
|`healing_raincloud`|main（ループ）|32|sky|sky_above_target|heal_rain_call@30|Small fluffy sky-blue rain cloud with a soft glowing underside forming and then hovering.|
|`healing_rain_drops`|main（ループ）|16|front|sky_above_target|heal_rain_call@32|Glowing blue raindrops falling in slanted lines from the cloud to the ground, about 120px wide.|
|`heal_splash_ally`|impact|18|front|target|heal_rain_call@34|Blue water ripple rings at an ally's feet with small sparkles rising.|

**効果音**：`heal_cast`、`attack_heal`、`unit_hit_01`、`unit_die`、新規:水瓶から水が流れる「サァー」

## G12 エメラルド — R・支援・騎士ゴーレム

- 固有能力：**周囲にバリア付与** ／ 入手：ガチャ ／ 素材鉱石：O13 翠玉 ／ サイズ：medium ／ パレット：`#2fbf71` `#157a49` `#b8ffd8` `#e6d27a`

翠玉の結晶で鎧われた守りの騎士ゴーレム。六角形の翠玉の大盾を地面に突き立てると、六角の結晶が組み上がって周囲の味方をバリアで包む。攻撃は盾の縁の結晶で敵を払う。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 翠玉の大盾を横に薙いで、盾縁の結晶で敵を払い飛ばす。
- タイミング：0〜10f 盾を引く／18f 命中（緑の結晶片が散る）／19〜36f 構え直し
- 能力演出 `barrier_raise`（出撃時と以後15秒ごと（周囲にバリア付与））：盾を地面に突き立てると、足元から六角形の結晶板が波のように並んで広がり（半径約80px）、範囲内の味方それぞれを半透明の翠玉の六角バリアが包む。バリアが割れる時は六角の破片が散る。 — barrier_raise 20f 盾が接地、24〜40f 六角板が広がる、40f バリア付与

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Shield held at the side, crest crystals twinkle, steady knightly breathing.|
|`walk`|24|○||Disciplined march, shield in front, gems clinking softly.|
|`attack_shield_sweep`|36||18|Draws the shield back (0-10), sweeps it horizontally edge-first, hitting at 18, resets (19-36).|
|`barrier_raise`|48|||Lifts the shield high (0-14), drives its point into the ground at 20, kneels as hexagonal crystal plates ripple outward (24-40), rises (40-48).|
|`hurt`|12|||Shield jolts, a crystal chip falls from the crest, slides back.|
|`death`|30|||Kneels, the shield tips over, armor gems lose their glow and the golem breaks into green crystal fragments.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`shield_sweep_arc`|impact|12|front|weapon|attack_shield_sweep@18|Short horizontal arc of green crystal light with small emerald chips.|
|`barrier_hex_spread`|main|24|ground|self|barrier_raise@20|Hexagonal emerald crystal tiles popping up in a wave across the ground from the shield outward, glowing mint edges.|
|`ally_barrier_bubble`|linger（ループ）|24|front|target|barrier_raise@40|Translucent emerald hexagon-patterned bubble around an ally, gentle shimmer moving across it.|
|`barrier_break_shatter`|impact|16|front|target|on_barrier_break@0|Green hexagon bubble cracking and bursting into hexagonal crystal shards that fade.|

**効果音**：`attack_bash_02`、`buff_cast`、`unit_hit_02`、`unit_die`、新規:結晶バリアが組み上がる「キンキン」、新規:バリア破砕音

## G13 マナ — R・メイジ・魔導ゴーレム

- 固有能力：**魔法耐性を低下** ／ 入手：ガチャ ／ 素材鉱石：O14 魔晶石 ／ サイズ：medium ／ パレット：`#a35cff` `#5b2a9a` `#ff8ef0` `#e9d6ff`

魔晶石の魔力が凝縮した魔導ゴーレム。胴の周りで回る浮遊ルーン環に魔力を溜め、呪紋の弾を撃ち込んで敵に紫の「魔力のひび」を刻み、魔法への耐性を削る。

**攻撃の流れ**（projectile／single／発生:projectile／中距離（約120px））

- 3つのルーン環が高速回転して一点に重なり、紫の呪紋弾を撃ち出す。命中した敵の胸に紫のひび割れ模様の紋章が刻まれ、明滅し続ける（魔法耐性低下）。
- タイミング：0〜20f 環が加速して重なる／26f 呪紋弾発射（ロジック26f）／32f 着弾・紋章刻印／33〜42f 環が元の軌道に戻る

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`float_idle`|24|○||Body bobs, floating head and hands drift with slight delays, the three glyph rings rotate at different speeds.|
|`float_walk`|24|○||Hovers forward a few pixels above the ground with a leaning glide, rings tilting with movement.|
|`attack_rune_bolt`|42||26|Rings speed up and converge into a single bright ring in front of the chest (0-20), the hands push forward firing a glyph bolt at 26, rings separate and resume orbit (33-42).|
|`hurt`|12|||Rings scatter outward for a moment, floating parts jolt away from the body then snap back.|
|`death`|30|||Rings crack and fall, the floating head and hands drop to the ground, the core flickers out and the body dissolves into violet sparkles.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`rune_ring_converge`|charge|20|front|self|attack_rune_bolt@0|Three glowing violet glyph rings spinning and merging into one bright ring.|
|`rune_bolt`|main（ループ）|10|front|projectile|attack_rune_bolt@26|A spinning violet glyph disc with a pink spiral trail.|
|`rune_bolt_impact`|impact|14|front|target|attack_rune_bolt@32|Violet magical burst with glyph fragments scattering.|
|`mana_crack_debuff`|linger（ループ）|24|front|target|attack_rune_bolt@32|A violet crack-shaped sigil glowing on an enemy's chest, flickering like breaking glass, with tiny pink particles leaking.|

**効果音**：`attack_magic`、`magic_cast_void`、`magic_hit_void`、`unit_hit_03`、`unit_die`、新規:ルーン環の回転音（シュンシュン）

## G14 ミスリル — R・戦士・騎士ゴーレム

- 固有能力：**防御を一部無視** ／ 入手：ガチャ ／ 素材鉱石：O15 ミスリル ／ サイズ：medium ／ パレット：`#9fe6e0` `#e8fbff` `#3c9a94` `#c9a45b`

軽く強靭なミスリルを鍛え上げた騎士ゴーレム。細身の刺突剣（エストック）で鎧の継ぎ目を正確に貫き、敵の防御を一部無視する。貫いた光の線が敵の背中まで抜けるのが目印。

**攻撃の流れ**（melee／single／発生:weapon／密着〜短射程（約35px））

- 剣先に光点が宿り、踏み込みの突きで敵を貫く。細い光の線が敵の体を抜けて背中側へ伸び、装甲にひびが入って破片が散る（防御一部無視）。
- タイミング：0〜12f 半身に構え剣先に光点／14〜19f 踏み込み／20f 突き命中＋貫通線／21〜36f 剣を引き、払って構え直す

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Fencing ready stance, sword point steady, helm plume sways, slight weight shift.|
|`walk`|24|○||Measured knightly advance, sword held low and forward, buckler up.|
|`attack_pierce_thrust`|36||20|Turns sideways and draws the sword back while a star of light gathers on the tip (0-12), lunges (14-19) and thrusts through at 20, withdraws with a flourish (21-36).|
|`hurt`|12|||Parries late, knocked a step back, plume whips.|
|`death`|30|||Drops to one knee, plants the sword, armor glow fades, mithril plates fall away into pale shards.|

**演出（3）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`thrust_tip_glint`|charge|12|front|weapon|attack_pierce_thrust@0|A four-point star of mint light growing on a sword tip.|
|`thrust_pierce_line`|main|12|front|weapon|attack_pierce_thrust@20|A thin, bright mint-white straight line of light piercing horizontally through the target and extending beyond it, with a cone flare.|
|`armor_pierce_crack`|impact|16|front|target|attack_pierce_thrust@20|Armor-like plate fragments cracking and flying off the target, mint sparkles.|

**効果音**：`attack_slash_01`、`unit_hit_02`、`unit_die`、新規:鎧を貫く「キィン・ズッ」

## G15 ハイミスリル — R・アサシン・刃ゴーレム

- 固有能力：**高速移動・連撃** ／ 入手：ガチャ ／ 素材鉱石：O16 ハイミスリル ／ サイズ：small ／ パレット：`#c6fff6` `#6fd8cf` `#ffffff` `#2f6f8a`

ハイミスリルの極薄の刃を両腕に宿した疾風のゴーレム。踵の噴気口から風を噴いて滑るように高速移動し、目にも止まらぬ4連斬りを浴びせる。

**攻撃の流れ**（melee／single／発生:weapon／短射程（約25px））

- 両腕の刃で上・下・横・交差の4連斬り。斬撃ごとに細い水色の弧が重なり、最後の交差でまとめて光る。
- タイミング：4段命中：8f／14f／20f／28f（ダメージは4分割）。0〜6f 低く構え、29〜40f 刃を払って跳ね戻る

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Light bouncing on its toes, blades crossed low, heel vents puff tiny wind swirls.|
|`dash_run`|24|○||Very fast leaning run, almost skating, heel vents jet wind streaks, visor trail stretches behind.|
|`attack_flurry`|40||8,14,20,28|Four-hit blur: up slash 8, down slash 14, horizontal 20, crossing X finisher 28, then flicks the blades and hops back.|
|`hurt`|12|||Knocked into a sideways spin, recovers on one foot.|
|`death`|24|||Stumbles mid-dash, slides along the ground, blades snap, breaks into iridescent shards carried away by a gust.|

**演出（3）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`speed_wind_trail`|main（ループ）|12|back|self|dash_run@0|Pale cyan wind streak lines and small swirls trailing behind a running figure.|
|`flurry_slash_arcs`|main|24|front|weapon|attack_flurry@8|Four thin cyan crescent arcs appearing in quick sequence (up, down, horizontal, X), overlapping.|
|`flurry_hit_sparks`|impact|8|front|target|attack_flurry@8,attack_flurry@14,attack_flurry@20,attack_flurry@28|Tiny white-cyan hit star sparks, the last one larger.|

**効果音**：`attack_slash_01`、`attack_slash_02`、`attack_slash_03`、`unit_hit_03`、`unit_die`、新規:風切り音（高速移動ループ）

## G16 スピリット — R・ヒーラー・魔導ゴーレム

- 固有能力：**低HP味方への回復増幅** ／ 入手：ガチャ ／ 素材鉱石：O17 精霊石 ／ サイズ：medium ／ パレット：`#8ff0a0` `#3aa66a` `#fff8b0` `#5a7a4a`

精霊石に森の小精霊たちが住みついた灯籠のゴーレム。胸の灯から小精霊を放ち、傷ついた仲間に寄り添わせて癒やす。傷の深い味方ほど精霊がたくさん集まり、光が大きく咲く（低HP味方への回復増幅）。

**攻撃の流れ**（heal／ally／発生:projectile／中距離（約100px）。味方1体（HPが低いほど回復量増））

- 胸の灯の扉を開き、小精霊を味方へふわりと飛ばす。精霊が味方の周りを一周して光の花を咲かせる。対象のHPが低いと3匹の精霊が飛び、花も大きく咲く。
- タイミング：通常 heal_wisp_release: 0〜18f 胸の扉が開く／26f 精霊発射（ロジック26f）／36f 到着して花。増幅版: 30f 発射、精霊3匹、42f 大輪

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Wisps drift around inside the glowing chest, the lantern light breathes softly, leaves on the mantle flutter.|
|`walk`|24|○||Slow kindly stroll, wisps peeking out of the chest and bouncing with each step.|
|`heal_wisp_release`|40||26|Opens the chest door like a lantern hatch (0-18), a wisp floats out and zooms toward the ally at 26, closes the door (30-40).|
|`heal_wisp_release_amplified`|48||30|For a badly hurt ally: opens the chest wide with both hands, light flares, three wisps fly out together at 30, golem watches hopefully (31-48).|
|`hurt`|12|||Lantern light flickers, wisps hide inside, stumbles.|
|`death`|30|||The light dims, wisps fly up and away waving goodbye, the lantern body turns to plain mossy stone and settles.|

**演出（3）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`wisp_heal_projectile`|main（ループ）|10|front|projectile|heal_wisp_release@26,heal_wisp_release_amplified@30|A tiny round glowing mint spirit with dot eyes flying in a wavy path, leaving a sparkle trail.|
|`wisp_heal_bloom`|impact|20|front|target|heal_wisp_release@36|The wisp circling an ally once and blooming into a small glowing flower of light with rising petals.|
|`wisp_amplified_bloom`|impact|28|front|target|heal_wisp_release_amplified@42|Three wisps circling an ally and blooming into a large radiant flower of light, bigger and brighter, with a soft pale-yellow pillar glow.|

**効果音**：`attack_heal`、`magic_cast_nature`、`heal_cast`、`unit_hit_01`、`unit_die`、新規:精霊の鈴の音

## G17 アダマン — R・タンク・騎士ゴーレム

- 固有能力：**ノックバック耐性** ／ 入手：ガチャ ／ 素材鉱石：O19 アダマンタイト ／ サイズ：large ／ パレット：`#6b7a8a` `#3d4754` `#a8c8e8` `#ffcf6a`

最も硬いアダマンタイトで築かれた、城塞のような巨躯のゴーレム。足裏の杭を地面に打ち込んで踏みとどまり、どんな衝撃にも一歩も退かない（ノックバック耐性）。攻撃は巨大な拳を振り下ろす地響き。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 両拳を組んで頭上に掲げ、地面ごと叩きつける「城砕き」。命中点から地面にひびが走り、土煙が上がる。
- タイミング：0〜20f 両拳を組んで持ち上げる／28f 命中＋地面のひび・画面揺れ中／29〜45f ゆっくり拳を戻す
- 能力演出 `anchor_brace`（ノックバックを受けたとき（無効化））：足裏の杭が地面に打ち込まれて火花が散り、押し返す力が青灰色の波紋になって弾かれる。 — 0f 杭が出る／4f 打ち込み火花／8f 波紋

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|30|○||Almost still: steam puffs from the back vents at frame 15, eyes glow brighter and dimmer, a pebble on its shoulder rolls off.|
|`walk`|30|○||Slow, earth-shaking stride, the whole body tilts with each step, small ground tremor dust at footfalls (frames 8 and 23).|
|`attack_hammer_fist`|45||28|Clasps both fists and raises them high (0-20), brings them down with full weight at 28 causing ground cracks, slowly lifts them back (29-45).|
|`anchor_brace`|24|||Spikes shoot from the soles into the ground (0-4) with sparks, the body leans into the push and doesn't move, returns to stance.|
|`hurt`|12|||Only a tiny shudder: eyes squint, a few chips of stone fall.|
|`death`|36|||Like a building collapsing: battlements crumble first, then the body sinks straight down into a pile of huge blocks with a big dust cloud.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`hammer_fist_quake`|impact|24|ground|target|attack_hammer_fist@28|Jagged ground cracks spreading from the impact point, chunks of earth popping up, a brown dust cloud.|
|`anchor_spike_sparks`|impact|10|ground|self|anchor_brace@4|Orange sparks and dirt bursting where metal spikes drive into the ground.|
|`knockback_resist_ripple`|impact|12|front|self|anchor_brace@8|A blue-grey ripple ring bouncing off the front of the body, like a force being repelled.|
|`heavy_footstep_dust`|linger|14|ground|self|walk@8,walk@23|Low wide dust puff with small stones hopping.|

**効果音**：`attack_punch_03`、`magic_hit_earth`、`unit_hit_02`、`unit_die`、新規:杭打ち「ガシン」

## G18 オリハルコン — R・戦士・素体ゴーレム

- 固有能力：**敵拠点へのダメージ1.5倍** ／ 入手：ガチャ ／ 素材鉱石：O20 オリハルコン ／ サイズ：large ／ パレット：`#e8a33c` `#9a6a24` `#43d1c0` `#fff0c0`

伝説金属オリハルコンで鋳造された攻城ゴーレム。片腕が蒸気ピストン式の破城槌になっており、敵兵には重い突きを、敵拠点には蒸気を限界まで溜めた渾身の一撃を叩き込む（拠点ダメージ1.5倍）。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px）。敵拠点には専用モーション）

- 通常は破城槌の腕でまっすぐ突く。敵拠点が射程内のときは一歩下がって背中の蒸気を限界まで溜め、槌を蒸気噴射で撃ち出して城壁へ叩き込む（拠点特効1.5倍）。
- タイミング：ram_strike: 0〜14f 腕を引く／24f 命中。siege_ram: 0〜30f 後退して蒸気充填（配管が赤熱）／36f ピストン発射／40f 拠点命中・金の衝撃輪／41〜60f 蒸気を吐いて復帰
- 能力演出 `attack_siege_ram`（攻撃対象が敵拠点のとき）：蒸気を極限まで溜めた破城槌の一撃。拠点に巨大な金色の衝撃輪と瓦礫。 — 40f 命中

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Piston arm hisses and slowly compresses, engravings pulse teal, a steam puff at frame 18.|
|`walk`|24|○||Heavy rolling stride, ram arm swinging forward like a pendulum, pipes rattling.|
|`attack_ram_strike`|40||24|Pulls the ram arm back (0-14), drives it straight forward hitting at 24, steam bursts from the elbow, retracts (25-40).|
|`attack_siege_ram`|60||40|Against the enemy fortress: steps back and plants its feet (0-12), back pipes glow red-hot while steam builds (12-30), fires the piston ram at 36 with a huge steam jet, hits the wall at 40, vents steam everywhere (41-60).|
|`hurt`|12|||Pipes rattle, a jet of steam escapes, steps back.|
|`death`|36|||Pipes burst one after another, the piston arm drops, the golem kneels and freezes like an ancient statue as the teal glow fades.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`ram_impact_burst`|impact|16|front|target|attack_ram_strike@24|Golden-orange impact burst with hexagonal shock outline and steam puff.|
|`siege_steam_charge`|charge|24|back|self|attack_siege_ram@12|Thick white steam building around pipes that glow red-orange, pressure shimmer.|
|`siege_ram_shockwave`|impact|30|front|target|attack_siege_ram@40|Huge golden shock rings and flying stone debris from a fortress wall, teal ancient glyph-like spark lines.|
|`steam_vent_puff`|linger|16|back|self|attack_ram_strike@24,attack_siege_ram@41|Puffy white steam clouds billowing upward and fading.|

**効果音**：`attack_bash_03`、`base_hit`、`unit_hit_02`、`unit_die`、新規:蒸気ピストン「プシュー・ドガン」

## G19 ヒヒイロ — R・メイジ・魔導ゴーレム

- 固有能力：**広範囲攻撃・炎上** ／ 入手：ガチャ ／ 素材鉱石：O21 ヒヒイロカネ ／ サイズ：large ／ パレット：`#ff5a2c` `#b8241a` `#ffcc4a` `#3a1a10`

緋色に輝く神金属ヒヒイロカネで鋳られた、炎の祭司ゴーレム。背負った炎の光輪から火球を天へ打ち上げ、敵陣の広い範囲に緋色の火の雨を降らせて地面ごと燃え上がらせる（広範囲攻撃・炎上）。

**攻撃の流れ**（aoe／area／発生:sky／長めの中距離（約120px）。着弾範囲 幅約140px）

- 杖を天に掲げると背の光輪が回転し、火球を5発空へ打ち上げる。火球は敵陣の上空で反転し、緋色の火の雨となって広い範囲に降り注ぎ、着弾点の地面が燃え続ける。
- タイミング：0〜20f 杖を掲げ光輪が加速／22〜34f 火球を順に打ち上げ（上空へ消える）／44f 火の雨着弾開始（ロジック44f）／44〜56f 連続着弾／57〜60f 杖を下ろす

**モーション（5）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||The flame halo rotates slowly behind it, staff jewel flickers, molten lines pulse.|
|`walk`|24|○||Solemn procession-like walk, staff tapping the ground, halo following.|
|`attack_scarlet_rain`|60||44|Raises the staff to the sky while the halo spins faster (0-20), launches five fireballs upward one by one (22-34), keeps the staff raised as fire rains down on the enemy area (44-56), lowers the staff (57-60).|
|`hurt`|12|||Halo flickers and shrinks, body sways back.|
|`death`|36|||The halo sputters out, molten lines cool from gold to dark red to black, the golem kneels and becomes a dark metal statue that cracks.|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`halo_ignite_charge`|charge|20|back|self|attack_scarlet_rain@0|A ring of fire spinning faster and brighter, flames stretching outward.|
|`fireball_launch_up`|main|12|front|weapon|attack_scarlet_rain@22|Small scarlet fireballs shooting straight upward from a staff with flame tails, exiting the top.|
|`scarlet_fire_rain`|main（ループ）|18|sky|sky_above_target|attack_scarlet_rain@40|Many scarlet fireballs falling diagonally from the sky over a wide area (about 140px), long flame tails.|
|`fire_rain_impacts`|impact|16|front|ground_target|attack_scarlet_rain@44|Several small fire bursts popping along the ground with ember splashes.|
|`burning_ground`|linger（ループ）|36|ground|ground_target|attack_scarlet_rain@48|Low scarlet flames flickering across a wide strip of ground, embers rising, slowly dying out.|

**効果音**：`magic_cast_fire`、`magic_hit_fire`、`unit_hit_03`、`unit_die`、新規:火の雨が降るヒュルヒュル音

## G20 ジェネシス — UR・万能・ドラゴン

- 固有能力：**周囲の味方強化と範囲攻撃** ／ 入手：合成 ／ 素材鉱石：O30 創世晶 ／ サイズ：huge ／ パレット：`#ffffff` `#f2e6ff` `#ffd76a` `#7af0ff` `#ff9ad5`

創世晶から生まれた原初の竜帝。永劫の大亀（エターナル）の不滅と晶竜（ドラゴン）の炎が一つになって目覚めた、世界の始まりを司る白銀の竜。咆哮で仲間に創世の加護を与え、上空から七色の創世の炎を吹き下ろして戦場を薙ぎ払う（周囲の味方強化と範囲攻撃）。

**攻撃の流れ**（breath／area／発生:sky／広範囲（約160px）。上空から前方一帯）

- 空へ舞い上がり、胸の創世晶を光らせて七色の炎を上空から地上へ吹き下ろす。虹色の炎の奔流が地面に当たって左右へ燃え広がり、着弾点で光の爆発。炎が引いた後には光の結晶がしばらく残って輝く。
- タイミング：takeoff 30f→ 0〜30f 胸の核と喉が虹色に輝く溜め（翼を大きく広げる）／32f 奔流発射／48f 地面着弾（ロジック48f）／48〜64f 炎が燃え広がる／65〜72f 口を閉じる
- 能力演出 `buff_emperor_roar`（出撃時と以後15秒ごと（周囲の味方強化））：翼を広げて咆哮すると、虹色の光輪が3重に広がり、範囲内の味方に白金の加護（小さな竜鱗模様の光）がまとう。 — 24f 咆哮、28/36/44f 光輪、44f 付与

**モーション（10）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|36|○||Stands proudly on the ground, wings half-spread, the celestial mane flows, the chest core pulses with rainbow light, slow regal blink.|
|`walk`|36|○||Slow imperial stride, each step heavy and deliberate, wings lifting slightly with each step, mane trailing.|
|`takeoff`|30|||Spreads its colossal wings and rises with two mighty beats, rainbow dust blown outward.|
|`fly`|24|○||Hovering with slow powerful wing beats, light refracting through the crystal membranes.|
|`attack_genesis_breath`|72||48|In the air: arches its neck back as the core and throat glow rainbow (0-30), unleashes a torrent of prismatic flame diagonally down at the battlefield (32-64) hitting the ground at 48, closes its mouth exhaling light (65-72).|
|`buff_emperor_roar`|60|||Spreads wings to full width (0-20), roars to the sky at 24 releasing three rainbow rings, holds the pose as blessings settle on allies (44-60).|
|`land`|24|||Descends gracefully and lands, wings folding.|
|`hurt`|16|||Flinches with a growl, scales flash white.|
|`death`|60|||Lets out a long final roar, wraps its wings around itself, crystallizes into a giant genesis crystal, then shatters into rainbow light that rises like aurora.|
|`spawn`|72|||UR entrance: a giant glowing crystal cocoon appears on the lane (0-20), cracks spread with rainbow light (20-40), wings burst out shattering it (40-56), the dragon emperor roars (56-72).|

**演出（9）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`genesis_breath_charge`|charge|30|front|self|attack_genesis_breath@0|Rainbow light gathering into a dragon's chest core and throat, prismatic sparks spiraling inward.|
|`genesis_breath_torrent_sky`|main（ループ）|32|sky|sky_above_target|attack_genesis_breath@32|Massive torrent of prismatic rainbow-white flame pouring diagonally from the sky down to the ground, crystal sparkles within.|
|`genesis_ground_flames`|linger（ループ）|36|ground|ground_target|attack_genesis_breath@48|Rainbow-tinted white flames spreading left and right across a wide strip of ground (about 160px), flickering.|
|`genesis_breath_impact`|impact|28|front|ground_target|attack_genesis_breath@48|Huge burst of white-gold light with prismatic shock rings and crystal debris.|
|`genesis_light_crystals`|linger|40|ground|ground_target|attack_genesis_breath@64|Small glowing rainbow crystals left on the ground sparkling and fading.|
|`emperor_roar_rings`|main|24|front|self|buff_emperor_roar@28,buff_emperor_roar@36,buff_emperor_roar@44|Rainbow ring shockwave expanding from a dragon's mouth and body.|
|`ally_genesis_blessing`|linger（ループ）|24|front|target|buff_emperor_roar@44|White-gold aura with faint scale-like patterns of light around an ally.|
|`spawn_genesis_cocoon`|main|56|front|self|spawn@0|Giant crystal cocoon glowing, rainbow cracks spreading, then bursting into crystal shards.|
|`spawn_light_shockwave`|impact|20|ground|self|spawn@56|Bright white-rainbow shockwave ring spreading along the ground.|

**効果音**：`breath_fire`、`magic_cast_holy`、`magic_hit_holy`、`buff_cast`、`boss_appear`、`unit_hit_02`、`unit_die`、新規:竜帝の咆哮（重厚・残響）

## G21 クォーツ — R・支援・素体ゴーレム

- 固有能力：**攻撃速度低下解除** ／ 入手：ガチャ ／ 素材鉱石：O10 水晶 ／ サイズ：small ／ パレット：`#e9f3f7` `#bfe9ff` `#c9a6ff` `#8a9aaa`

石英の音叉を背負った調律師ゴーレム。音叉を小槌で打ち鳴らす澄んだ響きが、仲間にまとわりついた鈍りの靄を振り払う（攻撃速度低下解除）。攻撃は共鳴波で敵を揺さぶる。

**攻撃の流れ**（projectile／single／発生:weapon／中距離（約80px））

- 音叉を構えて小槌で打ち、透明な共鳴波（重なる弧）を敵へ飛ばして揺さぶる。
- タイミング：0〜12f 音叉を前に構える／16f 打鍵／22f 共鳴波命中（ロジック22f）／23〜36f 響きの余韻でゆらゆら
- 能力演出 `cleanse_chime`（味方に攻撃速度低下がかかったとき（クールダウン8秒））：音叉を高く掲げて強く打つと、澄んだ光の輪が地面に広がり、味方にまとわりつく灰色の鈍りの靄が砕けて光の粒になって消える。 — 20f 打鍵、24f 輪が広がり解除

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Tilts its head as if listening, taps the fork lightly, fork shimmers with a faint vibration.|
|`walk`|24|○||Neat light steps, fork bobbing on its back, tiny crystal chimes.|
|`attack_resonance_wave`|36||22|Swings the fork to the front (0-12), strikes it at 16 sending vibrating arcs forward, sways with the hum (23-36).|
|`cleanse_chime`|45|||Raises the fork overhead (0-18), strikes it hard at 20, a ring of light spreads at 24, holds pose with eyes closed (25-45).|
|`hurt`|12|||Fork vibrates out of tune, golem wobbles dizzily.|
|`death`|30|||Fork cracks with a sour note, golem sits down and shatters into clear quartz pieces.|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`resonance_wave_projectile`|main（ループ）|10|front|projectile|attack_resonance_wave@16|Translucent white-lilac concentric arcs vibrating as they travel.|
|`resonance_hit`|impact|12|front|target|attack_resonance_wave@22|Wobbly vibration lines and a clear crystal-like flash on the target.|
|`cleanse_ring`|main|24|ground|self|cleanse_chime@24|Clear white ring of light expanding along the ground with a faint rainbow edge.|
|`debuff_shatter_on_ally`|impact|14|front|target|cleanse_chime@26|Grey sluggish mist around an ally cracking like glass and bursting into white sparkles.|

**効果音**：`attack_magic`、`buff_cast`、`unit_hit_01`、`unit_die`、新規:音叉の澄んだ「キィーン」

## G22 ブロンズ — SR・戦士・剣士

- 固有能力：**連続攻撃** ／ 入手：ガチャ ／ 素材鉱石：O04 銅鉱石 ／ サイズ：medium ／ パレット：`#c98a4b` `#8a3b2a` `#f5d7a8` `#5a3a22`

青銅の鉱脈から生まれた若き剣闘士。腕甲と二振りの剣は今も青銅鉱の結晶とつながっている、「鉱石から人の姿を得た」最初の世代。二刀で途切れない連続斬りを浴びせる。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 右・左・交差の二刀3連斬り。3撃目は二本の剣をX字に交差させて斬り抜け、青銅色の火花が散る。
- タイミング：3段命中：12f／22f／34f。0〜8f 踏み込み、35〜45f 剣を回して構え直す

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Spins one sword casually in his hand, cape flutters, confident grin, blinks.|
|`walk`|24|○||Confident striding march, swords lowered, cape swaying, helmet crest bobbing.|
|`attack_twin_combo`|45||12,22,34|Steps in (0-8), right-hand slash at 12, left-hand backhand at 22, crosses both swords and slashes through in an X at 34, spins the swords and resets (35-45).|
|`hurt`|12|||Knocked back with a grimace, cape whips forward, quickly raises swords.|
|`death`|30|||Drops to one knee, swords fall from his hands, he gives a small determined smile then dissolves into bronze ore dust that glitters away.|
|`spawn`|30|||Leaps out of a cracking bronze ore cluster (0-12), lands in a crouch (16), rises and crosses swords in a pose (20-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`twin_slash_arcs`|main|10|front|weapon|attack_twin_combo@12,attack_twin_combo@22|Single bronze-orange crescent slash arc with a white core.|
|`combo_finisher_cross`|impact|18|front|target|attack_twin_combo@34|Large X-shaped double slash in bronze and white with a burst of sparks.|
|`slash_hit_sparks`|impact|10|front|target|attack_twin_combo@12,attack_twin_combo@22|Small spray of bronze sparks.|
|`spawn_ore_burst`|impact|16|front|self|spawn@0|Bronze ore cluster cracking open with crystal fragments and dust bursting outward.|

**効果音**：`attack_slash_01`、`attack_slash_02`、`attack_slash_03`、`unit_hit_01`、`unit_die`、`golem_spawn_01`

## G23 フロスト — SR・メイジ・美少女・メイド

- 固有能力：**凍結** ／ 入手：ガチャ ／ 素材鉱石：O28 時空晶 ／ サイズ：medium ／ パレット：`#7af0ff` `#2b3a6b` `#ffffff` `#c8f6ff`

時を凍らせる時空晶の欠片から生まれた氷のメイド。銀のトレイを優雅に掲げ、凍てつく結晶のティーカップを投げつけて敵を一瞬で氷漬けにする（凍結）。礼儀正しく物静かだが、手加減はしない。

**攻撃の流れ**（projectile／single／発生:projectile／中距離（約120px））

- トレイの上でくるりと一回転し、氷晶のティーカップを敵へ投げる。カップは回転しながら冷気の尾を引き、命中すると砕けて敵を薄青い氷塊に閉じ込める（凍結）。凍結が解けると氷が砕け散る。
- タイミング：0〜18f トレイを掲げて一回転／22f カップを投げる／28f 命中・氷塊化（ロジック28f）／29〜45f 一礼して戻る

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Stands poised with the tray balanced on one hand, braid sways, blinks slowly, a tiny frosty breath puff at frame 16.|
|`walk`|24|○||Graceful gliding steps, long skirt swaying, tray perfectly level.|
|`attack_frost_teacup`|45||28|Lifts the tray and twirls once in place, skirt flaring modestly (0-18), flicks an ice teacup forward at 22, it hits at 28, she finishes with a small curtsy (29-45).|
|`hurt`|12|||Tray tilts and she catches a teacup, a small startled expression, then composes herself.|
|`death`|30|||Places a hand on her chest and bows deeply, her figure turns into clear ice from the feet up and gently shatters into snow sparkles.|
|`spawn`|36|||Cyan crystal fragments swirl and assemble into her figure (0-24), she opens her eyes and curtsies (26-36).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`teacup_projectile`|main（ループ）|10|front|projectile|attack_frost_teacup@22|A spinning teacup made of glowing cyan ice crystal with a swirling frosty trail and snowflake sparkles.|
|`freeze_shatter_hit`|impact|14|front|target|attack_frost_teacup@28|Teacup shattering into ice shards with a burst of white frost.|
|`frozen_block_debuff`|linger（ループ）|24|front|target|attack_frost_teacup@28|Pale cyan translucent ice block encasing an enemy, small icicles, cold mist drifting down.|
|`freeze_break`|impact|14|front|target|on_freeze_end@0|Ice block cracking and bursting into many small ice pieces.|
|`spawn_snow_swirl`|charge|24|front|self|spawn@0|Swirl of snowflakes and cyan crystal shards spiraling into a figure shape.|

**効果音**：`magic_cast_ice`、`magic_hit_ice`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:ティーカップのカチャリ音

## G24 サンド — SR・タンク・獣

- 固有能力：**回避** ／ 入手：ガチャ ／ 素材鉱石：O02 砂岩 ／ サイズ：large ／ パレット：`#e2c48a` `#b08a4f` `#c46a3a` `#fff2d0`

砂岩の砂丘から生まれた大鱗獣（センザンコウ型）。重なった砂岩の鱗で前線を支え、ときに体を砂に崩して攻撃をすり抜け（回避）、太い尾で敵を薙ぎ払う。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 体を半回転させ、太い鱗の尾で正面の敵を叩きつける。命中で砂が爆ぜる。
- タイミング：0〜16f 体をひねって尾を振りかぶる／24f 命中＋砂柱／25〜40f 正面に戻る
- 能力演出 `evade_sandshift`（回避判定に成功したとき）：被弾の瞬間に体がさらさらと砂に崩れ、攻撃がすり抜けたあと渦を巻いて元に戻る。 — 0〜6f 砂化／8〜14f 渦／15〜20f 再構成

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Sniffs the air with its snout, sand trickles from its scales, tail sways slowly.|
|`walk`|24|○||Rolling waddle on short legs, scales clinking, tail dragging a little sand.|
|`attack_tail_slam`|40||24|Twists its body half around raising the tail (0-16), swings it down onto the enemy at 24 with a sand burst, turns back (25-40).|
|`evade_sandshift`|20|||Dodge: the body crumbles into flowing sand (0-6), the attack passes through, the sand swirls (8-14) and re-forms the beast (15-20).|
|`hurt`|12|||Curls slightly, scales rattle, sand spills.|
|`death`|36|||Curls into a ball, then slowly collapses into a smooth sand mound; a few scales remain on top.|
|`spawn`|30|||A sand mound bulges and the beast bursts up out of it, shaking sand off (0-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`tail_slam_sand_burst`|impact|18|front|target|attack_tail_slam@24|Burst of sand and pebbles spraying up and out with a tan dust ring.|
|`sand_dodge_swirl`|main|20|front|self|evade_sandshift@0|A figure dissolving into a swirling stream of fine sand grains, then re-forming.|
|`sand_trail`|linger（ループ）|12|ground|self|walk@0|Thin trail of sand grains spilling and settling.|
|`spawn_sand_eruption`|impact|20|ground|self|spawn@0|Sand mound erupting upward in a fountain of sand.|

**効果音**：`attack_bash`、`magic_hit_earth`、`unit_hit_02`、`unit_die`、`golem_spawn_03`、新規:砂がサラサラ崩れる回避音

## G25 マグマ — SR・メイジ・悪魔

- 固有能力：**溶岩床** ／ 入手：ガチャ ／ 素材鉱石：O21 ヒヒイロカネ ／ サイズ：small ／ パレット：`#ff5a2c` `#2b1a1a` `#ffd04a` `#8a2a1a`

ヒヒイロカネの熱で溶けた岩から生まれた溶岩の小悪魔。いたずら好きな笑顔で溶岩のフォークを地面に突き立てると、ひびが敵の足元まで走って溶岩が噴き出し、そのまま溶岩溜まりになって床ごと焼く（溶岩床）。

**攻撃の流れ**（aoe／area／発生:ground／中距離（約120px）。着弾点の半径約45px、溶岩床は数秒残留）

- フォークを地面に突き立てると、赤く光るひびが地面を一直線に走り、敵の足元から溶岩が噴き上がる。噴出後はぐつぐつ煮立つ溶岩溜まりが残り、上にいる敵を焼き続ける。
- タイミング：0〜20f フォークを振り上げてくるり／24f 地面に突き刺す／24〜32f ひびが走る／32f 溶岩噴出（ロジック32f）／36f〜 溶岩床／40〜48f 得意げに笑う

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`hover_idle`|24|○||Hovers a little above the ground with quick tiny wing flaps, tail flame flickers, grins and spins the fork.|
|`hover_move`|24|○||Flies low and bobbing forward, leaning in, tail wagging.|
|`attack_lava_fork`|48||32|Raises the fork and twirls it (0-20), stabs it into the ground at 24, a glowing crack races to the enemy, lava erupts at 32, laughs holding its belly (40-48).|
|`hurt`|12|||Squeaks and tumbles in the air, wings flap frantically, rights itself.|
|`death`|30|||Spins, pops into a puff of smoke with a few cooling black rock chunks dropping and the fork clattering down.|
|`spawn`|30|||Rises out of a small bubbling lava puddle, shakes off drips and grins (0-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`ground_crack_runner`|main|10|ground|ground_target|attack_lava_fork@24|A glowing orange crack racing horizontally along the ground, small sparks popping up along it.|
|`lava_geyser`|impact|20|front|ground_target|attack_lava_fork@32|Lava geyser bursting up from the ground: bright orange-yellow molten column with blobs and black rock bits.|
|`lava_pool_floor`|linger（ループ）|30|ground|ground_target|attack_lava_fork@36|Bubbling orange lava puddle on the ground with a crust of black rock and popping bubbles, gentle heat shimmer.|
|`spawn_lava_puddle`|charge|20|ground|self|spawn@0|Small bubbling lava puddle swelling upward.|

**効果音**：`magic_cast_fire`、`magic_hit_fire`、`unit_hit_03`、`unit_die`、新規:溶岩がボコボコ泡立つループ、新規:小悪魔のくすくす笑い

## G26 ムーン — SR・ヒーラー・美少女・アイドル

- 固有能力：**継続回復** ／ 入手：ガチャ ／ 素材鉱石：O23 月光石 ／ サイズ：medium ／ パレット：`#dfe6ff` `#a89be8` `#fff6c8` `#5a4f9a`

月光石の淡い光から生まれた癒し系アイドル。三日月のマイクで静かなバラードを歌い、月光の音符を仲間に届けると、仲間の足元に三日月の輪が灯ってしばらくの間じわじわ回復する（継続回復）。

**攻撃の流れ**（heal／ally／発生:projectile／中距離（約100px）。味方1体に継続回復）

- 三日月マイクを胸の前で両手で持って歌い、息を吹きかけるように月光の音符（光の雫）を味方へ送る。届くと味方の足元に回る三日月の輪が灯り、小さな星が立ちのぼり続ける。
- タイミング：0〜20f 目を閉じて歌い出す（足元に音の波紋）／28f 音符を送る（ロジック28f）／36f 到着・継続回復の輪／37〜45f 微笑んで首をかしげる

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Sways gently humming, shawl floats, holds the mic near her chest, slow blink and soft smile.|
|`walk`|24|○||Light skipping steps, hair and shawl bouncing, waves a little to allies.|
|`heal_lullaby`|45||28|Closes her eyes and sings into the moon mic (0-20), extends one hand and blows a glowing moon note toward the ally at 28, opens eyes and tilts her head with a smile (37-45).|
|`hurt`|12|||Flinches, hugs the mic, shawl flutters, recovers with a brave face.|
|`death`|30|||Smiles and waves softly, then dissolves into pale moonlight petals drifting upward.|
|`spawn`|36|||A moonbeam shines down, she descends slowly inside it (0-24) and lands with a little twirl and a peace-style hand pose without letters (24-36).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`song_waves`|charge|20|front|self|heal_lullaby@0|Soft lavender sound ripples spreading from a microphone, tiny star sparkles.|
|`moon_note_projectile`|main（ループ）|8|front|projectile|heal_lullaby@28|A glowing pale-yellow droplet of moonlight shaped like a musical note symbol (no letters), sparkle trail.|
|`regen_moon_aura`|linger（ループ）|24|ground|target|heal_lullaby@36|A crescent-shaped ring of soft moonlight slowly rotating at an ally's feet with tiny stars rising.|
|`spawn_moonbeam`|main|24|sky|self|spawn@0|A soft vertical beam of pale lavender moonlight from above with sparkles drifting down.|

**効果音**：`heal_cast`、`attack_heal`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:オルゴール風の短いハミング

## G27 サン — SSR・支援・美少女・アイドル

- 固有能力：**攻撃力強化** ／ 入手：ガチャ ／ 素材鉱石：O24 太陽石 ／ サイズ：medium ／ パレット：`#ffd23c` `#ff8a3c` `#ffffff` `#d1462f`

太陽石の輝きを宿したトップアイドル。太陽のマイクで熱いアンセムを歌い上げると、背後に日輪が昇って陽光が仲間を照らし、攻撃力を高める（攻撃力強化）。攻撃は陽光のシャウトで敵を焼く。

**攻撃の流れ**（projectile／single／発生:weapon／中距離（約80px））

- 太陽のマイクに向かって力強くシャウトすると、陽光の音の波（橙色の弧）が飛んで敵を焼く。
- タイミング：0〜12f マイクを口元へ、前かがみ／20f シャウト波命中（ロジック20f）／21〜36f 拳を突き上げる
- 能力演出 `buff_anthem`（出撃時と以後12秒ごと（周囲の攻撃力強化））：マイクを天に掲げて歌い上げると、背後に巨大な日輪が昇り、上空から陽光の帯が範囲内の味方へ降り注ぐ。強化中の味方は足元から橙色の炎のようなオーラが立ちのぼる。 — 20f 日輪が昇り始める、36f 陽光が降る＝付与、36〜60f 歌い続けて決めポーズ

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Confident dance pose loop: hand on hip, points to the sky, ponytail swings, wink at frame 20.|
|`walk`|24|○||Stage strut with a bounce, waving to allies, ponytail and cape flowing.|
|`attack_sunshout`|36||20|Leans in with the mic close (0-12), shouts powerfully releasing an orange sound wave that hits at 20, thrusts her fist up (21-36).|
|`buff_anthem`|60|||Raises the sun mic to the sky (0-20) as a giant sun disk rises behind her, sings with her free arm sweeping wide, sunlight pours onto allies at 36, holds a finale pose (48-60).|
|`hurt`|12|||Staggers, shields eyes, then shakes her head and grins.|
|`death`|36|||Bows deeply to the audience, then dissolves into golden sun sparkles rising like a sunset.|
|`spawn`|45|||A golden spotlight beam slams down (0-12), she descends in it with a spin (12-34) and lands in a center-stage pose (34-45).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`sun_shout_wave`|main（ループ）|10|front|projectile|attack_sunshout@14|Bright orange-yellow arc-shaped sound waves rippling forward with heat shimmer.|
|`sun_shout_hit`|impact|14|front|target|attack_sunshout@20|Warm orange starburst with small sun-ray spikes.|
|`sun_disk_backdrop`|main|40|back|self|buff_anthem@20|A large radiant sun disk with rotating rays rising behind a performer, glowing gold edges.|
|`sunbeam_flood`|main|24|sky|sky_above_target|buff_anthem@32|Wide warm golden light beams pouring diagonally down from the sky onto the ground area.|
|`atk_up_aura`|linger（ループ）|24|front|target|buff_anthem@36|Orange flame-like aura rising from an ally's feet with small sun sparkles.|
|`spawn_sunbeam`|main|20|sky|self|spawn@0|Thick golden spotlight beam from above with dust motes sparkling.|

**効果音**：`buff_cast`、`magic_cast_holy`、`attack_magic`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:歓声＋シンセのアンセム一節（2秒）

## G28 スター — SSR・アサシン・剣士

- 固有能力：**後列優先** ／ 入手：ガチャ ／ 素材鉱石：O22 星鉄 ／ サイズ：medium ／ パレット：`#9aa6ff` `#1c2350` `#f4f6ff` `#ffd76a`

天から落ちた星鉄で鍛えた刀を携える流星の剣士。前線を流れ星のように飛び越え、敵の後列（遠距離・魔法役）へ一直線に斬り込む（後列優先）。

**攻撃の流れ**（melee／single／発生:weapon／跳躍突入：前線を越えて後列の敵（約100px先まで）へ。以降は密着）

- 身を沈めて高く跳び上がり、流れ星の軌跡を描いて前線を飛び越え、後列の敵へ急降下斬り。着地点で星屑が弾ける。突入後はその場で素早い斬撃を続ける。
- タイミング：meteor_leap: 0〜14f 身を沈める／16〜30f 跳躍（流星化）／38f 急降下斬り命中（ロジック38f）／39〜54f 着地・抜刀残心。通常 slash: 14f 命中

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Still and watchful, hand resting on the sword hilt, scarf and cloak drift, the glowing eye glints.|
|`walk`|24|○||Silent fast run, low posture, cloak streaming, star embroidery twinkling.|
|`attack_meteor_leap`|54||38|Crouches deep (0-14), leaps high off-screen-top becoming a streak of starlight (16-30), dives down diagonally onto the back-row enemy hitting at 38, lands in a kneeling slash pose and rises (39-54).|
|`attack_slash`|30||14|Quick horizontal draw-slash at 14 with a star-spark trail, resheathes partially.|
|`hurt`|12|||Cloak whips, slides back, eye narrows.|
|`death`|30|||Steps back, looks up to the sky, and turns into a streak of starlight rising upward and vanishing.|
|`spawn`|30|||A falling star streaks down onto the lane (0-12) and bursts; he rises from a kneel (14-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`shooting_star_trail`|main|20|sky|self|attack_meteor_leap@16|Long glittering trail of a shooting star in white and periwinkle blue with sparkles.|
|`dive_impact_starburst`|impact|20|front|target|attack_meteor_leap@38|Bright star-shaped burst with scattered star sparkles and a ring of blue light on the ground.|
|`star_slash_arc`|impact|10|front|weapon|attack_slash@14|Thin crescent slash dotted with tiny constellation sparkles.|
|`spawn_falling_star`|main|16|sky|self|spawn@0|Falling star streaking diagonally down and bursting on the ground.|

**効果音**：`attack_slash_03`、`attack_slash_01`、`magic_hit_star`、`unit_hit_03`、`unit_die`、`golem_spawn_01`、新規:流れ星の「ヒューン」

## G29 ヴォイド — SSR・メイジ・悪魔

- 固有能力：**引き寄せ** ／ 入手：ガチャ ／ 素材鉱石：O27 虚空鉱 ／ サイズ：medium ／ パレット：`#1a1030` `#6a3cc8` `#c69cff` `#000000`

虚空鉱の底なしの闇から這い出た虚無の悪魔。掌に小さな黒い特異点を生み出して敵陣へ放ち、開いた渦に周囲の敵を引き寄せて一か所にまとめ、最後に圧縮して弾けさせる（引き寄せ）。

**攻撃の流れ**（aoe／area／発生:projectile／中距離（約120px）。着弾点の半径約70pxを中心へ引き寄せ）

- 両手の間で黒い特異点を育て、敵陣へ放つ。着弾点で特異点が渦を巻く黒紫の穴に広がり、周囲の敵が線を引いて中心へ吸い寄せられ、最後に内側へ潰れて紫の閃光で弾ける。
- タイミング：0〜24f 掌の間で特異点を育てる／30f 投擲／36f 着弾・渦展開（引き寄せ開始）／36〜52f 引き寄せ／40f ダメージ（ロジック40f）／52f 爆縮／53〜60f 手を下ろす

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`float_idle`|24|○||Floats with toes off the ground, cloak drifting like smoke, the void halo slowly rotates, the little black sphere orbits its fingers.|
|`float_move`|24|○||Glides forward smoothly without walking, cloak trailing.|
|`attack_void_singularity`|60||40|Brings both hands together growing a black singularity between them (0-24), throws it forward at 30, holds a hand out controlling the vortex (36-52), clenches the fist at 52 to implode it, lowers hands (53-60).|
|`hurt`|12|||Body glitches into a smeared afterimage for a moment, then reforms.|
|`death`|36|||Collapses inward into a tiny black dot with streaks of violet light sucked in, then the dot blinks out.|
|`spawn`|36|||A vertical tear in space opens (0-12), it steps out of the darkness (12-30), the tear zips shut (30-36).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`void_orb_charge`|charge|24|front|weapon|attack_void_singularity@0|Small black sphere growing between two hands with violet light streaks being sucked into it.|
|`void_orb_projectile`|main（ループ）|8|front|projectile|attack_void_singularity@30|Black sphere with a glowing violet rim flying with a warped distortion trail.|
|`singularity_vortex`|main（ループ）|24|ground|ground_target|attack_void_singularity@36|A swirling black-violet vortex hole (ellipse on the ground plane, slightly upright), spiraling arms of dark energy.|
|`pull_streaks`|main|16|front|ground_target|attack_void_singularity@38|Speed lines and dust streaks converging toward a central point from both sides.|
|`void_implosion_burst`|impact|20|front|ground_target|attack_void_singularity@52|Vortex collapsing to a point then bursting in a sharp violet flash ring with black shards.|
|`spawn_space_tear`|main|30|front|self|spawn@0|Vertical jagged tear in space opening to reveal starless darkness with violet edges, then closing.|

**効果音**：`magic_cast_void`、`magic_hit_void`、`unit_hit_03`、`unit_die`、`golem_spawn_03`

## G30 ドラゴン — SSR・戦士・ドラゴン

- 固有能力：**範囲斬撃** ／ 入手：ガチャ ／ 素材鉱石：O18 竜晶石 ／ サイズ：large ／ パレット：`#ff8a3c` `#c4471c` `#ffd26a` `#fff2dc`

竜晶石の結晶卵から孵った若き晶竜。結晶の爪で前方の敵をまとめて薙ぎ払い（範囲斬撃）、3回に1回は空へ舞い上がって竜晶の炎を上空から地上へ吹き下ろし、斬り裂くように一帯を焼き払う。

**攻撃の流れ**（aoe／area／発生:weapon／近距離（約40px）・前方の幅約70pxを薙ぐ。3回に1回はブレス（範囲約120px））

- 通常：後ろ脚で立ち上がり、結晶の爪で3本の斬撃を前方に重ねて範囲内の敵をまとめて薙ぎ払う。3回目：翼で舞い上がり、上空から地上へ竜晶の炎を斜めに吹き下ろす。炎の奔流が地面に当たって左右へ燃え広がり、着弾点で爆炎が上がる。
- タイミング：claw: 0〜16f 立ち上がり／22f 3本爪命中（ロジック22f）／23〜40f 着地。breath: takeoff 24f→ 0〜24f 喉が光る溜め／26f 炎の奔流発射／36f 地面着弾（ロジック36f）／36〜50f 炎が燃え広がる／51〜60f 口を閉じる→land 20f
- 能力演出 `attack_sky_breath`（3回目の攻撃ごと（範囲斬撃の演出差し替え））：飛び上がって上空から地上へ炎の奔流を吹き下ろす。奔流→地面に燃え広がる炎→着弾の爆炎、の3段演出。 — 36f 着弾

**モーション（10）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|30|○||Wings folded, chest rising and falling, ember wisps puff from the nostrils, tail tip flicks, crystal plates twinkle.|
|`walk`|24|○||Four-legged prowl, shoulders rolling, wings half-folded and bouncing, tail swaying for balance.|
|`attack_crystal_claw`|40||22|Rears up on hind legs spreading wings (0-16), rakes down with the front claws leaving three crystal slashes at 22, lands back on all fours (23-40).|
|`takeoff`|24|||Crouches, beats wings powerfully and lifts off into a hover above the lane (gust of dust).|
|`fly_hover`|24|○||Hovering in the air with strong wing beats, body rising and falling, tail undulating.|
|`attack_sky_breath`|60||36|In the air: rears its head back with throat glowing brighter (0-24), opens its jaws and pours a torrent of crystal flame diagonally down at the ground ahead (26-50), the flame hits the ground at 36, closes its mouth with an ember puff (51-60).|
|`land`|20|||Descends with backward wing beats and lands on all fours with a small dust burst.|
|`hurt`|16|||Flinches with a short roar, wings flare, crystals flash.|
|`death`|40|||Lets out a sad roar, crashes to its side, crystal plates dim one by one, and the body hardens into dragon crystal that cracks into glowing shards.|
|`spawn`|45|||A large dragon-crystal egg cracks (0-18), the dragon bursts out spreading its wings (18-32) and roars (32-45).|

**演出（8）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`claw_rake_arcs`|main|14|front|weapon|attack_crystal_claw@20|Three parallel curved crystal-orange claw slash arcs about 70px wide, with crystal glints.|
|`claw_hit_shards`|impact|16|front|target|attack_crystal_claw@22|Crystal shards and orange sparks bursting from multiple hit points.|
|`wing_gust_dust`|linger|16|ground|self|takeoff@8|Dust clouds blown outward on the ground by wing beats.|
|`breath_charge_glow`|charge|24|front|self|attack_sky_breath@0|Glowing amber light building in a dragon's throat and chest with sparks drawn into its mouth.|
|`sky_breath_torrent`|main（ループ）|26|sky|sky_above_target|attack_sky_breath@26|A thick torrent of orange-gold crystal flame pouring diagonally downward from the upper right to the ground at lower left, flame tongues and crystal sparkles inside.|
|`ground_fire_spread`|linger（ループ）|36|ground|ground_target|attack_sky_breath@36|Flames spreading outward left and right along the ground from the impact point (about 120px wide), then flickering and dying down.|
|`breath_impact_explosion`|impact|24|front|ground_target|attack_sky_breath@36|Fiery explosion bursting up from the ground with crystal fragments and a ring of fire.|
|`spawn_egg_crack`|impact|24|front|self|spawn@0|Large orange crystal egg cracking with light leaking out, then bursting into shell fragments.|

**効果音**：`attack_slash_03`、`breath_fire`、`magic_hit_fire`、`unit_hit_02`、`unit_die`、`boss_appear`、新規:若竜の咆哮、新規:力強い羽ばたき

## G31 セレスティアル — SSR・タンク・天使

- 固有能力：**初撃無効** ／ 入手：ガチャ ／ 素材鉱石：O26 天界晶 ／ サイズ：large ／ パレット：`#fff3b0` `#e8c770` `#a8d8ff` `#ffffff`

天界晶の光から生まれた守護天使の聖騎士。最初に受ける攻撃は、天界晶の盾の前で光の翼が閉じて完全に打ち消す（初撃無効）。その後は聖槍の突きで前線を守り抜く。

**攻撃の流れ**（melee／single／発生:weapon／近距離（約40px））

- 聖槍を引いて溜め、まっすぐに突き出す。槍の軌跡に金色の光の線が走り、命中点で聖なる光が弾ける。
- タイミング：0〜14f 槍を引く／24f 突き命中（ロジック24f）／25〜40f 槍を回して構え直す
- 能力演出 `aegis_nullify`（戦闘中の最初の被弾（無効化））：出撃時から盾の前に淡い金色のドームが張られている。最初の攻撃が当たる瞬間、光の翼が前に閉じて盾と重なり、金の六角紋が閃いて攻撃を完全に打ち消す。直後にドームが羽根になって散る。 — 0f 翼が閉じる、4f 六角紋フラッシュ、12〜24f ドームが羽根になって消える

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|30|○||Wings breathe open and closed slightly, the crystal halo rotates, feathers drift down occasionally.|
|`walk`|24|○||Slow solemn steps with wings half-open, spear upright, shield forward.|
|`attack_holy_thrust`|40||24|Draws the spear back (0-14), thrusts forward hitting at 24 with a line of golden light, spins the spear back into stance (25-40).|
|`aegis_nullify`|24|||Wings sweep forward and close in front of the shield (0-4), a golden hexagonal sigil flashes, the knight does not move at all; wings reopen (12-24).|
|`hurt`|12|||Wings flinch, halo crystals jitter, steps back with a calm expression.|
|`death`|40|||Kneels and folds its hands in prayer, the body becomes light and rises upward, scattering into white feathers.|
|`spawn`|48|||A pillar of light descends (0-16), the angel floats down within it wings closed (16-36), wings unfold wide and it lands (36-48).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`aegis_ready_aura`|linger（ループ）|24|front|self|spawn@47|Faint translucent golden dome in front of a shield with slow-moving hexagon highlights, shown until the first hit.|
|`aegis_block_flash`|impact|16|front|self|aegis_nullify@4|Brilliant golden hexagonal sigil flashing in front of the shield with radiating light and white feathers bursting.|
|`aegis_dissolve_feathers`|linger|16|front|self|aegis_nullify@12|A golden dome dissolving into floating white feathers that drift away.|
|`holy_thrust_line`|main|10|front|weapon|attack_holy_thrust@22|Straight golden light line extending from a spear tip.|
|`holy_hit_burst`|impact|14|front|target|attack_holy_thrust@24|White-gold holy starburst with soft light rays.|
|`spawn_light_pillar`|main|30|sky|self|spawn@0|Vertical pillar of warm golden light from the sky with feathers drifting inside.|

**効果音**：`magic_cast_holy`、`magic_hit_holy`、`attack_bash_02`、`unit_hit_02`、`unit_die`、`golem_spawn_03`

## G32 スチール — SR・タンク・騎士

- 固有能力：**防御強化** ／ 入手：合成 ／ 素材鉱石：O19 アダマンタイト ／ サイズ：large ／ パレット：`#6b7a8a` `#c9d3dc` `#2a3a5a` `#7fd0ff`

アダマンタイトを鋼に練り上げて生まれた「生きた鎧」の重騎士。鎧の中は空洞で、兜の奥に鉱石の核火が青く灯る。大盾を据えて防御を固めると装甲が鋼色に輝き、受けるダメージを抑える（防御強化）。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 盾の陰から重い鎚矛を振り下ろす。命中で鋼の火花。
- タイミング：0〜14f 鎚矛を振りかぶる／24f 命中／25〜40f 盾の陰に戻す
- 能力演出 `fortify_stance`（出撃後と以後12秒ごと（防御強化・一定時間））：大盾を地面に据えて身を沈めると、鎧の縁を鋼色の光が走って全身が輝く。強化中の被弾は青白い火花で弾かれる演出。 — 18f 盾を据える、22f 鋼の輝き開始

**モーション（8）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Stands rigid behind the shield, eye embers flicker, tabard sways; the empty helm tilts slightly.|
|`walk`|24|○||Heavy clanking march, shield forward, armor plates shifting.|
|`attack_mace_smash`|40||24|Raises the mace over the shield's edge (0-14), smashes down at 24, pulls back behind the shield (25-40).|
|`fortify_stance`|40|||Plants the shield firmly at 18 and lowers its stance, steel light runs along armor edges from 22, settles into the fortified pose.|
|`fortify_idle`|24|○||Held fortified pose behind a planted shield, armor shining faintly.|
|`hurt`|12|||Armor clangs, the helm jolts, the eye embers flare.|
|`death`|36|||Armor pieces fall apart one by one with clangs, leaving an empty pile; the blue core ember floats up out of the helm and fades.|
|`spawn`|30|||Pieces of armor fly in and click together from the boots up, helm last, eyes ignite (0-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`mace_impact`|impact|16|front|target|attack_mace_smash@24|Heavy steel-grey impact burst with blue-white sparks.|
|`fortify_steel_shine`|linger（ループ）|24|front|self|fortify_stance@22|Steel-blue light running along the edges of armor plates and a faint shining outline around the knight.|
|`guard_spark`|impact|10|front|self|on_hit_fortified@0|Blue-white sparks bouncing off a shield surface.|
|`armor_assemble_spawn`|main|20|front|self|spawn@0|Pieces of steel armor flying in with motion lines and blue sparks as they lock together.|

**効果音**：`attack_bash_01`、`buff_cast`、`unit_hit_02`、`unit_die`、`golem_spawn_03`、新規:重装鎧のガシャン足音

## G33 サンダー — SR・メイジ・機神・機巧

- 固有能力：**連鎖雷撃** ／ 入手：合成 ／ 素材鉱石：O12 蒼玉 ／ サイズ：medium ／ パレット：`#3d6fe0` `#c9a45b` `#e8f7ff` `#1b2a5a`

蒼玉を蓄電核にした雷の機巧人形。背中のコイル塔に雷を溜め、指先から放つ雷撃が最初の敵から次の敵へ、さらに次へと跳ね回る（連鎖雷撃）。

**攻撃の流れ**（beam／line／発生:weapon／中距離（約120px）。最前列の敵→最大2体へ連鎖）

- 背のコイル塔に青白い雷が溜まり、指先を突き出すと稲妻が最前列の敵を撃ち、そこから次の敵、さらに次の敵へ跳ねる（連鎖ごとに少し細くなる）。
- タイミング：0〜22f コイル塔の輪が回転し放電音／28f 主雷撃命中（ロジック28f）／31f 1回目の連鎖／34f 2回目の連鎖／35〜45f 指先から煙

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Coil rings rotate slowly, small arcs crackle between them, the automaton's head ticks and tilts.|
|`walk`|24|○||Precise mechanical steps with tiny joint ticks, coat-tail plates swaying.|
|`attack_chain_lightning`|45||28,31,34|Coil rings spin fast and fill with lightning (0-22), thrusts one hand forward with fingers spread, main bolt hits at 28, chain jumps at 31 and 34, flicks smoking fingertips (35-45).|
|`hurt`|12|||Short-circuit jitter, sparks pop from joints, lens eye flickers.|
|`death`|36|||Sparks fizzle, the coil spire tilts and collapses, joints lock up and the automaton slumps forward as the lens eye goes dark.|
|`spawn`|30|||Stands motionless, then the lens eye powers on, rings start spinning with a crackle and it bows mechanically (0-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`coil_charge`|charge|22|back|self|attack_chain_lightning@0|Three sapphire rings on a coil spire spinning with crackling blue-white electricity building up.|
|`lightning_bolt_main`|main|8|front|weapon|attack_chain_lightning@28|Jagged bright blue-white lightning bolt from fingertips to a target.|
|`chain_arc_jump`|main|8|front|target|attack_chain_lightning@31,attack_chain_lightning@34|Thinner jagged lightning arc jumping from one target to the next one behind it.|
|`lightning_hit_flash`|impact|10|front|target|attack_chain_lightning@28,attack_chain_lightning@31,attack_chain_lightning@34|White-blue electric starburst with small zigzag sparks.|

**効果音**：`magic_cast_lightning`、`magic_hit_lightning`、`unit_hit_03`、`unit_die`、`golem_spawn_01`

## G34 ブラッド — SR・戦士・剣士

- 固有能力：**吸血** ／ 入手：合成 ／ 素材鉱石：O11 紅玉 ／ サイズ：medium ／ パレット：`#e0445a` `#3a0f1e` `#d8d8e0` `#8a1f33`

紅玉の深紅に魅入られた吸血の剣士。紅玉の魔剣は斬った相手の生命力を赤い光の粒として吸い上げ、持ち主の傷を癒やす（吸血）。夜会の貴公子のような所作の剣士。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 紅玉の魔剣で優雅に斜めに斬り上げる。命中した敵から紅いきらめきの粒が流れ出し、剣士へ吸い込まれて傷が癒える（流血表現なし、宝石の光の粒で表す）。
- タイミング：0〜12f 剣をくるりと回して構える／22f 斬撃命中（ロジック22f）／24〜34f 光の粒が剣士へ流れ込む／35〜40f 前髪をかき上げる

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Twirls the ruby sabre lazily, coat tails sway, smirks and blinks.|
|`walk`|24|○||Unhurried noble stride, sabre resting on his shoulder, coat flowing.|
|`attack_crimson_slash`|40||22|Spins the sabre into a ready stance (0-12), slashes diagonally upward at 22, ruby glints stream from the target into him (24-34), brushes back his hair (35-40).|
|`hurt`|12|||Recoils, covers his face with the coat sleeve dramatically, recovers.|
|`death`|30|||Frame 1: he drops to one knee using the sabre as support, weakened. Frame 2: his body begins dissolving into small ruby-red bat silhouettes, lower half already scattered. Frame 3: only his head and shoulders remain, the rest a swirling cloud of bats. Frame 4: only a swirl of tiny ruby bats flying away, no human body parts remaining at all.|
|`spawn`|30|||A swirl of small ruby bat silhouettes gathers and forms him, coat flaring, sabre drawn (0-30).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`crimson_slash_arc`|main|12|front|weapon|attack_crimson_slash@20|Rising diagonal ruby-red crescent slash with a dark wine edge and glitter.|
|`life_drain_stream`|main|12|front|target|attack_crimson_slash@24|Stream of glowing ruby-red sparkle particles flowing from the target toward the swordsman (no blood, gem-like glints).|
|`lifesteal_heal_glow`|impact|14|front|self|attack_crimson_slash@34|Soft crimson glow enveloping the swordsman with rising rose-red sparkles.|
|`spawn_bat_swirl`|main|24|front|self|spawn@0|Swirl of tiny ruby-red bat-shaped silhouettes spiraling inward.|

**効果音**：`attack_slash_02`、`attack_slash_03`、`unit_hit_02`、`unit_die`、`golem_spawn_02`、新規:生命力を吸う「シュワァ」

## G35 プリズム — SR・支援・美少女・アイドル

- 固有能力：**属性耐性付与** ／ 入手：合成 ／ 素材鉱石：O28 時空晶 ／ サイズ：medium ／ パレット：`#7af0ff` `#ff9ad5` `#fff27a` `#ffffff`

光を七色に分ける時空晶のプリズムから生まれたステージアイドル。プリズムのペンライトを振ると虹色のスポットライトが仲間を照らし、炎・氷・雷などの属性への耐性の膜を与える（属性耐性付与）。攻撃はプリズムの虹ビーム。

**攻撃の流れ**（beam／single／発生:weapon／中距離（約80px））

- ペンライトを振り抜いて決めポーズ、先端のプリズムから細い虹色のビームが一直線に敵を撃つ。
- タイミング：0〜12f ステップ＆ターン／20f ビーム命中（ロジック20f）／21〜36f ウインクでポーズ
- 能力演出 `buff_spotlight`（出撃時と以後15秒ごと（周囲に属性耐性付与））：くるっと回ってペンライトを空へ向けると、上空から虹色のスポットライトが範囲内の味方を順に照らし、味方の体に虹色の薄い膜がまとう。 — 24f ペンライトを空へ、28〜44f スポットライトが味方を照らす、36f 付与

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||A small idol dance loop: side step, penlight sway, hip-free cute bounce, wink at frame 18.|
|`walk`|24|○||Skippy dance-walk with penlight waving, hair bouncing.|
|`attack_prism_beam`|36||20|Frame 1: she spins once and raises the penlight. Frame 2: she points the penlight forward, a wide rainbow beam blast erupting from its tip toward the right, beam edges soft and glowing, fading gently into transparency with no hard edges. Frame 3: the rainbow beam at full power, a bright cone of soft light streaming rightward, she braces with both hands on the penlight. Frame 4: beam gone, she winks and strikes a cute ending pose. The beam is always soft-edged glowing light, never a solid opaque shape.|
|`buff_spotlight`|48|||Frame 1: she twirls and points the penlight to the sky. Frame 2: a soft cone of golden-white light shines down on her from above like a stage spotlight, its edges faint and diffuse, blending smoothly into the background, sparkling dust motes inside the light. Frame 3: she poses happily inside the gentle spotlight glow, light soft and semi-transparent, no hard edges, no panel shape. Frame 4: the light fades out completely, she finishes with a heart-shaped hand gesture. The spotlight is always a faint diffuse glow, never an opaque trapezoid panel.|
|`hurt`|12|||Stumbles mid-dance, tiara slips, she fixes it with a determined pout.|
|`death`|30|||Idol's final curtain. Frame 1: waving goodbye to the audience. Frame 2: body beginning to sparkle and dissolve at the edges. Frame 3: half dissolved into rainbow sparkles, torso fragmenting. Frame 4: only a cloud of rainbow sparkles remaining, no standing figure. The sequence must end fully dispersed; never return to a normal standing pose in frame 4.|
|`spawn`|36|||Frame 1: a burst of rainbow sparkles with no character yet. Frame 2: she materializes inside the sparkles in a crouched compact pose, semi-transparent. Frame 3: she stands fully formed at normal size, sparkles dissipating around her. Frame 4: she hops once in place at the same normal size, landing in her idol pose. Her body size stays consistent across all frames, no jumping scale changes.|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`prism_beam`|main|16|front|weapon|attack_prism_beam@18|A thick powerful horizontal beam of light with clearly separated parallel rainbow bands (red, orange, yellow, green, blue, violet stripes visibly layered along the beam) around a brilliant white-hot core, prismatic sparkles and luminous mist trailing around it. The rainbow stripes must be visibly distinct, never a uniform pink-white mass.|
|`prism_beam_hit`|impact|12|front|target|attack_prism_beam@20|Small rainbow starburst with prism shards.|
|`rainbow_spotlight`|main|24|sky|sky_above_target|buff_spotlight@28|A cone of rainbow stage spotlight shining down from above onto an ally, sparkles floating in the light.|
|`resist_film_aura`|linger（ループ）|24|front|target|buff_spotlight@36|Thin iridescent soap-bubble-like film shimmering around an ally.|
|`spawn_prism_flash`|impact|20|front|self|spawn@0|Bright white flash splitting into radiating rainbow beams.|

**効果音**：`buff_cast`、`attack_magic`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:キラキラした歓声風シンセ

## G36 フォレスト — SR・ヒーラー・美少女・メイド

- 固有能力：**単体大回復** ／ 入手：合成 ／ 素材鉱石：O17 精霊石 ／ サイズ：medium ／ パレット：`#8ff0a0` `#3b7d4a` `#fff3d6` `#ffa8c8`

精霊石の森の庭園に仕える、元気な庭師メイド。大きなじょうろで傷ついた仲間ひとりに命の水をたっぷり注ぐと、足元から大輪の花が咲いて大きく回復する（単体大回復）。

**攻撃の流れ**（heal／ally／発生:ground／中距離（約100px）。味方1体に大回復）

- じょうろを両手で大きく振り、光る命の水を弧を描いて味方の足元へ注ぐ。地面から大輪の花がぐんぐん咲き開き、花の光が仲間を包み込んで花びらが舞い上がる。
- タイミング：0〜18f じょうろを振りかぶる／20〜34f 水が弧を描いて届く／36f 大輪が咲き回復（ロジック36f）／37〜54f 花びらが舞い、両手でガッツポーズ

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Hums while watering a tiny sprout at her feet, twin tails bounce, smiles.|
|`walk`|24|○||Brisk cheerful steps, watering can swinging in one hand.|
|`heal_bloom_shower`|54||36|Swings the watering can back (0-18), pours a glowing arc of water toward the ally (20-34), a giant flower bursts into bloom under them at 36, she cheers with both fists (37-54).|
|`hurt`|12|||Splashes herself with water, startled 'eep' face, shakes it off.|
|`death`|30|||Sits down tiredly and smiles, then her figure scatters into flower petals blown away.|
|`spawn`|36|||A big flower bud grows from the ground and opens; she hops out of the center (0-36).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`watering_arc_stream`|main|16|front|weapon|heal_bloom_shower@20|Arc of glowing mint water droplets pouring from a rose spout in a long curve.|
|`giant_bloom_heal`|impact|30|ground|ground_target|heal_bloom_shower@34|A huge pink-and-white flower blooming open from the ground under an ally, petals unfolding, soft green-gold light rising.|
|`petal_rise_sparkles`|linger|24|front|target|heal_bloom_shower@40|Pink petals and green leaf sparkles spiraling upward around an ally.|
|`spawn_bud_bloom`|main|24|ground|self|spawn@0|Flower bud growing up from the ground and opening wide.|

**効果音**：`heal_cast`、`magic_hit_nature`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:じょうろの水音

## G37 グレイシャー — SSR・タンク・獣

- 固有能力：**被弾時鈍足** ／ 入手：合成 ／ 素材鉱石：O10 水晶 ／ サイズ：large ／ パレット：`#bfe9ff` `#eaf6ff` `#5aa0d0` `#7a6a5a`

氷河の水晶から生まれた巨大なマンモス。背と頭を覆う水晶の氷殻は、殴りかかった敵の手足を凍てつかせて鈍らせる（被弾時鈍足）。攻撃は水晶の牙で地面ごと氷柱を突き上げる。

**攻撃の流れ**（melee／single／発生:weapon／近距離（約40px））

- 頭を大きく振り上げ、水晶の牙を地面へ突き立てると、敵の足元から氷柱が突き上がる。
- タイミング：0〜20f 鼻を上げて頭を振りかぶる／30f 牙が地面に刺さり氷柱命中（ロジック30f）／31〜48f 頭を上げて鼻を鳴らす
- 能力演出 `frost_retaliation`（被弾時（攻撃者を鈍足に））：殴られた瞬間に水晶の氷殻が青白く光り、冷気の衝撃が攻撃者へ弾けて足元を凍らせる。 — 0f 氷殻フラッシュ、6f 冷気が攻撃者に到達

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|30|○||Trunk sways and curls, ears flap slowly, frosty breath puffs at frame 20, icicles glint.|
|`walk`|30|○||Slow heavy stomping walk, fur swaying, frost footprints left behind.|
|`attack_tusk_upheave`|48||30|Raises the trunk and swings the head back (0-20), drives the crystal tusks into the ground at 30 sending ice spikes up under the enemy, lifts its head and trumpets (31-48).|
|`frost_retaliation`|18|||When struck: the ice shell flashes pale blue (0-4), a cold burst pushes out toward the attacker (6), mammoth snorts.|
|`hurt`|14|||Rears slightly with a low trumpet, fur ruffles, icicles fall.|
|`death`|45|||Kneels down slowly, frost spreads over its body until it becomes an ice statue, then the statue crumbles into snow and crystals.|
|`spawn`|45|||A wall of glacier ice cracks open and the mammoth pushes through it, shaking off snow and trumpeting (0-45).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`tusk_ice_spikes`|impact|24|ground|ground_target|attack_tusk_upheave@30|Cluster of sharp ice-crystal spikes thrusting up from the ground, then shattering into frost.|
|`frost_retaliation_burst`|impact|14|front|self|frost_retaliation@0|Pale-blue cold shockwave bursting from an icy shell with snowflakes.|
|`slowed_frost_debuff`|linger（ループ）|24|front|target|frost_retaliation@6|Frost crawling up an enemy's legs with small ice crystals and slow-moving cold mist.|
|`frost_footprints`|linger（ループ）|30|ground|self|walk@0|Round icy footprints on the ground that frost over and fade.|
|`spawn_glacier_break`|impact|30|front|self|spawn@0|Glacier ice wall cracking and bursting into ice blocks and snow.|

**効果音**：`magic_hit_ice`、`attack_bash_03`、`magic_cast_ice`、`unit_hit_02`、`unit_die`、`golem_spawn_03`、新規:マンモスの鳴き声（パオォ）

## G38 フェニックス — SSR・戦士・神鳥

- 固有能力：**一度復活** ／ 入手：合成 ／ 素材鉱石：O18 竜晶石 ／ サイズ：large ／ パレット：`#ff8a3c` `#ffd23c` `#c4471c` `#fff2dc`

竜晶石の芯に灯った不滅の火から生まれた不死鳥。炎の翼で急降下して敵を焼き斬る。一度倒れても、灰の中の竜晶核が脈打ち、火柱とともに燃え上がって蘇る（一度復活）。

**攻撃の流れ**（melee／single／発生:self／近距離（約40px）。低空から急降下）

- 高度を上げて翼をたたみ、炎の尾を引いて敵へ急降下、炎をまとった爪で斬り裂いてから再び舞い上がる。
- タイミング：0〜18f 上昇して翼をたたむ／20〜28f 急降下／30f 命中（ロジック30f）／31〜48f 羽ばたいて元の高度へ
- 能力演出 `rebirth`（HPが0になった1回目（復活））：death_to_ashes で灰の山になり、灰の中で竜晶核が3回脈打つ。火柱が立ち上がって不死鳥が羽ばたき出て、炎の衝撃輪が広がる。2回目の撃破は death_final。 — rebirth 0〜30f 核の脈動、36f 火柱、48f 不死鳥出現、52f 衝撃輪

**モーション（8）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle_hover`|24|○||Hovers just above the lane with slow graceful wing beats, tail feathers flowing like flames, embers falling.|
|`fly`|24|○||Flies forward low over the lane, wings sweeping, long tail streaming behind.|
|`attack_flame_dive`|48||30|Rises and folds its wings (0-18), dives at the enemy trailing fire (20-28), slashes with flaming talons at 30, beats its wings to climb back (31-48).|
|`hurt`|14|||Feathers ruffle, a burst of embers, it wobbles in the air.|
|`death_to_ashes`|36|||First defeat: cries out, flames die down, the bird crumples to the ground and turns into a pile of grey ash with a glowing crystal core.|
|`rebirth`|60|||The core in the ashes pulses three times (0-30), a pillar of fire erupts (36), the phoenix bursts out spreading its wings (48) with a fiery shockwave (52), returns to hover (52-60).|
|`death_final`|36|||Second defeat: the flames fade softly, it turns into drifting glowing feathers that rise and vanish.|
|`spawn`|40|||A burst of flame on the lane opens like a flower and the phoenix rises out of it with a cry (0-40).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`dive_flame_trail`|main|12|back|self|attack_flame_dive@20|Thick streak of fire trailing behind a diving bird.|
|`dive_impact_flare`|impact|20|front|target|attack_flame_dive@30|Fiery claw-slash flare with sparks and a burst of flame.|
|`ash_pile_ember`|linger（ループ）|30|ground|self|death_to_ashes@30|Pile of grey ash with a glowing orange crystal core pulsing inside.|
|`rebirth_flame_pillar`|main|30|front|self|rebirth@36|Tall roaring pillar of orange-gold fire shooting up from the ground.|
|`rebirth_shockwave`|impact|20|ground|self|rebirth@52|Ring of fire expanding outward along the ground with feathers of flame.|
|`ember_feather_particles`|linger（ループ）|24|back|self|idle_hover@0|Small glowing feathers and embers drifting down.|

**効果音**：`breath_fire`、`magic_hit_fire`、`rebirth`、`unit_hit_02`、`unit_die`、`golem_spawn_03`、新規:不死鳥の鳴き声

## G39 ルナセージ — SSR・ヒーラー・美少女・メイド

- 固有能力：**範囲継続回復** ／ 入手：合成 ／ 素材鉱石：O23 月光石 ／ サイズ：medium ／ パレット：`#dfe6ff` `#2b2f6b` `#c8b8ff` `#f6e7a8`

月の宮殿に仕えるメイド長にして、癒しの賢者。ムーンの歌声とフォレストの献身を受け継いだ合成体。三日月の燭台杖を床に立てると夜空色の月光の結界が広がり、範囲内の仲間を長い時間癒やし続ける（範囲継続回復）。

**攻撃の流れ**（heal／allies／発生:ground／中距離（約100px）。範囲（幅約140px）の味方に継続回復）

- 燭台杖を掲げて3本のろうそくに月の火を灯し、杖の石突きで床をトンと打つ。足元から三日月の紋章と夜空色の結界が地面に広がり、範囲内の味方に月光の粒が立ちのぼり続ける。
- タイミング：0〜24f 燭台に火が灯る／30f 床を打つ／36f 結界展開・回復開始（ロジック36f）／37〜60f 一礼して結界を維持

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Refined posture with the candelabra staff at her side, candle flames flicker, capelet stirs, a gentle smile and slow blink.|
|`walk`|24|○||Graceful gliding walk, long skirt flowing, candles leaving faint light trails.|
|`heal_moon_sanctum`|60||36|Raises the staff and the three candles light one by one (0-24), taps the staff on the ground at 30, a crescent sigil and night-sky field spread at 36, she curtsies and holds the field (37-60).|
|`hurt`|12|||Candles gutter, she steadies the staff with both hands, composed.|
|`death`|36|||Curtsies one last time, the candles go out one by one, and she dissolves into moonlight petals.|
|`spawn`|45|||A doorway of moonlight opens on the lane (0-15), she steps out (15-35) and curtsies (35-45).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`candelabra_light_up`|charge|24|front|weapon|heal_moon_sanctum@0|Three small lavender moon flames igniting one by one on a crescent candelabra.|
|`moon_sanctum_field`|linger（ループ）|48|ground|ground_target|heal_moon_sanctum@36|A wide ellipse on the ground filled with night-sky blue and tiny stars, a glowing crescent sigil in the center, softly rotating.|
|`moonlight_motes`|linger（ループ）|24|front|ground_target|heal_moon_sanctum@36|Soft pale moonlight motes rising slowly from the ground across the field.|
|`regen_ally_glow`|linger（ループ）|24|front|target|heal_moon_sanctum@36|Gentle lavender outline glow around an ally with a small crescent spark above.|
|`spawn_moon_door`|main|30|front|self|spawn@0|Arched doorway of moonlight opening, then fading.|

**効果音**：`heal_cast`、`magic_cast_holy`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:燭台の澄んだベル

## G40 ソーラーガード — SSR・タンク・騎士

- 固有能力：**周囲を守る** ／ 入手：合成 ／ 素材鉱石：O24 太陽石 ／ サイズ：large ／ パレット：`#ffd23c` `#ffffff` `#d1462f` `#c98a1c`

太陽石の盾を掲げる日輪の聖騎士。アダマンの不動とサンの陽光を受け継いだ合成体。盾から放つ日輪の結界で周囲の味方を包み、味方への攻撃に割って入って盾で受け止める（周囲を守る）。

**攻撃の流れ**（melee／single／発生:weapon／密着（約30px））

- 盾で敵の攻撃をいなしてから短剣のように幅広の剣で突き上げ、陽光の火花を散らす。
- タイミング：0〜12f 盾を前に出して踏み込む／24f 剣で斬り上げ命中（ロジック24f）／25〜40f 盾を構え直す
- 能力演出 `sun_aegis_raise`（出撃時と以後15秒ごと（周囲の味方を守る結界））：盾を天に掲げると日輪が輝き、黄金の半球結界が周囲（半径約90px）を包む。結界内の味方が狙われると騎士が割り込んで盾で受ける。 — sun_aegis_raise 30f 結界展開／guard_intercept 0f で前方へ滑り込み、8f で受け止めフラッシュ

**モーション（8）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Stands tall with the shield on his arm, cape flowing, sunstone glints, determined glance forward.|
|`walk`|24|○||Brave march, shield raised, cape billowing behind.|
|`attack_sun_strike`|40||24|Advances behind the shield (0-12), swings the sword upward from behind it hitting at 24 with sun sparks, shield back up (25-40).|
|`sun_aegis_raise`|54|||Raises the sunburst shield high over his head (0-24), it blazes and a golden dome expands around allies at 30, plants his feet and holds (30-54).|
|`guard_intercept`|20|||Slides forward in front of an ally with the shield up, takes the hit at 8 with a flash, steadies.|
|`hurt`|12|||Grits teeth, pushed back a step, cape whips.|
|`death`|40|||Drops to one knee, the sun on the shield dims like a sunset, he bows his head and fades into warm light.|
|`spawn`|45|||A sunrise glow rises behind the lane (0-20), he leaps in and lands with the shield raised (20-45).|

**演出（4）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`sun_strike_flare`|impact|14|front|target|attack_sun_strike@24|Golden rising slash flare with sun-ray sparks.|
|`sun_dome_barrier`|linger（ループ）|30|front|self|sun_aegis_raise@30|Large translucent golden hemisphere dome with radiating sun-ray lines, gently pulsing.|
|`intercept_flash`|impact|12|front|self|guard_intercept@8|Bright gold flash on a shield face with light rays and sparks.|
|`spawn_sunrise`|main|30|back|self|spawn@0|Half sun rising behind with warm rays sweeping outward.|

**効果音**：`attack_bash_02`、`attack_slash_01`、`magic_cast_holy`、`buff_cast`、`unit_hit_02`、`unit_die`、`golem_spawn_03`

## G41 アストラル — SSR・メイジ・魔導師

- 固有能力：**星落とし** ／ 入手：合成 ／ 素材鉱石：O22 星鉄 ／ サイズ：medium ／ パレット：`#9aa6ff` `#1c2350` `#f4e3a1` `#ffffff`

星鉄の天体観測儀から生まれた星詠みの魔導師。白い仮面の奥で星の運行を読み、天球儀の杖で夜空に星座陣を描いて、星鉄の隕石を敵陣へ呼び落とす（星落とし）。

**攻撃の流れ**（aoe／area／発生:sky／長めの中距離（約120px）。着弾点の半径約60px）

- 杖を掲げると敵陣の上空に星座の魔法陣が描かれ、そこから星鉄の隕石が尾を引いて斜めに落下。着弾でクレーターと星屑の爆発、しばらく星のかけらが地面で瞬く。
- タイミング：0〜24f 天球儀が回り星座陣を描く／30f 隕石出現／30〜44f 落下／46f 着弾（ロジック46f）／47〜60f 杖を下ろす

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Floats slightly, planets orbit, the armillary sphere on the staff rotates, robe hem ripples like the night sky.|
|`walk`|24|○||Drifts forward with slow, measured steps hidden under the robe, orbiting planets following.|
|`attack_star_fall`|60||46|Raises the staff and the armillary spins, drawing a constellation circle in the sky (0-24), points the staff down at the enemy at 30, a meteor falls (30-44) and strikes at 46, lowers the staff (47-60).|
|`hurt`|12|||Orbiting planets scatter wide then return, robe recoils.|
|`death`|40|||Stardust dissolution in four gradual stages with clearly shrinking silhouette height. Frame 1: she stands at full height, dimming, small cracks of starlight appearing across her body. Frame 2: her upper body begins dissolving into drifting stardust particles, she slumps forward to a clearly lower bowing pose, edges turning translucent. Frame 3: only her lower half remains solid at half height, the torso fully scattered into a cloud of stardust above it. Frame 4: only her empty robe and a few faint star sparks lie flat on the ground, no standing figure at all. Each frame must be visibly shorter and more dissolved than the previous one: full height, bowing, half-dissolved, empty robe. Never jump directly from standing to the robe pile.|
|`spawn`|45|||Lines of light connect stars in the air into a constellation of a figure (0-30), which fills in to become the mage (30-45).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`star_sigil_charge`|charge|30|sky|sky_above_target|attack_star_fall@0|A circular constellation magic sigil drawn by connecting glowing stars, rotating slowly high above the battlefield (abstract shapes, no letters).|
|`meteor_descent`|main（ループ）|16|sky|sky_above_target|attack_star_fall@30|A star-iron meteor with a glowing white-gold head and a long periwinkle tail falling diagonally from the upper right toward the ground.|
|`meteor_impact_crater`|impact|28|front|ground_target|attack_star_fall@46|Meteor striking the ground: big star-shaped flash, debris, a shock ring and a glowing crater.|
|`star_shard_scatter`|linger|30|ground|ground_target|attack_star_fall@48|Small glittering star shards scattered on the ground twinkling and fading.|
|`spawn_constellation`|main|30|front|self|spawn@0|Stars appearing and connecting with thin light lines into a humanoid outline.|

**効果音**：`magic_cast_star`、`magic_hit_star`、`unit_hit_01`、`unit_die`、`golem_spawn_02`

## G42 エクリプス — UR・アサシン・剣士

- 固有能力：**防御無視初撃** ／ 入手：合成 ／ 素材鉱石：O25 深淵晶 ／ サイズ：medium ／ パレット：`#4b2a6a` `#11101a` `#ffcc4a` `#d6c8ff`

日蝕の瞬間に深淵晶から生まれた伝説の剣聖。黒い太陽を思わせる鞘から放つ居合の初撃は光そのものを断ち、どんな防御も無視して斬り裂く（防御無視初撃）。スター（流星）とアストラル（星）の系譜を継ぐ。

**攻撃の流れ**（melee／single／発生:weapon／初撃は約80px先まで瞬間移動して斬る／通常は密着）

- 初撃：鞘に手をかけて静止すると背後の空に黒い日輪（日蝕）が現れ周囲が暗くなる。一瞬で姿が消え、金の一閃が敵を貫いて敵の背後に現れる。敵の防御の光殻が割れる演出（防御無視）。通常：紫の横一閃。
- タイミング：eclipse_iai: 0〜30f 居合の構え・日蝕出現と周囲暗転／34f 消える／40f 一閃命中（ロジック40f）／41〜60f 敵の背後で納刀、暗転解除。通常 slash: 14f 命中

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Stands still with a hand resting on the sheathed hilt, coat hem and hair tail flutter, gold eye glints.|
|`walk`|24|○||Calm, unhurried walk, coat flowing, never breaking posture.|
|`attack_eclipse_iai`|60||40|Lowers into an iai stance gripping the hilt as a black eclipse ring appears in the sky behind him and the area dims (0-30), vanishes at 34, a single golden flash cuts through the target at 40, he reappears behind it and slowly resheathes the sword (41-60) as the light returns.|
|`attack_slash`|30||14|Iai draw-slash. Frame 1: crouched low iai stance, hand gripping the hilt, sword sheathed. Frame 2: the blade half-drawn, torso twisting into the draw. Frame 3: the blade fully extended in a wide horizontal slash, body rotated forward with the arm stretched, the long sword clearly visible. Frame 4: standing recovered, blade resheathed. Every frame must have a clearly different silhouette showing the drawing and swinging of the sword.|
|`hurt`|12|||Sharp hit reaction. Frame 1: neutral stance. Frame 2: jerked sideways by the impact, coat whipping violently, body twisted. Frame 3: maximum recoil bent away, one foot sliding back. Frame 4: recovering upright, narrowing eyes. The recoil must be a large unmistakable motion, not a subtle shift.|
|`death`|40|||Plants the sheathed sword and kneels, closes his eyes, and fades into an eclipse shadow that dissolves.|
|`spawn`|48|||An eclipse ring appears high in the sky (0-16), he falls through it as a dark streak (16-32) and lands silently in iai stance (32-48).|

**演出（7）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`eclipse_ring_charge`|charge|30|sky|self|attack_eclipse_iai@0|A black sun disk with a blazing golden corona ring appearing in the sky behind a swordsman.|
|`eclipse_darkness_vignette`|main|40|back|self|attack_eclipse_iai@8|Soft violet-black darkness spreading over the local area like an eclipse, then lifting (overlay, semi-transparent).|
|`afterimage_vanish`|main|8|front|self|attack_eclipse_iai@34|Figure breaking into violet-black afterimage slices and vanishing.|
|`iai_flash_line`|main|12|front|target|attack_eclipse_iai@40|One perfectly straight, thin golden line of light slicing horizontally across the target and far beyond, with a bright flare.|
|`defense_ignore_shatter`|impact|18|front|target|attack_eclipse_iai@42|A translucent protective shell around the target cracking along the cut line and shattering into gold-edged shards.|
|`violet_slash_arc`|impact|10|front|weapon|attack_slash@14|Thin violet crescent slash with gold glints.|
|`spawn_eclipse_fall`|main|30|sky|self|spawn@0|Eclipse ring in the sky with a dark streak falling straight down from it.|

**効果音**：`attack_slash_03`、`magic_cast_void`、`magic_hit_void`、`unit_hit_03`、`unit_die`、`boss_appear`、新規:抜刀「チャキ」→無音の溜め→一閃

## G43 タイタン — UR・タンク・巨神ゴーレム

- 固有能力：**巨大バリア** ／ 入手：合成 ／ 素材鉱石：O29 神鋼 ／ サイズ：huge ／ パレット：`#d6dde6` `#7d8aa0` `#6fd0ff` `#e8c56a`

神鋼で鍛えられた神話の巨神ゴーレム。ゴーレムという種族の到達点であり、月と太陽（ムーン×サン）の加護で動く。両腕の神鋼の大盾を打ち合わせると、戦場を覆う巨大な半球バリアが展開され全軍を守る（巨大バリア）。

**攻撃の流れ**（melee／single／発生:weapon／近距離（約40px））

- 片腕の大盾を振り上げ、神鋼の重みで敵へ叩きつける。地面に衝撃の波紋が走る。
- タイミング：0〜20f 盾を振り上げる／34f 命中（ロジック34f）・地面の衝撃輪／35〜54f 盾を戻す
- 能力演出 `giant_barrier_deploy`（出撃時と以後20秒ごと（巨大バリア））：両腕の盾を胸の前で打ち合わせ、地面に叩きつける。足元から巨大な半透明の半球バリアが立ち上がり、自軍の広い範囲（半径約160px）を覆う。被弾時は表面に波紋、時間切れや破壊時は光の破片になって割れる。 — giant_barrier_deploy 24f 盾を打ち合わせ、40f 地面へ、44〜60f ドームが立ち上がる、60f 付与

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|36|○||Almost motionless like a temple: rune lines pulse with azure light, the visor eye brightens and dims, small dust falls from its shoulders.|
|`walk`|36|○||Extremely slow, earth-shaking steps with screen tremor, pillar legs grinding, rune lines flaring at each footfall (frames 10 and 28).|
|`attack_titan_slam`|54||34|Raises one shield arm high (0-20), slams it down at 34 sending a shock ripple through the ground, lifts it back (35-54).|
|`giant_barrier_deploy`|72|||Brings both shields together in front of the chest with a clang at 24, raises them and drives them into the ground at 40, a giant dome rises from the earth (44-60), stands guard (60-72).|
|`hurt`|16|||A slight shudder, rune lines flicker, dust falls.|
|`death`|60|||Rune lines go dark one by one, the titan kneels, and its body crumbles like ancient temple ruins, pillars toppling in sequence, leaving rubble and dust.|
|`spawn`|60|||Stone pillars and steel blocks fall from the sky and stack into the titan's form (0-44), rune lines ignite, visor eye opens (44-60).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`titan_slam_shockwave`|impact|24|ground|target|attack_titan_slam@34|Heavy circular shockwave ripple across the ground with debris and azure sparks.|
|`giant_barrier_dome`|linger（ループ）|48|front|self|giant_barrier_deploy@44|Huge translucent azure hemisphere dome covering a wide area, faint hexagon and temple-ornament patterns drifting across its surface.|
|`barrier_hit_ripple`|impact|12|front|target|on_barrier_hit@0|Ripple rings spreading across a curved translucent barrier surface at a point.|
|`barrier_shatter`|impact|24|front|self|on_barrier_end@0|Large dome cracking into many glowing azure panels that fall and fade.|
|`footstep_quake`|linger|16|ground|self|walk@10,walk@28|Ground crack lines and dust bursting from under a giant foot.|
|`spawn_pillar_assembly`|main|44|front|self|spawn@0|Stone pillars and steel blocks dropping from the sky with motion trails and stacking with dust bursts.|

**効果音**：`attack_bash_03`、`magic_cast_earth`、`magic_hit_earth`、`buff_cast`、`unit_hit_02`、`unit_die`、`boss_appear`、新規:巨大バリアの低いうなり（ループ）

## G44 クロノス — UR・支援・美少女・メイド

- 固有能力：**味方攻撃間隔短縮** ／ 入手：合成 ／ 素材鉱石：O28 時空晶 ／ サイズ：medium ／ パレット：`#7af0ff` `#1d1f2b` `#d8b25a` `#ffffff`

時空晶の歯車から生まれた、時を司るメイド。懐中時計の竜頭を回すと背後に巨大な時計盤が浮かび、仲間の「時」が早まって攻撃の間隔が短くなる（味方攻撃間隔短縮）。攻撃は時計の針を刃にして投げ放つ。アダマンの不動の時間とソーラーガードの日輪（日時計）を受け継ぐ。

**攻撃の流れ**（projectile／single／発生:projectile／中距離（約80px））

- 指の間に時計の長針・短針の形の刃を3本出し、スカートを翻さずに一回転して投げ放つ。刃は時計回りに回転しながら敵に刺さり、カチリと時を刻む音と共に光る。
- タイミング：0〜14f 針刃を指に構える／24f 投擲・命中（ロジック24f、3本はほぼ同時）／25〜40f 懐中時計を確認する仕草
- 能力演出 `buff_time_accel`（出撃時と以後15秒ごと（味方攻撃間隔短縮））：懐中時計の竜頭を回すと、背後に巨大な時計盤が浮かび針が高速で回る。範囲内の味方の足元にシアンの時計輪が現れて速く回転し続ける。 — 20f 竜頭を回す、24〜44f 時計盤、40f 付与

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|24|○||Checks the pocket watch, the gear halo turns steadily, the second hand ticks; she closes the watch with a click at frame 20.|
|`walk`|24|○||Precise, perfectly timed steps, gear halo turning with each step.|
|`attack_clockhand_throw`|40||24|Produces three clock-hand blades between her fingers (0-14), turns and throws them at 24, glances at her pocket watch (25-40).|
|`buff_time_accel`|60|||Frame 1: she raises her pocket watch high, standing at normal size. Frame 2: she turns the watch crown at the same normal body size, a faint glowing clock face shimmering behind her. Frame 3: clock hands spin rapidly behind her, she stands at the same normal size. Frame 4: she snaps the watch shut and curtsies, still the same size. Her body size and scale must stay identical in all four frames; never shrink or grow between frames.|
|`hurt`|12|||The gear halo jitters and skips a tick, she steadies herself.|
|`death`|40|||Time-stop dissolution in four gradual stages with clearly shrinking silhouette height. Frame 1: she stands frozen mid-motion at full height, colors desaturating, small cracks appearing on her arms. Frame 2: cracks spread across her whole body, pieces flaking off, she slumps down to a kneeling pose, clearly lower than frame 1. Frame 3: her torso half-collapsed into floating gears and clock parts at half height, head bowed to the ground, only her lower body still standing. Frame 4: only a three-dimensional scattered pile of chunky brass gears, curved springs, clock hands and broken porcelain pieces on the ground, with overlapping parts at different heights, warm gold rim highlights and a faint cyan time-magic glow in the cracks; it must read as solid voluminous rubble, not a thin flat stain or smear, and no standing figure at all. Each frame must be visibly shorter and more collapsed than the previous one: full height, kneeling, half-collapsed, voluminous rubble pile. Never jump directly from standing to rubble.|
|`spawn`|48|||A giant clock face appears on the lane, its hands spin to twelve (0-30), and she steps out from its center with a curtsy (30-48).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`clockhand_blade_projectile`|main（ループ）|10|front|projectile|attack_clockhand_throw@24|Three golden clock-hand shaped blades spinning clockwise as they fly, cyan light trails.|
|`clockhand_hit`|impact|14|front|target|attack_clockhand_throw@24|Clock hands sticking into the target with a small cyan clock-dial flash.|
|`giant_clock_face`|main|44|back|self|buff_time_accel@24|A huge ornate golden clock face floating upright and facing the viewer directly (never tilted or foreshortened into an ellipse), with simple tick marks, two ornate hands spinning rapidly, glowing translucent gold light and sparkles around its rim.|
|`time_accel_aura`|linger（ループ）|24|ground|target|buff_time_accel@40|Cyan clock-dial ring with tick marks rotating quickly at an ally's feet.|
|`gear_particles`|linger（ループ）|24|front|self|idle@0|Small brass gears floating and turning around a figure.|
|`spawn_clock_gate`|main|30|front|self|spawn@0|Clock face hands spinning to the top and the dial opening like a door.|

**効果音**：`buff_cast`、`attack_arrow_01`、`magic_cast_star`、`unit_hit_01`、`unit_die`、`golem_spawn_02`、新規:秒針のチクタクが加速する音、新規:懐中時計を閉じる「カチリ」

## G45 アビス — UR・メイジ・悪魔

- 固有能力：**範囲弱体化** ／ 入手：合成 ／ 素材鉱石：O25 深淵晶 ／ サイズ：large ／ パレット：`#4b2a6a` `#1a0f26` `#d14cff` `#e8c56a`

深淵晶の底に君臨する魔王。ルナセージの月の癒やしとアストラルの星の理を反転させて生まれた。王笏を掲げると敵陣の地面に深淵の門が開き、黒紫の瘴気と影の鎖が範囲内の敵すべてにからみついて力を奪う（範囲弱体化）。

**攻撃の流れ**（aoe／area／発生:ground／広範囲（着弾点の幅約150px））

- 王笏を高く掲げて闇を溜め、振り下ろすと敵陣の地面に紫の魔法陣＝深淵の門が開く。門から黒紫の瘴気と影の触手が噴き上がって敵を打ち、範囲内の敵に影の鎖がからみつき、黒いオーラでうなだれた状態（弱体化）が続く。
- タイミング：0〜28f 王笏を掲げて闇を溜める（翼が開く）／36f 振り下ろし・門出現／44f 瘴気噴出（ロジック44f）／44〜56f 影の鎖がからむ／57〜66f 高笑いのポーズ

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|30|○||Stands regally, mantle sways like smoke, scepter orb swirls, wings fold and stretch slightly, a slow smug blink.|
|`walk`|30|○||Slow stately hover-walk, mantle trailing, each step leaving a wisp of shadow.|
|`attack_abyss_gate`|66||44|Abyss gate summon. Frame 1: raising the scepter high overhead, wings folded. Frame 2: wings spread wide, a dark orb gathering at the scepter tip. Frame 3: slamming the scepter downward, body leaning into the strike. Frame 4: standing recovered, scepter held upright in hand. The scepter must remain visibly in his hand in all four frames and the body scale must stay consistent across frames.|
|`hurt`|14|||A heavy recoil reaction in four frames with one continuous backward stagger. Frame 1: neutral battle stance. Frame 2: thrown visibly backward by the hit, torso and head tilted farther back, one leg stepping back, wings beginning to flare, face scowling in pain. Frame 3: the maximum backward bend and largest wing flare, almost losing balance, mantle whipping, staff still gripped; the pose must be clearly more recoiled than frame 2, never suddenly upright. Frame 4: recovering halfway upright but still settling into his stance. The wing membranes, especially the wing roots where they join the torso, must be completely solid opaque dark purple membrane in every frame: no holes, tears, gaps, negative-space crescents, missing patches, white patches or uncolored white areas between the wings and body. Armor pieces remain firmly attached. The staff keeps the same length and remains in his hand through all frames. The motion must read as a strong continuous backward stagger, not four unrelated standing poses.|
|`death`|48|||Laughs defiantly, then his body dissolves into abyss smoke that is sucked down into a shrinking portal on the ground.|
|`spawn`|60|||A violet abyss portal opens on the ground (0-16), the demon lord rises from it (16-44), spreads his wings and raises the scepter (44-60).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`scepter_dark_charge`|charge|28|front|weapon|attack_abyss_gate@0|Swirling black and magenta energy spiraling into a crystal orb on a scepter.|
|`abyss_gate_portal`|main（ループ）|36|ground|ground_target|attack_abyss_gate@36|Large violet magic circle on the ground (abstract runes, no letters) opening into a dark swirling abyss.|
|`miasma_tendrils`|impact|24|front|ground_target|attack_abyss_gate@44|Black-violet miasma and shadow tendrils erupting upward from the ground portal.|
|`weaken_debuff_chains`|linger（ループ）|24|front|target|attack_abyss_gate@48|Translucent violet shadow chains wrapped around an enemy with a dark drooping aura.|
|`spawn_abyss_portal`|main|44|ground|self|spawn@0|Abyss portal opening on the ground with violet light pillars, then closing.|

**効果音**：`magic_cast_void`、`magic_hit_void`、`boss_appear`、`unit_hit_03`、`unit_die`、新規:魔王の低い高笑い

## G46 セラフィム — UR・ヒーラー・美少女・アイドル

- 固有能力：**一度だけ味方復活** ／ 入手：合成 ／ 素材鉱石：O26 天界晶 ／ サイズ：medium ／ パレット：`#fff3b0` `#ffffff` `#ffc8e8` `#e8c56a`

天界晶から生まれた熾天使のアイドル。ヴォイド（虚無）とフェニックス（再生）の力を受け継ぎ、六枚の光の翼で天上のステージを舞う。歌声で仲間を癒やし、倒れた仲間を一度だけ天上の歌で光の中から呼び戻す（一度だけ味方復活）。

**攻撃の流れ**（heal／allies／発生:sky／中距離（約100px）。通常は味方1体、範囲に羽根の雨）

- 通常：天上の旋律を歌い、光の音符が味方に降りて傷を癒やす（羽根の雨が周囲にも舞う）。復活：倒れた味方の位置に天から光の柱が降り、六枚の翼を全開にして歌い上げると光の中から仲間が再構成されて戻ってくる（戦闘中1回）。
- タイミング：heal_hymn: 0〜18f 歌い出し／28f 回復（ロジック28f）／29〜45f。resurrection_aria: 0〜30f 翼を全開／36f 光の柱／64f 復活（ロジック64f）／65〜90f 余韻
- 能力演出 `resurrection_aria`（味方が倒れたとき、戦闘中1回（一度だけ味方復活））：天から光の柱が倒れた味方の場所へ降り、地面に天使の輪が広がる。光の粒が集まって味方の姿が戻り、白金に輝きながら立ち上がる。 — 36f 光の柱、48f 輪、64f 復活

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`hover_idle`|24|○||Floats a little above the ground, six wings flutter in a staggered rhythm, the star halo rotates, ribbons drift; gentle smile.|
|`fly`|24|○||Glides forward on light wing beats, skirts and ribbons flowing, feathers trailing.|
|`heal_hymn`|45||28|Frame 1: she holds the staff-mic up and begins singing, standing at full normal size facing three-quarter right. Frame 2: she sings with the mic raised high, same body size and same facing as frame 1. Frame 3: feathers rain gently as she sings, same size, same facing. Frame 4: she spins gently and finishes, same size throughout. Her body size and facing direction must stay consistent in all four frames; never shrink in the first frame.|
|`resurrection_aria`|90||64|Frame 1: she spreads her six wings wide, facing three-quarter right. Frame 2: she rises slightly, wings fully open in the same three-quarter right facing. Frame 3: she sings a soaring note facing the same direction, wings in the same spread position, same body size as frame 1. Frame 4: she lowers gently with a relieved smile, same facing and size. Her facing direction and body size must stay consistent in all four frames; never turn her back to the viewer; wings never flip to a rear view.|
|`hurt`|12|||Wings flinch inward, halo stars scatter briefly, she recovers with a brave smile.|
|`death`|45|||Folds her wings around herself and ascends slowly in a column of light, leaving falling feathers.|
|`spawn`|60|||A choir of light opens in the sky (0-20), she descends with all six wings spread (20-48) and strikes an idol pose (48-60).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`hymn_note_heal`|main|16|sky|sky_above_target|heal_hymn@22|Glowing white-gold note-shaped light (no letters) descending onto an ally and bursting softly.|
|`heal_feather_rain`|linger（ループ）|24|front|sky_above_target|heal_hymn@28|White feathers with gold tips drifting down over allies, sparkling.|
|`resurrection_light_pillar`|main|40|sky|sky_above_target|resurrection_aria@36|Tall pillar of brilliant white-gold light descending from the sky to the ground, feathers spiraling inside.|
|`revive_halo_ring`|main|24|ground|ground_target|resurrection_aria@48|Golden angel halo ring spreading on the ground at the base of a light pillar.|
|`revived_ally_glow`|impact|30|front|target|resurrection_aria@64|Light particles gathering into a silhouette that solidifies, with a radiant white-gold outline glow.|
|`spawn_heaven_light`|main|40|sky|self|spawn@0|Clouds parting with heavenly rays streaming down.|

**効果音**：`heal_cast`、`magic_cast_holy`、`magic_hit_holy`、`rebirth`、`unit_hit_01`、`unit_die`、新規:天上の合唱（短いコーラス）

## G47 ラグナロク — UR・戦士・悪魔

- 固有能力：**拠点特攻** ／ 入手：合成 ／ 素材鉱石：O21 ヒヒイロカネ ／ サイズ：large ／ パレット：`#ff5a2c` `#1f1212` `#ffb347` `#6a3a7a`

世界の終わりの黄昏を告げる魔将。フォレストとルナセージの生命と月を焼き尽くして生まれた。ヒヒイロカネの炎で鍛えた巨大な黄昏の大剣を担ぎ、敵拠点にたどり着くと空を黄昏色に染め、炎の大剣を城壁へ振り下ろして叩き割る（拠点特攻）。

**攻撃の流れ**（melee／single／発生:weapon／近距離（約45px）。敵拠点には専用技）

- 通常：大剣を肩から振り下ろし、炎の弧で斬る。敵拠点が射程内：跳び上がると戦場の空が黄昏色に染まり、大剣が巨大な炎の刃となって伸び、拠点へ縦一文字に叩きつけて爆炎と瓦礫を巻き上げる。
- タイミング：twilight_cleave: 0〜18f 振りかぶり／28f 命中（ロジック28f）／29〜48f。ragnarok_siege: 0〜24f 剣を掲げ空が黄昏に／30〜44f 跳躍、刃が伸びる／60f 拠点命中（ロジック60f）／61〜84f 着地・残り火
- 能力演出 `attack_ragnarok_siege`（攻撃対象が敵拠点のとき（拠点特攻））：黄昏の空→炎の大剣の伸長→拠点への縦一閃→爆炎と瓦礫→燃える残骸、の段階演出。 — 60f 命中

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|30|○||Greatsword resting on his shoulder, flames on the crown flicker, cloak billows, magma lines pulse.|
|`walk`|30|○||Heavy, unstoppable march, each step leaving embers, cloak dragging.|
|`attack_twilight_cleave`|48||28|Swings the greatsword up from his shoulder (0-18), cleaves down in a flaming arc hitting at 28, the blade bites the ground, lifts it back (29-48).|
|`attack_ragnarok_siege`|84||60|Fortress-breaking ragnarok strike in four clear key poses. Frame 1: front three-quarter view, standing at full height while raising the scarlet greatsword overhead as its edge ignites. Frame 2: leaping upward with knees bent, body still large and readable, the greatsword extended into a giant vertical blade of scarlet flame. Frame 3: at the downward impact, front three-quarter view, both hands driving the huge flaming sword vertically downward, cloak swept back. Frame 4: after landing, upright at the same full height and scale as frame 1, front three-quarter view with the visor and flame crown visible, feet planted apart, shoulders squared, holding the still-flaming greatsword low in a clear follow-through pose. Frame 4 must not be a small crouch, not a back view, not a collapsed silhouette, and the greatsword must remain visible.|
|`hurt`|14|||Grunts, armor sparks, flames on the crown flare.|
|`death`|48|||Drives the greatsword into the ground and kneels against it, flames die down, and he burns out into ash carried away on the wind.|
|`spawn`|60|||A crack of twilight splits the sky (0-20), he plummets down and lands sword-first, creating a burning crater (20-44), rises and shoulders the sword (44-60).|

**演出（7）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`cleave_flame_arc`|main|14|front|weapon|attack_twilight_cleave@24|Huge downward arc of scarlet flame following a greatsword.|
|`cleave_ground_burst`|impact|18|ground|target|attack_twilight_cleave@28|Flame and rock burst from where the blade hits the ground.|
|`dusk_sky_overlay`|main|60|sky|sky_above_target|attack_ragnarok_siege@0|Twilight sky overlay: orange-to-purple gradient sweeping over the battlefield with dark drifting clouds (semi-transparent).|
|`ragnarok_flame_blade`|main|30|front|weapon|attack_ragnarok_siege@30|Greatsword extending into an enormous blade of scarlet fire towering into the sky.|
|`siege_impact_explosion`|impact|40|front|target|attack_ragnarok_siege@60|A massive staged vertical explosion of fire and stone debris against a fortress wall: small ignition, expanding fireball, full-width blast with stones flying, then rolling smoke, sparse flames and glowing embers. It must read as a huge siege impact, not a small fireball.|
|`burning_debris_linger`|linger（ループ）|40|ground|target|attack_ragnarok_siege@62|Burning rubble and embers smoldering on the ground.|
|`spawn_landing_crater`|impact|24|ground|self|spawn@32|Burning crater with flame ring and rocks blasting outward.|

**効果音**：`attack_slash_03`、`base_hit`、`breath_fire`、`magic_hit_fire`、`boss_appear`、`unit_hit_02`、`unit_die`、新規:大剣の炎「ゴオォ」

## G48 ネビュラ — UR・メイジ・ドラゴン

- 固有能力：**広域鈍足** ／ 入手：合成 ／ 素材鉱石：O14 魔晶石 ／ サイズ：huge ／ パレット：`#a35cff` `#2a1650` `#ff9ad5` `#7af0ff`

魔晶石の奥に眠る星雲から生まれた宙竜。オリハルコンの重さとフェニックスの翼を受け継ぎ、星雲の霧をまとった長い体で戦場の空を泳ぐ。上空から星屑の霧を広域に吹き下ろし、敵を星の重みで鈍らせる（広域鈍足）。

**攻撃の流れ**（breath／area／発生:sky／最広範囲（約180px）。上空から敵陣一帯）

- 空で体をくねらせて星雲を吸い込み、上空から敵陣一帯へきらめく星屑の霧を吹き下ろす。霧は地面に積もるように広がって星の重みの領域になり、範囲内の敵は星屑をまとって動きが重くなる。
- タイミング：0〜26f 体をくねらせ星雲を吸い込む／30f 吹き下ろし開始／42f 地面到達（ロジック42f）／42〜60f 霧が広がる／61〜66f 体勢を戻す

**モーション（6）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`fly_idle`|30|○||Hovering in place high in the air. Frame 1: the long serpentine body forms a shallow horizontal S-curve with the head slightly raised and the small legs tucked tightly against the body. Frame 2: the body wave shifts so the chest rises and the tail dips, fin-wings rippling downward. Frame 3: the body wave shifts again so the chest dips and the tail rises, legs still folded close or hidden by the torso. Frame 4: the wave returns toward frame 1 with fin-wings lifting. The lowest silhouette is the smooth belly and tail; there is clear empty transparent space beneath the body. Never standing on four legs, never walking, never touching ground.|
|`fly`|30|○||Swimming forward through the air in a smooth airborne sine motion. Frame 1: body extended in a shallow horizontal wave, fin-wings raised, small legs tucked tightly beneath the torso. Frame 2: head and chest rise while the tail sweeps low, fin-wings pressing down. Frame 3: body coils into a deeper airborne S-curve with legs hidden against the belly. Frame 4: the wave uncoils forward as the fin-wings rise, connecting smoothly back to frame 1. The dragon must look weightless and airborne with clear empty transparent space beneath it; never a standing quadruped pose, never vertical weight-bearing legs, never ground contact.|
|`attack_nebula_mist`|66||42|Coils its body and draws in nebula light (0-26), opens its jaws and exhales a glittering stardust mist down onto the battlefield (30-60) reaching the ground at 42, uncoils (61-66).|
|`hurt`|14|||Body ripples sharply, nebula inside flashes, a low echoing cry.|
|`death`|48|||The body loosens and dissolves from tail to head into a drifting nebula cloud that disperses into stars.|
|`spawn`|60|||A swirling nebula portal opens in the sky (0-20), the dragon emerges head first, its long body pouring out (20-48), and it circles once (48-60).|

**演出（6）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`nebula_inhale`|charge|26|front|self|attack_nebula_mist@0|Swirling nebula clouds and stars being drawn into a dragon's mouth.|
|`nebula_mist_breath`|main（ループ）|30|sky|sky_above_target|attack_nebula_mist@30|Wide cone of glittering violet-pink stardust mist pouring diagonally down from the sky across a very wide area.|
|`stardust_fog_field`|linger（ループ）|48|ground|ground_target|attack_nebula_mist@42|Low violet fog filled with twinkling stars spreading across a very wide strip of ground (about 180px), slowly churning.|
|`slowed_stardust_debuff`|linger（ループ）|24|front|target|attack_nebula_mist@44|Heavy glittering stardust clinging to an enemy and dripping down, with a faint downward pull effect.|
|`nebula_body_particles`|linger（ループ）|24|back|self|fly_idle@0|Tiny stars and wisps of nebula trailing off the dragon's body.|
|`spawn_nebula_portal`|main|40|sky|self|spawn@0|Swirling nebula vortex opening in the sky with stars spiraling.|

**効果音**：`magic_cast_star`、`magic_hit_star`、`breath_ice`、`unit_hit_03`、`unit_die`、`boss_appear`、新規:宙竜の残響する鳴き声

## G49 エターナル — UR・タンク・獣

- 固有能力：**自己再生** ／ 入手：合成 ／ 素材鉱石：O30 創世晶 ／ サイズ：huge ／ パレット：`#ffffff` `#c8d6e0` `#8a7a68` `#9aa6ff`

創世晶の山を背負う永劫の大亀。ヴォイドの虚無とアストラルの星を宿し、甲羅の上の創世晶の樹がたえず新しい結晶を芽吹かせて自らの傷を塞ぎ続ける（自己再生）。攻撃は前脚の踏みつけによる地鳴り。

**攻撃の流れ**（melee／single／発生:weapon／近距離（約45px））

- 前脚を高く持ち上げ、ゆっくりと踏み下ろす。地面が波打ち、命中した敵が跳ね上がる。
- タイミング：0〜24f 前脚を持ち上げる／34f 踏みつけ命中（ロジック34f）・地鳴り／35〜54f 脚を戻す
- 能力演出 `regen_bloom`（常時（一定間隔で自己再生、演出は回復量が大きいときに再生））：甲羅の上の結晶樹が輝き、甲羅のひびに新しい創世晶が芽吹いて塞がる。体から白い光の粒が立ちのぼる。 — 20f 結晶樹が輝く、28〜40f 結晶が芽吹く

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`idle`|36|○||Slow deep breathing, the crystal tree on its shell sways and sparkles, eyebrows drift, a slow sage-like blink.|
|`walk`|36|○||Extremely slow walk, each leg lifted deliberately, the ground trembling slightly at each step.|
|`attack_eternal_stomp`|54||34|Lifts a front leg high (0-24), stomps down at 34 sending a wave through the ground, lowers back calmly (35-54).|
|`regen_bloom`|48|||The crystal tree glows (20), new crystals sprout over cracks on the shell (28-40), the turtle closes its eyes peacefully.|
|`hurt`|16|||Pulls its head in slightly, shell crystals ring, then peeks out.|
|`death`|60|||Withdraws fully into its shell, the shell petrifies into a quiet crystal hill and the tree's light fades softly.|
|`spawn`|60|||The ground bulges up like a hill rising (0-36), revealing the shell, then the head emerges and opens its eyes (36-60).|

**演出（5）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`stomp_quake`|impact|24|ground|target|attack_eternal_stomp@34|Ground wave rippling outward with rocks hopping and a dust ring.|
|`regen_crystal_bloom`|main|24|front|self|regen_bloom@28|White crystals sprouting and growing over cracks on a shell, with sparkles.|
|`regen_heal_motes`|linger（ループ）|24|front|self|regen_bloom@30|Soft white light motes rising from a body.|
|`crystal_tree_glow`|charge|20|front|self|regen_bloom@20|Small crystal tree pulsing with rainbow-white light.|
|`spawn_hill_rise`|main|40|ground|self|spawn@0|Ground swelling upward with cracks and falling soil.|

**効果音**：`magic_hit_earth`、`heal_cast`、`attack_bash_03`、`unit_hit_02`、`unit_die`、`boss_appear`、新規:大亀の低いうなり

## G50 オメガ — UR・万能・機神・機巧

- 固有能力：**範囲攻撃と味方強化** ／ 入手：合成 ／ 素材鉱石：O30 創世晶 ／ サイズ：large ／ パレット：`#ffffff` `#ffd76a` `#7af0ff` `#2a2f3a` `#ff9ad5`

創世晶を動力炉にした終極の機神。セレスティアルの聖盾とタイタンの神鋼を受け継ぐ「最後の兵器」。光の翼片を展開してオメガ砲の極光で敵陣を薙ぎ払い、同時に仲間に過駆動の加護を与える（範囲攻撃と味方強化）。

**攻撃の流れ**（beam／line／発生:weapon／長射程（約140px）の直線＋着弾帯の範囲）

- 六枚の翼片が背後で円環に並んで回転し、ランス砲の先に極光が収束。発射された太い極光ビームが前方一直線に伸び、地面に沿って連続爆発を起こしながら敵をまとめて撃ち抜く。
- タイミング：0〜32f 翼片が円環を組み充填／36f 発射／48f 命中（ロジック48f）／48〜60f ビームが地面をなぞり連続爆発／61〜72f 放熱して翼片が戻る
- 能力演出 `buff_overdrive`（出撃時と以後15秒ごと（味方強化））：胸の炉が虹色に輝き、足元から六角形の光のグリッドが広がる。範囲内の味方に白金とシアンの電光オーラがまとう。 — 20f 炉の輝き、28f グリッド、36f 付与

**モーション（7）**

|ID|f|ループ|命中|内容|
|---|---:|:-:|---|---|
|`hover_idle`|24|○||Hovers just above the ground, the six wing fins orbit slowly behind it, the reactor shifts color, visor line pulses.|
|`hover_move`|24|○||Glides forward with a slight forward lean, fins trailing in formation, light lines flowing along the joints.|
|`attack_omega_cannon`|72||48|Fins arrange into a rotating ring behind it while light gathers at the lance tip (0-32), fires a massive aurora beam at 36 that hits at 48 and sweeps along the ground (48-60), vents heat from its shoulders as the fins return (61-72).|
|`buff_overdrive`|54|||Opens its arms as the reactor flares rainbow (0-20), a hexagonal light grid spreads under allies at 28, overdrive aura applied at 36, returns to stance (37-54).|
|`hurt`|14|||Fins scatter out of formation and snap back, sparks from a joint, visor flickers.|
|`death`|54|||Systems shut down: the visor line fades, fins drop one by one to the ground, the reactor dims, and the machine god kneels motionless.|
|`spawn`|60|||Descends from the sky inside a column of light (0-30), fins unfold one by one (30-48), the visor eye lights up (48-60).|

**演出（7）**

|ID|段階|f|レイヤー|アンカー|同期|内容|
|---|---|---:|---|---|---|---|
|`fin_ring_charge`|charge|32|back|self|attack_omega_cannon@0|Six white-gold blade fins forming a rotating ring with cyan energy converging into the center.|
|`omega_beam`|main（ループ）|30|front|weapon|attack_omega_cannon@36|Thick straight beam of aurora light (white core, cyan, pink and gold layers) extending far forward horizontally.|
|`beam_sweep_explosions`|impact|24|ground|ground_target|attack_omega_cannon@48|Chain of light explosions bursting along the ground in a line.|
|`overdrive_grid`|main|24|ground|self|buff_overdrive@28|Hexagonal grid of light spreading across the ground.|
|`overdrive_aura`|linger（ループ）|24|front|target|buff_overdrive@36|White-gold and cyan electric aura flickering around an ally.|
|`heat_vent`|linger|16|back|self|attack_omega_cannon@61|Shimmering heat haze and white steam venting from shoulder plates.|
|`spawn_descend_column`|main|30|sky|self|spawn@0|Column of white-gold light from the sky with a machine silhouette descending.|

**効果音**：`magic_cast_lightning`、`magic_hit_holy`、`buff_cast`、`boss_appear`、`unit_hit_02`、`unit_die`、新規:極光ビーム充填音、新規:極光ビーム発射（太い持続音）
