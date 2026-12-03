# 敵のデザインバイブル（30体）

`tools/bible/enemies.py` から生成（data/enemy_designs.json と同じ内容）。敵は右向き。ボスは登場の咆哮と、3回に1回の大技を持つ。

## E01 スライム（戦士・標準）

草原にわく黄緑のスライム。ぷるんと縮んでから体当たりしてくる、いちばん最初の相手。

- 攻撃：ぐっと縮んで溜め、跳ねて体ごとぶつかる。（密着（約20px））
- タイミング：0〜14f 縮む／18f 命中／19〜30f 着地して元に戻る
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_body_slam 30f（命中 18f）
- 演出：slime_splat（target・attack_body_slam@18）

## E02 洞窟ネズミ（速攻・高速）

坑道から逃げ出してきた灰色の大ネズミ。素早く走り込んで前歯でかじる。

- 攻撃：低く構えて飛びかかり、前歯でかじる。（密着（約20px））
- タイミング：0〜10f 低く構える／16f 噛みつき命中／17〜30f 離れる
- モーション：idle 30f、dash_run 24f、hurt 14f、death 30f、attack_gnaw 30f（命中 16f）
- 演出：gnaw_bite_marks（target・attack_gnaw@16）

## E03 キングスライム（ボス・範囲攻撃・ボス）

王冠をかぶった巨大スライム。のしかかりで周りをまとめて押しつぶす、草原の主。

- 攻撃：高く伸び上がってから落ちて、周りをまとめて押しつぶす。3回目は分裂したスライム弾を降らせる。（周囲約60px）
- タイミング：press: 0〜18f 伸び上がる／24f 着地命中／25〜40f 波打つ。rain: 12f 弾を吐く／30f 着弾
- モーション：idle 36f、walk 24f、hurt 14f、death 40f、roar 36f（命中 20f）、attack_royal_press 40f（命中 24f）、attack_slime_rain 44f（命中 30f）
- 演出：press_shockwave（ground_target・attack_royal_press@24）、slime_glob_fall（sky_above_target・attack_slime_rain@24）、roar_burst（self・roar@20）

## E04 ゴブリン（戦士・標準）

街道で待ち伏せする小柄なゴブリン。棍棒を振り回して殴りかかる。

- 攻撃：棍棒を振りかぶって叩きつける。（密着（約25px））
- タイミング：0〜14f 振りかぶる／19f 命中／20〜32f 振り抜き
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_club_bonk 32f（命中 19f）
- 演出：club_bonk_stars（target・attack_club_bonk@19）

## E05 ゴブリン弓兵（遠距離・長射程）

赤い頭巾のゴブリンの弓兵。後ろから矢を放ってくる。

- 攻撃：弓を引き絞って矢を放つ。（遠距離（約140px））
- タイミング：0〜16f 引き絞る／18f 矢を放つ／命中は飛翔後
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_bow_shot 32f（命中 18f）
- 演出：arrow_flight（projectile・attack_bow_shot@18）、arrow_hit（target・attack_bow_shot@26）

## E06 オーク隊長（ボス・高HP・ボス）

ゴブリンたちを率いる大柄なオーク。鉄の肩当てに赤い腰布、こぶしの一撃が重い。

- 攻撃：腕を振りかぶって叩き割る。3回目は雄叫びで地面を踏み鳴らし、周りを吹き飛ばす。（近距離（約35px））
- タイミング：smash: 0〜18f 溜め／24f 命中。stomp: 0〜20f 雄叫び／26f 踏み鳴らし命中
- モーション：idle 32f、walk 24f、hurt 14f、death 40f、roar 36f（命中 20f）、attack_iron_smash 40f（命中 24f）、attack_war_stomp 44f（命中 26f）
- 演出：smash_crack（ground_target・attack_iron_smash@24）、stomp_wave（ground_target・attack_war_stomp@26）、roar_lines（self・roar@20）

## E07 スケルトン（戦士・標準）

墓地から起き上がった骸骨兵。ぼろ布をまとい、骨の腕で殴りかかる。

