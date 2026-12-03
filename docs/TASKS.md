# 残タスク（引き継ぎ用）

最終更新: 2026-12-02 夜（Claude Code）。Claude Code のセッション上限で止まった場合、Codex など別のエージェントがこのファイルから続きを行う。完了したら [ ] を [x] にし、日付と結果を追記すること。

## 現在の状況（まとめ）
| 領域 | 状態 |
|---|---|
| 仕様・設計 | 13章・設計書7章にユーザー指定のUI要件・ガチャ演出の流れ・モグラ8体などを追記済み。未確定事項は 8 章 |
| ゴーレムのデザインバイブル | 完成（50体、モーション321・演出240）。ユーザー確認待ちの判断事項あり（2.5-5） |
| 画像素材 | 新ゴーレム基準画像50体 完成（品質確認済み）。アイコンの途中で codex 上限 → 12-03 05:00 ごろ自動再開。キュー順：アイコン→店内背景・店主→UI→ガチャ→拠点→共通エフェクト→自陣小物→ゴーレム演出→残り |
| BGM・効果音 | BGM 17曲・効果音 98点・ゴーレム固有技 71点 完成（固有技は試聴未実施） |
| アニメーション | カットアウト方式で決定。ゴンタの採掘30fはユーザー確認待ち。全キャラ分は未着手 |
| 画面デザイン（Claude Design） | 全23面。うち17面公開済み（新ゴーレム反映）。6面はアイコン生成待ち（4-2） |
| ゲーム本体（Godot） | ロジック層とテストのみ復元（146チェック合格）。UI・描画は未着手 |
| リポジトリ | ローカルにコミット済み（9章）。GitHub のリポジトリが無く push 未完了 |

## 0. 前提（必読）
- 仕様の優先順位：`docs/SPECIFICATION.md` 13章 ＞ 同1〜12章 ＞ `docs/GAME_CONCEPT_v0.4.md`。設計は `docs/DESIGN.md`。
- **品質目標：高品質ソシャゲ／FF レベル。絶対に妥協しない。** 細部の粒度の例：モグラのツルハシ振り下ろしは 30 フレーム、ゴーレムごとに固有のモーションと攻撃演出、自陣の家一つまで作り込む、ガチャ演出は特にこだわる（ソシャゲ水準）。
- 画風：手描き風 2D イラスト（太めの焦げ茶線・セル塗り・可愛く読みやすいシルエット）。指示書は `tools/assets/style.md`。
- 旧実装（Godot のコード描画の仮絵版）とワイヤーフレームはユーザー判断で破棄済み。**ワイヤーフレームの見た目を再現しない。コードで描いた仮絵で実装しない。** 実画像で作る。画面の見本は Claude Design のカンプ（4章）。
- 画面はゲームとして作り込む：フォーム部品（チェックボックス・セレクト）で操作を作らない。数値だけを並べず必ず画像を見せる。
- 既存作品（にゃんこ大戦争など）の素材・キャラ・名称は流用しない（ジャンルの仕組みのみ参考）。
- Godot 4.7.1：`G=/c/Users/homeb/Downloads/Godot_v4.7.1-stable_win64.exe/Godot_v4.7.1-stable_win64_console.exe`
- マスターデータ：`data/*.json`（`python tools/gen_masters.py` が仕様書の表から生成。`roles.json`・`visuals.json`・`golem_designs.json` は手書き／別スクリプト）。

