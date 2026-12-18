# DF-FX-07 着弾FX位置レポート

## 原因

戦闘UI は FX の target 座標を実際の命中処理から受け取らず、`BattleView._target_of()` で「前方にいる最も近い相手」を毎フレーム推定していた。対象死亡・すれ違い・前方不在時には推定対象が消え、fallback が相手拠点前面になるため、着弾FX が拠点側や攻撃者側に飛んで見えた。

またシート再生の `kind=slash` は anchor を見ずに常に武器位置へ配置していた。このため `anchor=target` の斬撃・電撃アークだけデータどおりの対象位置に出なかった。

## 修正

- `BattleSystem` が実際に命中した場所を `hit_x`、種別を `hit_target_kind`、対象uidを `hit_target_uid`、命中回数を `hit_seq` として記録する。
  - 通常攻撃: 実対象 `t["x"]`
  - メイジ・ボスの範囲攻撃: 範囲中心となった実対象 `t["x"]`
  - ヒーラー: 実際に回復した味方の位置
  - 拠点攻撃: 拠点前面
- `BattleView` は `hit_x` を優先し、まだ一度も命中していない初回だけ従来どおり前方対象を推定する。
- 対象死亡後・射程外・すれ違い後は、拠点へ fallback せず、最後に実際に命中した位置を保持する。
  - 攻撃モーションは命中予測で先行再生され、固定ステップの命中確定と数フレームずれることがある。命中確定まで impact を抑制すると正常な着弾も消える恐れがあるため、最後の実命中位置を残す方式を選んだ。
  - これにより「存在しない対象へ永続的に攻撃し続ける」のではなく、直前の命中・撃破位置へ残像的に出る挙動になる。
- 拠点そのものを攻撃した場合は `hit_target_kind=base` として拠点前面を記録するため、拠点攻撃FXは従来どおり拠点に出る。
- シート再生の slash は `anchor` を保持し、`target` / `ground_target` / `sky_above_target` では対象位置、`weapon` / `self` では従来どおり術者・武器位置に出す。

## anchor監査

- `anchor=target` の slash 系: `G22 slash_hit_sparks`, `G33 chain_arc_jump`, `E17 shadow_x_slash`
- これらは名称・phase・sync から対象側に出る意図と判断し、データ側anchorは変更しない。今回はコード側がanchorを無視していた問題を修正した。
- `G06/G08/G12/G15/G22/G30/G34/G42/G47` などの weapon slash と `E07/E16/E18/E26` の enemy weapon slash は武器振りの演出なので、従来どおり攻撃者側に残す。
- charge / self / weapon anchor は一律に敵位置へ移さない。

## 機械テスト

`tests/run_tests.gd` に `test_battle_hit_fx_target` を追加した。

- 実対象座標・種別・uidが記録される
- 対象消滅後も実命中座標を保持し、拠点前面へ飛ばない
- 拠点攻撃時だけ命中位置が拠点になる
- `anchor=target` の slash シートは対象位置に出る
- `anchor=weapon` の slash シートは武器位置に残る

結果: **442 checks / 0 failures**

## 実機証跡

撮影は `--shot` / `--burst` を使用。GIFとPNGコンタクトシートを残した。

- 近接・対象死亡直後・すれ違い
  - before: `_work/qa/dffx07-before-close/zoom_contact.png`, `_work/qa/dffx07-before-close/playback.gif`
  - after: `_work/qa/dffx07-after-close/zoom_contact.png`, `_work/qa/dffx07-after-close/playback.gif`
- 遠距離
  - before: `_work/qa/dffx07-before-ranged/zoom_contact.png`, `_work/qa/dffx07-before-ranged/playback.gif`
  - after: `_work/qa/dffx07-after-ranged/zoom_contact.png`, `_work/qa/dffx07-after-ranged/playback.gif`
- 対象死亡後に拠点へ向かう移行
  - before: `_work/qa/dffx07-before-basewalk/zoom_contact.png`, `_work/qa/dffx07-before-basewalk/playback.gif`
  - after: `_work/qa/dffx07-after-basewalk/zoom_contact.png`, `_work/qa/dffx07-after-basewalk/playback.gif`
  - 比較: `_work/qa/dffx07-compare-basewalk.png`
- 拠点攻撃
  - before: `_work/qa/dffx07-before-base/zoom_contact.png`, `_work/qa/dffx07-before-base/playback.gif`
  - after: `_work/qa/dffx07-after-base/zoom_contact.png`, `_work/qa/dffx07-after-base/playback.gif`
- `G33 chain_arc_jump` の target slash
  - before: `_work/qa/dffx07-before-chain/zoom_contact.png`, `_work/qa/dffx07-before-chain/playback.gif`
  - after: `_work/qa/dffx07-after-chain/zoom_contact.png`, `_work/qa/dffx07-after-chain/playback.gif`

目視では、after の `G33` で青い chain arc が敵位置に出ること、weapon slash は攻撃者側に残ること、拠点攻撃では拠点前面に着弾することを確認した。