- 攻撃：骨の腕を大きく振って叩く。（密着（約25px））
- タイミング：0〜14f 振りかぶり／18f 命中
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_bone_swipe 32f（命中 18f）
- 演出：bone_swipe_arc（weapon・attack_bone_swipe@16）

## E08 ゴースト（速攻・回避）

ふわふわ漂う紫の幽霊。すり抜けるように近づき、冷たい手で触れる。攻撃をかわすことがある。

- 攻撃：すうっと迫って冷たい手でなでる。（近距離（約30px））
- タイミング：0〜14f 透けて迫る／18f 命中
- モーション：idle 30f、float_move 24f、hurt 14f、death 30f、attack_chill_touch 32f（命中 18f）
- 演出：chill_touch_frost（target・attack_chill_touch@18）

## E09 リッチ（ボス・範囲魔法・ボス）

墓地の奥に潜む骸骨の大魔導師。緑の魂火を宿した杖で、地面一帯に呪いの魔法陣を広げる。

- 攻撃：杖を掲げて敵陣の地面に呪いの魔法陣を描き、緑の魂火を噴き上げる。3回目は空から魂の流星を降らせる。（範囲（約100px））
- タイミング：curse: 0〜20f 詠唱／24f 魔法陣／30f 噴き上げ命中。meteor: 0〜22f 詠唱／34f 着弾
- モーション：idle 36f、float_move 30f、hurt 16f、death 44f、roar 40f（命中 24f）、attack_curse_circle 44f（命中 30f）、attack_soul_meteor 50f（命中 34f）
- 演出：curse_circle（ground_target・attack_curse_circle@24）、soul_fire_eruption（target・attack_curse_circle@30）、soul_meteor（sky_above_target・attack_soul_meteor@26）、lich_aura（self・roar@10）

## E10 火蜥蜴（戦士・炎上）

溶岩の割れ目に棲む火の蜥蜴。背中の炎のトサカを揺らし、噛みついた相手を燃やす。

- 攻撃：低く構えて噛みつき、炎を移して燃やす。（密着（約25px））
- タイミング：0〜12f 構える／17f 噛みつき命中／燃え移り
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_flame_bite 32f（命中 17f）
- 演出：flame_bite_burst（target・attack_flame_bite@17）、burn_embers（target・attack_flame_bite@19）

## E11 火炎精霊（遠距離・範囲）

炎がそのまま形をとった精霊。宙に浮かび、火の玉を投げ込んで周りを焼く。

- 攻撃：両手に火を集めて火の玉を投げ、着弾点で爆ぜる。（遠距離（約130px）・着弾点の周囲約40px）
- タイミング：0〜16f 火を集める／18f 投擲／28f 着弾爆発
- モーション：idle 30f、float_move 24f、hurt 14f、death 30f、attack_fireball 34f（命中 28f）
- 演出：fireball_flight（projectile・attack_fireball@18）、fireball_explosion（target・attack_fireball@28）

## E12 溶岩巨人（ボス・高耐久・ボス）

溶岩要塞の門番。黒い岩の体の割れ目から溶岩が光る巨人。拳で地面を割り、溶岩を噴き出させる。

- 攻撃：両拳を振り上げて地面を叩き割り、割れ目から溶岩を噴き上げる。3回目は溶岩の塊を投げつける。（範囲（約80px））
- タイミング：slam: 0〜22f 振り上げ／28f 叩き割り命中。boulder: 0〜20f 持ち上げ／22f 投擲／34f 着弾
- モーション：idle 36f、walk 24f、hurt 14f、death 44f、roar 40f（命中 22f）、attack_magma_slam 44f（命中 28f）、attack_lava_boulder 46f（命中 34f）
- 演出：magma_geyser（ground_target・attack_magma_slam@28）、lava_boulder（projectile・attack_lava_boulder@22）、boulder_impact（target・attack_lava_boulder@34）

## E13 氷狼（速攻・鈍足）

雪山を駆ける白銀の狼。氷の牙で噛みつき、相手の足を凍えさせて鈍らせる。