## 1. 画像素材（codex で生成）
仕組み：
- `python tools/assets/asset_plan.py` … 全資材の唯一の定義。`docs/ASSET_LIST.csv`（最終資材 838 件）と `_work/jobs.json`（画像ジョブ 1,844 件）を出力。ゴーレムは `data/golem_designs.json` に従う（ジョブ名 `golemv2_*`）。
- `python tools/assets/run_codex.py --parallel 6 [--base-only] [--only <接頭辞>] [--skip <正規表現>]` … codex で並列生成。出力 `_work/raw/<job>.png`。既存はスキップ（再開可能）。`ref` 付きジョブは参照画像を `-i` 添付して同一キャラ・同一演出の派生を描かせる。**codex の利用上限メッセージを検知すると解除時刻まで全ワーカーが待って自動再開**（上限による失敗は試行回数に数えない）。ログ `_work/progress.log`、`_work/logs/`。
- `bash tools/assets/run_queue.sh` … 生成キュー。1) 新ゴーレム基準画像 2) アイコン（icon_）3) メニューの室内背景（room_）4) 店主（npc_）5) ゴーレム演出キーフレーム 6) 残りの基準画像 7) 残りの派生、を順に1本ずつ実行。キューを止めるときは TaskStop だけでは `run_queue.sh` の bash が残るので、bash と run_codex.py の両プロセスを止めること。**ランナーは常に1本だけ**（2本同時で上限に早く当たった前例あり。確認：PowerShell `Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? CommandLine -match 'run_codex'`）。
- `python -X utf8 tools/assets/build_assets.py` … 生画像 → 最終資材（余白調整、差分の整列、背景切り出し、シート＋JSON、ASSET_LIST の状況更新）。
- `_work/` は git 管理外（生画像は約 5GB）。

- [ ] 1-1 基準画像を生成。2026-12-02 夜時点で 453 枚生成済み。12-03 0:14 に新ゴーレム50体の基準画像から再開（12-02 19:45〜の実行は run_codex.py のロック二重取得で停止していた→RLock に修正。画像生成側の上限 HTTP 429 は resets_in_seconds を読んで待つよう修正）。
- [ ] 1-2 生成画像の品質チェック（画風の統一、透過、向き：味方は左向き・敵は右向き、文字が入っていない、見切れ）。不良は `_work/rejected/` に退避して再生成。G18・G28 の旧基準画像は端切れで退避済み（新デザインで再生成される）。 2026-12-03：新ゴーレム基準画像50体を一覧で確認、画風・品質とも良好。向きは大半が左向き、アイアン(G04)など正面寄りのものはエンジン側で左右反転して統一する。
- [x] 1-3 2026-12-02、nav_items、ui_check_badge、ui_frame_selected を生成し確認。
- [ ] 1-4 共通エフェクト（fx_*、ガチャ用 fx_gacha_*）の派生フレーム生成（キューの 4) で実行）。
- [ ] 1-5 拠点の損傷・破壊差分、出撃ゲートの開閉、自陣小物（家・倉庫・トロッコ等）の生成（キューの 3)〜4) で実行）。
- [x] 1-6 2026-12-02、`build_assets.py` を追加。
- [x] 1-7 2026-12-03 ツルハシ・鉱石・鍛造片・転生石・コアのアイコン 111点を生成・確認・assets へ取り込み。C28（コア）は生成失敗、SP02（疾風のツルハシ）は端切れで _work/rejected へ退避 → どちらもキュー後段で再生成。UI アイコン（icon_gold 等7点）は未生成。
- [x] 1-8 2026-12-03 メニュー画面の舞台：室内背景4枚と店主4人（道具屋ポポじい・鍛冶師ガンテツ・賢者ルーナ・司書ミミ、各 通常/喜び/会話）を生成・確認・assets へ取り込み。

