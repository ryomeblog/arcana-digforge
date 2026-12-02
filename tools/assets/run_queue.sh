#!/usr/bin/env bash
# 画像生成キュー（ランナーは常に1本だけ。順番に実行）
#   1) 新ゴーレム（バイブル準拠）の基準画像  2) ゴーレムの演出キーフレーム
#   3) 残りの基準画像  4) 残りの派生（拠点の損傷差分・エフェクト等）
# codex の利用上限に当たったら run_codex.py が解除時刻まで待って自動再開する。
cd "$(dirname "$0")/../.."
R="python -X utf8 tools/assets/run_codex.py --parallel 6"
$R --only golemv2_ --base-only --skip "_fx_"
$R --only golemv2_
$R --base-only --skip "^enemy_E\d+_(cast|hit|circle)"
$R --skip "^enemy_E\d+_(cast|hit|circle)"
echo QUEUE_DONE