- 攻撃：飛びかかって氷の牙で噛み、霜で動きを鈍らせる。（密着（約25px））
- タイミング：0〜12f 身をかがめる／16f 噛みつき命中／鈍足
- モーション：idle 30f、dash_run 24f、hurt 14f、death 30f、attack_frost_fang 30f（命中 16f）
- 演出：frost_fang_bite（target・attack_frost_fang@16）、slow_frost（ground_target・attack_frost_fang@18）

## E14 氷魔導士（遠距離・凍結）

氷の杖を持つ魔導士。氷の槍を放ち、当たった相手を凍らせる。

- 攻撃：杖に冷気を集め、氷の槍を撃ち出す。当たると凍りつく。（遠距離（約130px））
- タイミング：0〜16f 冷気を集める／18f 発射／26f 命中・凍結
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_ice_lance 34f（命中 26f）
- 演出：ice_lance（projectile・attack_ice_lance@18）、freeze_block（target・attack_ice_lance@26）

## E15 氷竜（ボス・範囲鈍足・ボス）

氷結山脈の頂に棲む白い竜。翼から吹雪を巻き起こし、氷のブレスで一帯を凍てつかせる。

- 攻撃：首をのけぞらせて冷気を溜め、氷のブレスを吹きつけて一帯を凍らせる。3回目は翼で吹雪を起こし、氷柱を降らせる。（範囲（約120px）・前方を扇状に）
- タイミング：breath: 0〜22f 溜め／26f 吐き始め／32f 命中・鈍足。blizzard: 0〜24f 羽ばたき／36f 氷柱着弾
- モーション：fly_idle 36f、fly 30f、hurt 16f、death 48f、roar 40f（命中 24f）、attack_frost_breath 48f（命中 32f）、attack_blizzard 52f（命中 36f）
- 演出：frost_breath_cone（weapon・attack_frost_breath@26）、frost_ground（ground_target・attack_frost_breath@32）、icicle_rain（sky_above_target・attack_blizzard@28）

## E16 暗黒騎士（タンク・軽減）

暗黒城の衛兵。黒い全身鎧と大盾で攻撃を受け止め、大剣で斬り伏せる。

- 攻撃：大盾で受けながら前に出て、大剣で袈裟斬りにする。受けるダメージを減らす。（近距離（約35px））
- タイミング：0〜16f 構える／22f 斬撃命中
- モーション：idle 32f、walk 24f、hurt 14f、death 30f、attack_dark_cleave 38f（命中 22f）、guard 24f
- 演出：dark_cleave_arc（weapon・attack_dark_cleave@20）、shield_ward（self・guard@4）

## E17 影の刺客（速攻・初撃強化）

影から影へ渡る暗殺者。最初の一撃が特に鋭い双短剣の使い手。

- 攻撃：影に沈んで背後から現れ、双短剣で交差斬り。初撃が強い。（密着（約25px））
- タイミング：0〜10f 影に沈む／14f 出現／18f 交差斬り命中
- モーション：idle 30f、dash_run 24f、hurt 14f、death 30f、attack_shadow_strike 32f（命中 18f）
- 演出：shadow_x_slash（target・attack_shadow_strike@18）、shadow_smoke（self・attack_shadow_strike@2）

## E18 死の騎士（ボス・反撃・ボス）

暗黒城の主。骸骨の馬にまたがり、死の大鎌を振るう騎士。攻撃を受けると即座に斬り返す。

- 攻撃：大鎌で前方を大きく薙ぎ払う。受けた攻撃には斬り返しで応じる。3回目は冥府の騎馬突撃。（近距離（約50px）・前方を薙ぐ）
- タイミング：reap: 0〜20f 振りかぶり／26f 薙ぎ払い命中。charge: 0〜16f 馬が棹立ち／30f 突撃命中
- モーション：idle 36f、walk 24f、hurt 14f、death 48f、roar 40f（命中 24f）、attack_death_reap 44f（命中 26f）、attack_nether_charge 48f（命中 30f）、counter 20f（命中 10f）
- 演出：reap_arc（weapon・attack_death_reap@24）、nether_charge_trail（self・attack_nether_charge@16）、charge_impact（target・attack_nether_charge@30）、counter_flash（weapon・counter@10）

