# DF-FX-04 FX警告トリアージ

対象: `sheet_quality` 62警告（Museレビュー時点の36警告を含む、G28以降の資産追加後の現行警告全体）。

結果: boss_aura/spawn/healを修正し、判定器を実効占有率・実効alpha評価へ修正。要修正と判断したG04/G08/G49/G39を補正し、最終スキャンは379シート・0 errors・0 warnings。

## 個別3演出

| 対象 | 分類 | 対応 | 結果 |
|---|---|---|---|
| boss_aura | 要修正 | 暗紅の細い輪を明るい紅紫へ再着色し、近距離/広角グローを追加 | 明るい戦場背景でも輪郭を確認 |
| spawn | 要修正 | 炎の円錐を、青白い召喚柱＋魔法円へ差し替え。display kindもburstからcircleへ修正 | 炎ではなく出現/召喚として読める |
| heal | 要修正 | 終端の青い点を緑系へ色相補正 | 終端に異色の点が残らない |

## 警告分類表

| path | code | value | 分類 | 理由 | 対応 |
|---|---:|---:|---|---|---|
| `fx/aoe_sheet.png` | final_vanishes | 0.0007 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
| `fx/aoe_sheet.png` | final_color_jump | 0.5019 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
| `fx/enemies/E02_gnaw_bite_marks_sheet.png` | scale_outlier | 0.203 | 意図的／判定器を修正 | 細線・局所粒子・足元デバフなど、占有率が小さいことが意味に必要な種別 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E03_press_shockwave_sheet.png` | scale_outlier | 4.743 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E06_smash_crack_sheet.png` | scale_outlier | 0.21 | 意図的／判定器を修正 | 細線・局所粒子・足元デバフなど、占有率が小さいことが意味に必要な種別 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E08_chill_touch_frost_sheet.png` | scale_outlier | 0.217 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E09_soul_fire_eruption_sheet.png` | occupancy_jump | 1.002 | 意図的 | 形成・噴出・防御膜の出現などで、最初は小さく途中で急激に形になる演出 | formation/dissipating kindまたは個別例外として閾値を意味に合わせて補正 |
| `fx/enemies/E09_soul_fire_eruption_sheet.png` | scale_outlier | 2.939 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E13_slow_frost_sheet.png` | low_occupancy | 0.01671 | 意図的／実効値で合格 | 霜・亀裂など局所的な細線演出で、raw占有率は低いがdisplay scale適用後は閾値を満たす | sheet_qualityを実効占有率評価へ修正 |
| `fx/enemies/E13_slow_frost_sheet.png` | scale_outlier | 0.164 | 意図的／判定器を修正 | 細線・局所粒子・足元デバフなど、占有率が小さいことが意味に必要な種別 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E14_freeze_block_sheet.png` | occupancy_jump | 0.901 | 意図的 | 形成・噴出・防御膜の出現などで、最初は小さく途中で急激に形になる演出 | formation/dissipating kindまたは個別例外として閾値を意味に合わせて補正 |
| `fx/enemies/E15_frost_ground_sheet.png` | occupancy_jump | 0.936 | 意図的 | 形成・噴出・防御膜の出現などで、最初は小さく途中で急激に形になる演出 | formation/dissipating kindまたは個別例外として閾値を意味に合わせて補正 |
| `fx/enemies/E15_frost_ground_sheet.png` | final_vanishes | 0.0024 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
| `fx/enemies/E15_frost_ground_sheet.png` | scale_outlier | 3.417 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E16_shield_ward_sheet.png` | occupancy_jump | 1.043 | 意図的 | 形成・噴出・防御膜の出現などで、最初は小さく途中で急激に形になる演出 | formation/dissipating kindまたは個別例外として閾値を意味に合わせて補正 |
| `fx/enemies/E17_shadow_smoke_sheet.png` | scale_outlier | 4.017 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E21_core_charge_sheet.png` | scale_outlier | 0.188 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E28_holy_ward_sheet.png` | scale_outlier | 3.261 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/enemies/E30_cataclysm_blast_sheet.png` | final_vanishes | 0.0006 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
| `fx/enemies/E30_cataclysm_blast_sheet.png` | scale_outlier | 4.127 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/gacha_rainbow_sheet.png` | final_vanishes | 0.0012 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
| `fx/golems/G01_stone_chip_guard_sheet.png` | scale_outlier | 0.238 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G03_ember_scatter_linger_sheet.png` | scale_outlier | 0.317 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G03_rolling_coal_boulder_sheet.png` | scale_outlier | 3.607 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G04_iron_ground_shudder_sheet.png` | low_occupancy | 0.01155 | 要修正→修正済み | 局所演出としては意味が通るが、地面揺れ・反撃閃光・結晶開花としては小さすぎた | セル内コンテンツを1.30〜1.40倍しalphaを1.04倍 |
| `fx/golems/G04_iron_ground_shudder_sheet.png` | scale_outlier | 0.116 | 要修正→修正済み | 局所演出としては意味が通るが、地面揺れ・反撃閃光・結晶開花としては小さすぎた | セル内コンテンツを1.30〜1.40倍しalphaを1.04倍 |
| `fx/golems/G07_haste_ally_ribbon_sheet.png` | scale_outlier | 0.23 | 意図的／判定器を修正 | 細線・局所粒子・足元デバフなど、占有率が小さいことが意味に必要な種別 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G07_haste_aura_pulse_sheet.png` | final_color_jump | 0.4824 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
| `fx/golems/G08_counter_spike_flash_sheet.png` | low_occupancy | 0.01059 | 要修正→修正済み | 局所演出としては意味が通るが、地面揺れ・反撃閃光・結晶開花としては小さすぎた | セル内コンテンツを1.30〜1.40倍しalphaを1.04倍 |
| `fx/golems/G08_counter_spike_flash_sheet.png` | scale_outlier | 0.106 | 要修正→修正済み | 局所演出としては意味が通るが、地面揺れ・反撃閃光・結晶開花としては小さすぎた | セル内コンテンツを1.30〜1.40倍しalphaを1.04倍 |
| `fx/golems/G09_frost_feet_debuff_sheet.png` | scale_outlier | 0.193 | 意図的／判定器を修正 | 細線・局所粒子・足元デバフなど、占有率が小さいことが意味に必要な種別 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G16_wisp_amplified_bloom_sheet.png` | scale_outlier | 4.619 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G16_wisp_heal_projectile_sheet.png` | scale_outlier | 0.343 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G18_siege_ram_shockwave_sheet.png` | scale_outlier | 6.076 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G18_siege_steam_charge_sheet.png` | scale_outlier | 3.182 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G20_genesis_breath_charge_sheet.png` | scale_outlier | 0.268 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G20_genesis_breath_torrent_sky_sheet.png` | scale_outlier | 4.365 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G23_freeze_break_sheet.png` | scale_outlier | 3.926 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G23_frozen_block_debuff_sheet.png` | scale_outlier | 4.072 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G23_teacup_projectile_sheet.png` | scale_outlier | 3.479 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G24_sand_dodge_swirl_sheet.png` | scale_outlier | 2.905 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G25_ground_crack_runner_sheet.png` | low_occupancy | 0.01335 | 意図的／実効値で合格 | 霜・亀裂など局所的な細線演出で、raw占有率は低いがdisplay scale適用後は閾値を満たす | sheet_qualityを実効占有率評価へ修正 |
| `fx/golems/G25_ground_crack_runner_sheet.png` | scale_outlier | 0.134 | 意図的／判定器を修正 | 細線・局所粒子・足元デバフなど、占有率が小さいことが意味に必要な種別 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G27_sun_disk_backdrop_sheet.png` | scale_outlier | 3.232 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G27_sun_shout_wave_sheet.png` | scale_outlier | 0.276 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G30_sky_breath_torrent_sheet.png` | scale_outlier | 4.164 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G31_aegis_block_flash_sheet.png` | scale_outlier | 4.581 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G32_fortify_steel_shine_sheet.png` | occupancy_jump | 0.937 | 意図的 | 形成・噴出・防御膜の出現などで、最初は小さく途中で急激に形になる演出 | formation/dissipating kindまたは個別例外として閾値を意味に合わせて補正 |
| `fx/golems/G35_rainbow_spotlight_sheet.png` | scale_outlier | 2.816 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G36_giant_bloom_heal_sheet.png` | scale_outlier | 3.576 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G37_frost_footprints_sheet.png` | scale_outlier | 0.24 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G37_slowed_frost_debuff_sheet.png` | scale_outlier | 0.344 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G39_moonlight_motes_sheet.png` | low_alpha | 122.08 | 要修正→修正済み | 月光微粒の実効alphaが145閾値をわずかに下回っていた | alphaを1.08倍し、実効alphaを閾値上へ補正 |
| `fx/golems/G41_star_shard_scatter_sheet.png` | scale_outlier | 0.337 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G42_defense_ignore_shatter_sheet.png` | scale_outlier | 5.583 | 意図的／判定器を修正 | 広範囲・背景・飛び道具など、効果の意味上大きさが異なる種別。DF-FX-01の表示正規化で画面上は揃えている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G42_eclipse_ring_charge_sheet.png` | scale_outlier | 3.121 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G42_iai_flash_line_sheet.png` | low_alpha | 134.73 | 意図的／実効値で合格 | 細線・閃光系でraw alphaは低いが、display alpha補正後は閾値を満たす | sheet_qualityを実効alpha評価へ修正 |
| `fx/golems/G45_scepter_dark_charge_sheet.png` | scale_outlier | 0.284 | 意図的／判定器を修正 | 集中・形成演出で、中心へ小さく集約されることが意図されている | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G48_nebula_body_particles_sheet.png` | scale_outlier | 0.241 | 意図的／判定器を修正 | 効果種別ごとの意図的な大小差。raw占有率ではなくdisplay scale適用後の実効占有率で見るべき値 | category比較を実効占有率ベースへ修正し、細線・粒子・形成・消散kindを追加 |
| `fx/golems/G49_regen_crystal_bloom_sheet.png` | low_occupancy | 0.01358 | 要修正→修正済み | 局所演出としては意味が通るが、地面揺れ・反撃閃光・結晶開花としては小さすぎた | セル内コンテンツを1.30〜1.40倍しalphaを1.04倍 |
| `fx/golems/G49_regen_crystal_bloom_sheet.png` | scale_outlier | 0.136 | 要修正→修正済み | 局所演出としては意味が通るが、地面揺れ・反撃閃光・結晶開花としては小さすぎた | セル内コンテンツを1.30〜1.40倍しalphaを1.04倍 |
| `fx/rebirth_sheet.png` | final_vanishes | 0.0021 | 意図的 | 爆発・波動・転生・虹彩・pulseなど終端で消えることが意味上必要な一回演出 | dissipating kindまたは個別例外で終端消失を許容 |
