# DF-ART-21 クロスフェード透明度対応記録

2026-12-18。ユニット表示のキーフレーム補間で胴体が背景を透かして見える問題への対応。

## 実装判断

- `scripts/ui/unit_sheet_sprite.gd`: 修正。前フレームを常時不透明（alpha 1.0）に保ち、次フレームだけを `w` でフェードインする。補間自体は残し、最寄りキーフレームへの切り替えにはしない。
- `scripts/ui/mole_action_sprite.gd`: 同じく修正。モグラの待機・休憩・採掘などでも胴体が背景を透かさないようにする。
- `scripts/ui/battle_fx.gd`: 変更しない。攻撃エフェクトは発光・煙・魔法・着弾など半透明が演出意図であり、シートごとの `display.alpha_scale` と効果ごとの `alpha_mult` で意図的に調整している。
- `scripts/ui/sprite_sheet_fx.gd`: 変更しない。ガチャ・合成・転生・回復などのUI演出も半透明の重なりが演出意図であり、ユニット胴体の可読性問題とは扱いを分ける。

## 証跡

- `docs/screenshots/dfart21_crossfade_before.gif`: 修正前の実速度連続撮影。E01/E02/G01の胴体に背景が透けている。
- `docs/screenshots/dfart21_crossfade_after.gif`: 修正後の実速度連続撮影。
- `docs/screenshots/dfart21_crossfade_comparison_contact.png`: E01 walk、E02 dash_run、G01 walkの修正前後比較コンタクトシート。
- `docs/screenshots/dfart21_hit_death_regression.gif`: 被弾フラッシュ・HPバー・撃破フェードの退行確認。
- `docs/screenshots/dfart21_hit_death_regression_contact.png`: 上記のPNGコンタクトシート。

## 検証

- `tests/run_tests.gd`: 434 checks / 0 failures。
- 追加した `test_crossfade_keeps_unit_sprites_opaque` で、E01 walk の補間中も前フレームが alpha 1.0 に保たれ、モグラ待機シートにも同じ規則が適用されることを確認。
- 実画面の通常ズーム連続撮影で、E01 walk・E02 dash_run・G01 walk の胴体から丘・空・地面が透けないことを確認。キーフレーム補間は残り、静止画化や4キーだけのカクつきにはなっていない。
- 被弾フラッシュ、HPバー、影、deathのフェードアウトは従来どおり表示されることを実画面連続撮影で確認。