## E19 機械兵（戦士・連撃）

古代都市を守る真鍮の機械兵。腕のピストンで連続パンチを繰り出す。

- 攻撃：ピストンの腕で2連続のパンチ。（密着（約25px））
- タイミング：0〜12f 蒸気を溜める／16f・22f 連撃命中
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_piston_combo 36f（命中 22f）
- 演出：piston_punch_spark（target・attack_piston_combo@16）、piston_punch_spark2（target・attack_piston_combo@22）

## E20 砲撃機（遠距離・長射程）

背中に大砲を積んだ四脚の機械。遠くから砲弾を撃ち込んでくる。

- 攻撃：脚を踏ん張って砲身を上げ、砲弾を撃ち込む。（超遠距離（約150px））
- タイミング：0〜16f 照準／18f 発射／30f 着弾爆発
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_cannon_shot 38f（命中 30f）
- 演出：cannon_muzzle（weapon・attack_cannon_shot@18）、cannon_shell（projectile・attack_cannon_shot@18）、shell_explosion（target・attack_cannon_shot@30）

## E21 古代機神（ボス・範囲砲撃・ボス）

古代機械都市の中枢を守る巨大な機神。胸の主砲から光線を放ち、肩の砲で一帯を砲撃する。

- 攻撃：胸の主砲に光を溜め、前方一直線を光線で薙ぐ。3回目は肩の砲で一帯を絨毯砲撃。（直線（約160px））
- タイミング：beam: 0〜24f 充填／28f 発射／30〜40f 照射。barrage: 0〜18f 展開／30f 着弾
- モーション：idle 36f、walk 24f、hurt 14f、death 48f、roar 40f（命中 24f）、attack_core_beam 50f（命中 32f）、attack_barrage 48f（命中 30f）
- 演出：core_charge（self・attack_core_beam@0）、core_beam（weapon・attack_core_beam@28）、barrage_shells（sky_above_target・attack_barrage@22）

## E22 堕天兵（戦士・防御無視）

深淵に堕ちた天の兵士。黒ずんだ羽と槍を持ち、鎧の隙間を貫く一撃は防御を無視する。

- 攻撃：槍を引いて溜め、鎧を無視して貫く突き。（近距離（約40px））
- タイミング：0〜14f 構える／20f 突き命中
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_piercing_thrust 34f（命中 20f）
- 演出：pierce_streak（target・attack_piercing_thrust@20）

## E23 深淵術師（遠距離・弱体化）

深淵の魔力を操る術師。敵の足元に紫の呪いを張り、力を弱める。

- 攻撃：両手の魔球から呪いを放ち、敵の足元に弱体化の紋を広げる。（範囲（約70px））
- タイミング：0〜18f 詠唱／24f 紋が広がる命中
- モーション：idle 30f、walk 24f、hurt 14f、death 30f、attack_hex_field 38f（命中 24f）
- 演出：hex_sigil（ground_target・attack_hex_field@20）、hex_orbs（self・attack_hex_field@0）

## E24 深淵王（ボス・範囲弱体化・ボス）

深淵宮殿の玉座に君臨する王。冠と外套をまとい、周りの敵をまとめて弱らせる。

- 攻撃：王笏を掲げて深淵の重圧を広げ、範囲内の敵をまとめて弱らせる。3回目は深淵の門を開き、闇の手を地面から伸ばす。（範囲（約120px））
- タイミング：pressure: 0〜20f 掲げる／28f 波動命中。gate: 0〜24f 門を開く／36f 闇の手命中
- モーション：idle 36f、walk 24f、hurt 14f、death 48f、roar 40f（命中 24f）、attack_abyss_pressure 44f（命中 28f）、attack_abyss_gate 52f（命中 36f）
- 演出：pressure_wave（ground_target・attack_abyss_pressure@28）、shadow_hands（target・attack_abyss_gate@34）、king_aura（self・roar@8）

## E25 星獣（タンク・バリア）

星空の模様をもつ神獣。星の障壁を張って攻撃を防ぎながら前進する。

