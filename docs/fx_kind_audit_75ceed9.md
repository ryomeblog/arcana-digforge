# FX kind 変更監査（75ceed9）

`75ceed9` の単語境界化で `assets/images/fx/**_sheet.json` に入った kind 差分を監査した。レビュー本文では80件とされていたが、コミット差分の実数は **77件**だった。`現在kind` は本監査で追加した明示 kind を反映した実行時種別。

## 集計

- 意図通り（着弾修正）: 30件
- 分類は妥当だが縮小: 15件
- 分類誤りを修正: 13件
- 許容（縮小しない整理）: 5件
- 意図通り（静止・支援化）: 5件
- 意図通り（破砕・爆発の整理）: 5件
- 重要演出を固定: 3件
- 意図通り（誤判定解消）: 1件

## 判定一覧

|unit|effect|75前|75後|現在kind|判定|対応・理由|
|---|---|---|---|---|---|---|
|E02|`gnaw_bite_marks`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E05|`arrow_hit`|projectile|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E10|`burn_embers`|shock|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.2|
|E11|`fireball_explosion`|projectile|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E12|`boulder_impact`|projectile|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E13|`frost_fang_bite`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E17|`shadow_x_slash`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E21|`core_charge`|shock|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.25 で大きさ補正|
|E23|`hex_orbs`|projectile|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.5 で大きさ補正|
|E24|`shadow_hands`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|E26|`blink_afterimage`|aura|burst|burst|許容（縮小しない整理）|表示係数は増加または同じで、語句境界化後の意味に概ね一致|
|E27|`void_breath`|projectile|beam|beam|意図通り（誤判定解消）|narrow→arrow の誤飛び道具化を解消し、ブレスを beam へ修正|
|G01|`rubble_collapse_dust`|aura|shock|shock|許容（縮小しない整理）|表示係数は増加または同じで、語句境界化後の意味に概ね一致|
|G02|`uppercut_heat_charge`|slash|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.3 で大きさ補正|
|G02|`uppercut_impact_burst`|slash|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G03|`boulder_burst_aoe`|projectile|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G03|`ember_scatter_linger`|shock|aura|aura|意図通り（静止・支援化）|残留・支援・魔法陣として静止kindへ。shock/aura間は係数差なし|
|G04|`chain_absorb_pulse`|aura|burst|burst|意図通り（破砕・爆発の整理）|自己位置の破砕・爆発として静止kindになり、移動・反転は失われない|
|G04|`shield_bash_impact`|beam|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G05|`repair_splash_heal`|circle|heal|heal|意図通り（静止・支援化）|残留・支援・魔法陣として静止kindへ。shock/aura間は係数差なし|
|G09|`crystal_orb_charge`|projectile|heal|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.5|
|G10|`fireball_impact_small`|projectile|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G11|`urn_water_spiral`|shock|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.2 で大きさ補正|
|G12|`barrier_break_shatter`|shock|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G13|`rune_bolt_impact`|projectile|circle|burst|分類誤りを修正|75後kindでは意味がずれるため明示 kind=burst|
|G18|`siege_steam_charge`|burst|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.45 で大きさ補正|
|G19|`burning_ground`|shock|aura|aura|意図通り（静止・支援化）|残留・支援・魔法陣として静止kindへ。shock/aura間は係数差なし|
|G20|`genesis_breath_charge`|beam|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.5|
|G20|`genesis_breath_impact`|beam|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G20|`genesis_ground_flames`|shock|aura|aura|意図通り（静止・支援化）|残留・支援・魔法陣として静止kindへ。shock/aura間は係数差なし|
|G20|`genesis_light_crystals`|burst|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.3 で大きさ補正|
|G22|`combo_finisher_cross`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G22|`slash_hit_sparks`|beam|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G23|`freeze_break`|shock|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G23|`freeze_shatter_hit`|shock|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G24|`sand_dodge_swirl`|aura|burst|burst|許容（縮小しない整理）|表示係数は増加または同じで、語句境界化後の意味に概ね一致|
|G24|`tail_slam_sand_burst`|beam|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G26|`regen_moon_aura`|slash|shock|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura|
|G27|`sun_disk_backdrop`|beam|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.8 で大きさ補正|
|G27|`sun_shout_hit`|beam|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G29|`void_orb_charge`|projectile|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.5 で大きさ補正|
|G30|`breath_charge_glow`|beam|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.5|
|G30|`breath_impact_explosion`|beam|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G30|`claw_hit_shards`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G30|`ground_fire_spread`|shock|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura|
|G31|`holy_hit_burst`|beam|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G35|`prism_beam_hit`|beam|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G35|`resist_film_aura`|shock|aura|aura|意図通り（静止・支援化）|残留・支援・魔法陣として静止kindへ。shock/aura間は係数差なし|
|G35|`spawn_prism_flash`|aura|burst|burst|意図通り（破砕・爆発の整理）|自己位置の破砕・爆発として静止kindになり、移動・反転は失われない|
|G37|`spawn_glacier_break`|shock|burst|burst|意図通り（破砕・爆発の整理）|自己位置の破砕・爆発として静止kindになり、移動・反転は失われない|
|G37|`tusk_ice_spikes`|shock|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G38|`ash_pile_ember`|aura|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.2|
|G38|`dive_impact_flare`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G38|`ember_feather_particles`|aura|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.2|
|G38|`rebirth_flame_pillar`|shock|burst|burst|許容（縮小しない整理）|表示係数は増加または同じで、語句境界化後の意味に概ね一致|
|G39|`regen_ally_glow`|slash|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura|
|G39|`spawn_moon_door`|burst|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.5 で大きさ補正|
|G40|`intercept_flash`|aura|burst|burst|意図通り（破砕・爆発の整理）|自己位置の破砕・爆発として静止kindになり、移動・反転は失われない|
|G40|`spawn_sunrise`|aura|burst|burst|許容（縮小しない整理）|表示係数は増加または同じで、語句境界化後の意味に概ね一致|
|G40|`sun_strike_flare`|beam|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G41|`meteor_impact_crater`|fall|shock|shock|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G41|`spawn_constellation`|shock|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.2 で大きさ補正|
|G41|`star_shard_scatter`|shock|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura・scale_mult=1.2|
|G42|`defense_ignore_shatter`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G43|`barrier_shatter`|shock|burst|burst|意図通り（破砕・爆発の整理）|自己位置の破砕・爆発として静止kindになり、移動・反転は失われない|
|G43|`giant_barrier_dome`|shock|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.2 で大きさ補正|
|G45|`scepter_dark_charge`|projectile|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.5 で大きさ補正|
|G46|`revived_ally_glow`|heal|burst|heal|分類誤りを修正|75後kindでは意味がずれるため明示 kind=heal・scale_mult=1.2|
|G47|`burning_debris_linger`|shock|burst|aura|分類誤りを修正|75後kindでは意味がずれるため明示 kind=aura|
|G47|`cleave_ground_burst`|slash|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G48|`slowed_stardust_debuff`|shock|aura|aura|重要演出を固定|明示 kind=aura で将来の語句推測変動を防止|
|G48|`stardust_fog_field`|shock|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.2 で大きさ補正|
|G49|`crystal_tree_glow`|burst|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.5 で大きさ補正|
|G50|`beam_sweep_explosions`|beam|burst|burst|意図通り（着弾修正）|target/ground_target の着弾を術者側の移動系へ戻さない|
|G50|`heat_vent`|shock|aura|aura|重要演出を固定|明示 kind=aura で将来の語句推測変動を防止|
|G50|`overdrive_aura`|shock|aura|aura|重要演出を固定|明示 kind=aura で将来の語句推測変動を防止|
|G50|`spawn_descend_column`|burst|aura|aura|分類は妥当だが縮小|明示 kind=aura・scale_mult=1.8 で大きさ補正|