## 2. キャラクターアニメーション（カットアウト方式）
方針（2026-12-02 決定）：1枚絵を何十枚も別々に生成するとキャラがぶれるため、**キャラをパーツに分割し、関節まわりに回してキーフレーム補間する方式**（Spine/Live2D と同じ考え方）で 30 フレーム以上の滑らかなモーションを作る。
- パーツ分割：codex に基準画像を渡し、パーツ（同一キャンバス・元位置・隠れ部分は描き足し）と `pivots.json`（関節座標）を作らせる。プロンプト例は末尾の付録。ゴーレムのパーツ分割案は `data/golem_designs.json` の `parts`。
- 焼き出し：`python -X utf8 tools/assets/rig_render.py <parts_dir> tools/assets/motions/<motion>.json <out_dir> --pivots tools/assets/rigs/<char>.json` → 横並びスプライトシート＋確認用 GIF＋JSON。腕は2節（上腕・前腕）＋IK に対応済み。
- [ ] 2-1 ゴンタの採掘 30 フレーム（打撃フレーム14）。手が柄から離れないことをコマ一覧で確認済み。**ユーザー確認待ち**。`_work/rig/mole1_v2/mole_dig.gif`、`contact.png`。Claude の気付き：振りかぶりで柄が顔の前を横切る（頭の後ろを通すよう重なり順を変えたい）、腕がやや小さい。
- [ ] 2-2 モーション定義：モグラ（待機呼吸・まばたき／採掘／休憩飲茶／歓喜）。ゴーレムはバイブルの `motions`（idle・walk/fly・攻撃・技・hurt・death・spawn など、各キャラ固有）。各 24〜30 フレーム以上、大技 45〜90f。
- [ ] 2-3 全キャラ（モグラ 8、ゴーレム 50、敵 30）のパーツ分割と焼き出し。`rig_render.py` をキャラごとのパーツ構成（翼・尻尾・武器・マント等）に一般化する必要あり。
- [ ] 2-4 Godot 側の再生：焼き出したシートを AnimatedSprite2D／AnimationPlayer で再生。攻撃演出はバイブルの `effects[].sync`（例 `attack_rollrock@24`）で同期し、`anchor`（self/weapon/projectile/target/ground_target/sky_above_target）の位置に出す。対象は被弾モーション。

## 2.5 ゴーレムの再デザインと固有モーション・演出（2026-12-02 ユーザー指示）
- レアリティが上がるほど、美少女（メイド・アイドル。モンスターにはしない）、かっこいい剣士、ドラゴン、悪魔など中二心をくすぐるかっこいい存在にする。
- モーションと攻撃演出は一律ではなく、ゴーレムごとの個性に合わせて必要な数だけ作る（例：岩を担ぐゴーレム＝岩を転がす攻撃モーション＋転がる岩＋範囲の着弾演出。ドラゴン＝飛行＋上空から地上へ吹きかかる炎のブレス＋燃え広がる炎）。
- [x] 2.5-1 2026-12-02 デザインバイブル完成：`data/golem_designs.json`、`docs/GOLEM_BIBLE.md`（50体：外見・攻撃の仕組み・パーツ分割案・モーション一覧・演出一覧・効果音）。内訳：ゴーレム型21、美少女8（メイド4・アイドル4）、剣士4、悪魔4、ドラゴン3、獣3、騎士2、機械2、その他3。再生成・検証 `python tools/bible/build.py`。
- [ ] 2.5-2 バイブルの画像生成：取り込み済み（`golemv2_*`、基準画像50＋演出キーフレーム）。演出は手描きキーフレーム（4〜6枚）を codex で作り、エンジン側で補間・パーティクル・発光を重ねて30fps相当にする。生成キュー実行中。
- [ ] 2.5-3 新ゴーレム50体の基準画像の確認（ユーザーに見せる）。旧デザインの G01〜G41 の立ち絵（`assets/images/golems/*_portrait.png`）は新デザインで置き換える。
- [ ] 2.5-4 敵30体も同じ考え方で固有モーション・演出を設計（敵のデザインバイブル）。未着手。敵の共通攻撃演出ジョブ（`enemy_E*_cast/hit/circle`）は生成から除外中。
- [ ] 2.5-5 バイブルの判断待ち事項（ユーザー確認）：
  - G30 ドラゴンの「3回に1回、空からブレス」は仕様外の演出ルール（ダメージは範囲斬撃のまま）
  - G23 フロストの素材が時空晶（氷系ではない）→「時を凍らせるメイド」
  - バフ・バリアの再付与間隔（仮 10〜20 秒）、反撃・鈍足の発動条件、拠点特攻の専用モーション等が仕様に未定義
  - 攻撃間隔1.5秒に60〜90fの大技をどう収めるか（大技だけ間隔を延ばす／動きを速める）