- 攻撃：星の角で突き上げる。自身に星の障壁を張る。（近距離（約35px））
- タイミング：0〜16f 頭を下げる／22f 突き上げ命中
- モーション：idle 32f、walk 24f、hurt 14f、death 30f、attack_star_horn 36f（命中 22f）、barrier 30f
- 演出：star_horn_burst（target・attack_star_horn@22）、star_barrier（self・barrier@6）

## E26 虚空狩人（速攻・高速連撃）

虚空を渡る素早い狩人。光の刃で目にも止まらぬ連撃を浴びせる。

- 攻撃：瞬間移動で間合いを詰め、光の刃で3連撃。（密着（約25px））
- タイミング：0〜8f 瞬間移動／12f・16f・20f 連撃命中
- モーション：idle 30f、dash_run 24f、hurt 14f、death 30f、attack_void_flurry 32f（命中 20f）
- 演出：flurry_slashes（weapon・attack_void_flurry@12）、blink_afterimage（self・attack_void_flurry@0）

## E27 虚空竜（ボス・範囲攻撃・ボス）

虚空神殿に巣くう、星の闇をまとった竜。虚空のブレスで一帯を消し飛ばす。

- 攻撃：翼を広げて星の光を溜め、虚空のブレスで前方一帯を薙ぎ払う。3回目は空に虚空の裂け目を開き、星を降らせる。（範囲（約130px））
- タイミング：breath: 0〜24f 溜め／28f 吐き始め／34f 命中。starfall: 0〜24f 裂け目／38f 着弾
- モーション：fly_idle 36f、fly 30f、hurt 16f、death 48f、roar 40f（命中 24f）、attack_void_breath 50f（命中 34f）、attack_starfall 54f（命中 38f）
- 演出：void_breath（weapon・attack_void_breath@28）、void_burst（target・attack_void_breath@34）、starfall（sky_above_target・attack_starfall@30）

## E28 神殿守護者（タンク・軽減）

終焉の聖域を守る白金の守護像。大盾で受け止め、受けるダメージを減らす。

- 攻撃：大盾ごと押し込み、槍で突く。受けるダメージを減らす。（近距離（約35px））
- タイミング：0〜16f 構える／22f 突き命中
- モーション：idle 32f、walk 24f、hurt 14f、death 30f、attack_holy_thrust 36f（命中 22f）、guard 24f
- 演出：holy_thrust_burst（target・attack_holy_thrust@22）、holy_ward（self・guard@4）

## E29 終焉の使徒（遠距離・広範囲）

終焉を告げる使徒。光の輪から裁きの光を降らせ、広い範囲を焼く。

- 攻撃：光輪を掲げ、空から裁きの光柱を降らせる。（広範囲（約120px））
- タイミング：0〜20f 光輪が広がる／30f 光柱着弾
- モーション：idle 30f、float_move 24f、hurt 14f、death 36f、attack_judgment_light 40f（命中 30f）
- 演出：judgment_pillars（sky_above_target・attack_judgment_light@22）、halo_spread（self・attack_judgment_light@0）

## E30 終焉神（ボス・広範囲・バリア・ボス）

終焉の聖域の最奥にいる神。光と闇の翼をもち、障壁で身を守りながら世界の終わりを告げる光で全てを焼き払う。

- 攻撃：光輪から終焉の光を放ち、広い範囲を焼き払う。障壁で身を守る。3回目は光と闇の翼を広げ、裁きの大爆発を起こす。（広範囲（約160px））
- タイミング：ray: 0〜24f 光輪が回る／32f 照射命中。cataclysm: 0〜30f 翼を広げる／40f 大爆発
- モーション：idle 40f、float_move 30f、hurt 16f、death 60f、roar 48f（命中 28f）、attack_end_ray 50f（命中 32f）、attack_cataclysm 60f（命中 40f）、barrier 30f
- 演出：end_ray（weapon・attack_end_ray@30）、cataclysm_blast（target・attack_cataclysm@40）、god_barrier（self・barrier@6）、god_aura（self・roar@10）