## 監査メモ

- projectile/slash/beam から impact 相当の burst/shock への変更は、着弾エフェクトを術者位置へ戻さないための意図した修正として判定した。
- shock→aura は実行時係数が同じ1.5で、正規化targetも近いため縮小の主因ではない。縮小が問題になるのは burst/projectile/beam/slash から aura/heal/circle へ落ちた charge/spawn/backdrop/支援演出である。
- 重要演出は `tools/bible/common.py` の `FX_OVERRIDES` で明示 kind / scale_mult を持ち、`tools/bible/build.py` / `tools/bible/enemies.py` の生成時に design JSON へ反映する。将来の語句推測変更は `tests/fx_classification_snapshot.json` で差分検出する。

## 実機確認（2026-12-17）

- 証跡: `docs/screenshots/dffx06_key_effects_contact.png` / `docs/screenshots/dffx06_key_effects.gif`（通常ズーム、各13コマ）
- G09 `crystal_orb_charge`: 淡青の水晶オーブと取り込まれる雪片が通常ズームで判別できる大きさになった。
- G50 `spawn_descend_column`: 白金の降下光柱と内部の機体シルエットが縦長に読め、薄い楕円状には見えない。
- G27 `sun_disk_backdrop`: 術者背後に大きな金色の太陽円盤が出て、背景演出として成立している。
- ヘッドレステスト: 414 checks / 0 failures（`test_fx_classification_snapshot` を含む）。