- [ ] 2.5-6 固有技の効果音：47件すべて作成済み（WAV 71ファイル `assets/audio/sfx/golem_G*.wav`、対応表 `tools/audio/golem_sfx_map.csv`、再生成 `python tools/audio/sfx_golem_build.py`）。**試聴未実施**：合成音声系（G25・G45 の笑い、G37、G20/G30 の咆哮、G38、G48、G26）を優先して試聴→修正。ループ5件は Godot のインポートでループ設定が必要。

## 3. 音
- [x] 3-1 2026-12-02 BGM 全17曲（`assets/audio/bgm/`、OGG、ループ継ぎ目計測済み）。
- [x] 3-2 2026-12-02 効果音 98点（`assets/audio/sfx/`、`tools/audio/sfx_manifest.csv`）。
- [x] 3-3 2026-12-02 追加分を資材一覧に反映。
- [ ] 3-4 全音の試聴（BGM・効果音・固有技）。ゲーム内での確認は 7-6。

## 4. 画面デザイン（Claude Design）
キャンバス：https://claude.ai/artifact/AuPwc136VzQVEMjb9eJd5j （ソースの控え `docs/design/`）
- [x] 4-1 8画面：常駐メイン、モグラ、採掘所（枠の色で選択・ボタンなし）、編成（枠の色＋右上チェック・選択中のみ戦場へ）、アイテム（所持ツルハシ＋装備させるモグラ選択）、ガチャ演出の流れ（5コマ）、ステージ選択、設定。2026-12-02 ユーザー評価「とても良い」。
- [x] 4-2 追加画面15面（ショップ・製作所・合成・図鑑・アイテム鉱石/素材・モグラの配置・転生・ゴーレム育成・休憩/ボス/勝利）を作成し、2026-12-03 10:40 に全画像（店内背景4・店主4人・勝利/ボスの帯・敵陣の破壊差分）を差し込んで全23面を公開（Version 16）。
  - 2026-12-03 08:30：アイコン111点を確認・アップロードし全23面を公開（Version 14）。残る差し込み口は店内背景4・店主（npc_*）・勝利/ボスの帯・敵陣の破壊差分のみ（公開版は透明画像／通常の敵陣で代用）。
- [ ] 4-3 新しい画像への差し替え：新ゴーレム50体はアップロード済み・既存画面（編成・メイン・ガチャ）も差し替え済み。残りはツルハシ・鉱石アイコン、下部ナビのアイコン（nav_*）。

## 5. ガチャ演出（ソシャゲ水準・最重要の一つ）
- [x] 5-1 演出の順序、10連の一覧・個別再生、スキップ時の動作を仕様書13章・設計書7章に追記。カンプは 4-1。
- [ ] 5-2 専用素材の生成（ガチャ背景、レア度別カプセル・登場背景、カード裏・星、光の筋・集中線・虹・紙吹雪・きらめき）。`asset_plan.py` に追加済み、キューで生成。
- [ ] 5-3 効果音・ジングル（ガチャ段階音・jingle_gacha_rare）と同期させて実装。

## 6. UI 要件（ユーザー指定、仕様書13章・設計書7章に記録済み）
- [ ] 6-1 採掘所の選択：ボタンなし。カードのタップで選択、選択中は枠の色を変える。
- [ ] 6-2 編成：解放済みゴーレムを一覧表示。チェックボックス不可。タップで選択／解除、選択中は枠の色＋右上のチェックマーク。選択中のみ戦場（生成スロット）に表示・生成。
- [ ] 6-3 アイテム画面（下部メニュー）：所持品一覧（タブ：ツルハシ／鉱石／素材）。画像・名前・所持数・強化値・装備中のモグラ。
- [ ] 6-4 アイテム画面からツルハシをモグラに装備（同一ツルハシの同時装備不可、装備中なら入れ替え）。
- [ ] 6-5 そのほか全画面：カンプ（4章）どおり。

