#!/usr/bin/env bash
# 画像生成キュー（ランナーは常に1本だけ。順番に実行。生成済みの画像は自動で飛ばす）
#   1) 新ゴーレム（バイブル準拠）の基準画像
#   2) 画面カンプに要る素材：アイコン、メニューの室内背景と店主、UI 部品、ガチャ素材、拠点（損傷・破壊差分含む）、共通エフェクト、自陣小物
#   3) 敵の基準画像  4) ゴーレムの演出キーフレーム  5) 敵の演出キーフレーム  6) 残りの基準画像  7) 残りの派生
# codex の利用上限に当たったら run_codex.py が解除時刻まで待って自動再開する。
# 止めるときは run_queue.sh の bash と run_codex.py の python の両方を止めること（TaskStop だけでは bash が残る）。
cd "$(dirname "$0")/../.."
R="python -X utf8 tools/assets/run_codex.py --parallel 6"
$R --only golemv2_ --base-only --skip "_fx_"
for p in icon_ room_ npc_ ui_ gacha_ base_ fx_ home_ app_; do $R --only "$p"; done
$R --only enemy_ --base-only            # 敵 E09〜E30 の基準画像（敵のバイブル準拠）
$R --only nav_                         # 下部メニューのアイコン
$R --only golemv2_
$R --only enemyv2_
$R --base-only
$R
echo QUEUE_DONE