## 7. ゲーム本体の作り直し（Godot）
旧実装は削除済み（git 履歴 `8f394f4`）。ロジックは復元済み、描画・UI は流用しない。
- [x] 7-1a 2026-12-02 ロジック層（GameClock・MasterRepository・Rules・GameState・Mining/Battle・Economy・SaveService）とテスト（`tests/run_tests.gd` 146チェック、`tests/sim_opening.gd`）を復元。全合格。
- [x] 7-1b 2026-12-03 UI 層の土台：autoload `Game`（scripts/game.gd：固定ステップ進行・シグナル・コマンド・30秒自動保存・`-- --fresh` で保存しない確認モード）、`scenes/main.tscn`、共通部品（GradBox＝カンプのグラデ角丸パネル、GameButton、UIKit、CheckBadge、LockIcon、Toast）、メニューは別ウィンドウ（MenuHost＋MenuScreen 共通枠）。フォント M PLUS Rounded 1c（OFL、assets/fonts）。
- [ ] 7-2 常駐ウィンドウ（画面下端・枠なし・最前面切替・高さ変更・最小化中も進行）。
  - 2026-12-03 済：画面下端・画面幅いっぱい・枠なし・最前面、設計高さ340pxを keep_height で拡縮、最小化・保存して終了。残：高さ変更・最前面切替（設定画面）、二重起動防止。
- [ ] 7-3 戦闘：パララックス背景、拠点（HP に応じて通常／損傷／破壊の差分＋揺れ）、出撃ゲートの開閉、ユニットのモーション、固有の攻撃演出と被ダメ、ダメージ数字、ボス出現演出、勝利／敗北演出、自動再戦。
  - 2026-12-03 済（仮モーション）：遠景のスクロール、拠点（被弾で揺れ）、ユニットは新ゴーレムの立ち絵＋手続きの仮モーション（歩行の上下動と傾き・攻撃の溜めと踏み込み・被弾の白フラッシュとのけぞり・撃破の白飛びと土煙）、大きさは designs の size、ダメージ数字、出撃時のゲートの光、ボス WARNING、勝利／敗北の帯と報酬名、生成スロット（CT ゲージ・費用・出せるとき金縁）。残：カットアウトのモーション・固有技演出・拠点の損傷差分・ゲート開閉に差し替え。
- [ ] 7-4 採掘断面：採掘所別背景、4つの穴、モグラの採掘 30 フレーム、土煙・鉱石獲得演出、疲労でモーションが遅くなる。
  - 2026-12-03 済：採掘所別背景（下端合わせ、4つの坑道の中心に配置）、ゴンタは 30f カットアウト採掘アニメ、他のモグラは立ち絵の仮の振り、実効速度（疲労込み）で再生速度を変える、鉱石獲得・レベルアップの表示、体力ゲージ、採掘所ボタンと産出鉱石の在庫。残：ゴンタ以外のリグ、土煙。
- [ ] 7-5 全メニュー画面をカンプどおり実画像＋UI 素材で。
  - 2026-12-03 済：採掘所（枠の色で選択・確率表）、編成（枠の色＋右上チェック＋出撃順・役割の絞り込み・詳細）、ステージ選択（次の周回から）、モグラ（8体一覧・大きな立ち絵・ステータス・装備・休ませる・転生）、アイテム（3タブ・ツルハシをモグラに装備／入れ替え・鉱石と素材の入手場所と使い道）、ショップ（店主ポポじい・店内背景・ツルハシ6種・モグラ8体と解放条件の進み具合・購入）、設定（最前面・高さ・音量・FPS・ダメージ数字・ガチャ演出・リセット2回確認）。`-- --fresh --shot=<dir> --menu=mole,items,shop,settings` で画面を保存できる。2026-12-03 夜：製作所（製作・強化・合成の3タブ。ガンテツ／ルーナ、魔法陣、素材の過不足）、図鑑（50体・未入手は影・詳細・入手方法・育成、敵、ガチャ排出率）、ガチャ（筐体→クランク3段→カプセル落下と揺れ（色で最高レア予告）→光の筋・集中線・閃光・紙吹雪で開封→カードめくり・登場リング・枠・星・NEW→10連はカード一覧で順にめくり、タップで個別再生。取引は先に確定・保存、スキップ可、効果音を各段に同期）、モグラの配置（穴4・ベンチ4、タップで入れ替え、おまかせ）、転生の確認（魔法陣・宝珠・変化一覧・必要なもの・光の柱とジングル）。`--gold=N --seed=N --pull=1|10 --menu=gacha` で演出の各段階を保存できる。残：休憩ステージ（RestSystem から）、BGM、戦闘・採掘の効果音、カットアウトのモーション。
- [ ] 7-6 BGM・効果音の組み込み（音量設定、常駐向けの控えめな既定値、ループ設定）。
- [ ] 7-7 テストとバランスシミュレーション（序盤シミュでは1体目の体力が約12分で尽き勝率が五分になる。2体目の Lv.100 到達が非常に遠い→要調整）。
- [ ] 7-8 ユーザーのプレイ確認 → 指摘反映。

## 8. 仕様の未確定事項（ユーザー確認待ち）
- [ ] 「50転生で8体稼働」の「稼働」は所持数か（穴は4箇所なので、同時採掘は最大4体と解釈）。
- [ ] 特殊ツルハシ：「生産速度2倍」＝採掘速度2倍の解釈でよいか。修行のツルハシのレシピ、疾風のツルハシのドロップ先が未定。
- [ ] 休憩所ステージと「待機中のモグラは回復」の関係。
- [ ] 2.5-5 のバイブル判断事項。

## 9. リポジトリ
- [x] 9-2 2026-12-02 夜、これまでの変更をローカルにコミット。
- [ ] 9-1 GitHub にリポジトリ `ryomeblog/arcana-digforge` が無いため push 未完了（このPCに gh CLI なし）。作成後：`git remote add origin https://github.com/ryomeblog/arcana-digforge.git && git push -u origin main`。

## 付録：パーツ分割プロンプト（mole1 で成功したもの）
```
You are preparing a hand-drawn 2D game character for CUTOUT (skeletal) animation, like Spine/Live2D used in commercial mobile games.
The attached image ./ref.png (1024x1024, transparent) is the mole miner character. Split it into separate PART LAYERS so an animator can rotate the arms and pickaxe to make a smooth 30-frame pickaxe swing.
Required output files in the current directory, each 1024x1024 RGBA, transparent, with every part in EXACTLY its original position and scale (stacking all layers in the listed order must reproduce ref.png):
1. part_back_arm.png  - the arm/paw behind the body (if any), hidden part completed.
2. part_body.png      - torso, legs, tail, belly, satchel and straps WITHOUT arms and pickaxe; inpaint hidden areas in the same style.
3. part_head.png      - head with helmet, lamp, face and ears (complete; slightly overlap the neck).
4. part_pickaxe.png   - the whole pickaxe alone (complete).
5. part_front_arm.png - the front arms/paws gripping the pickaxe, complete.
Use your image generation / editing tool with ref.png as the reference for each part, then align each result to the original position precisely (Python + Pillow allowed). Write pivots.json with joint pixel coordinates: shoulder, back_shoulder, neck, grip, hip/ground. Save composite_check.png = all layers stacked.
```
実行：`codex exec --skip-git-repo-check -s workspace-write -i ref.png -`（プロンプトは標準入力）。
