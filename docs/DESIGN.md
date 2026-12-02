# モグラ採掘 × ゴーレム大戦争 — 基本・詳細設計 v1.0

## 1. 技術方針
Windows優先、Godot 4 / GDScript、ローカル完結。横長ボーダーレスウィンドウを利用可能な画面領域の下端に配置（初期高さ280px、幅は画面幅、最前面切替）。タスクバーを覆わない。詳細設定は別ウィンドウまたは展開パネル。最小化中も処理し、アプリ終了中は進行しない。OSスリープ中も進行対象外。いずれも暫定。

## 2. 構成
|モジュール|責務|
|---|---|
|GameClock|固定ステップ0.1秒、単調時計、描画から分離|
|MasterRepository|JSON読み込み、ID・参照・範囲検証|
|GameState|永続状態の唯一の所有者|
|InventoryService|在庫・Gの原子的増減|
|MiningSystem|採掘進捗、抽選、経験値、疲労|
|SpawnSystem|優先順、CT、鉱石消費、出撃枠|
|BattleSystem|移動、索敵、攻撃、効果、拠点、ボス|
|RestSystem|自然回復、差し入れ、対象再選択|
|StageController|戦闘/休憩/結果待機、周回ID|
|ProgressionService|購入、製作、強化、転生、育成|
|CollectionService|ガチャ、合成、図鑑|
|SaveService|バージョン移行、原子的保存、復旧|
|UIController|状態の表示とコマンド送信。直接在庫変更禁止|

## 3. プロジェクト構成
```text
project.godot
scenes/main.tscn
scenes/battle/arena.tscn
scenes/rest/lounge.tscn
scenes/mining/mine.tscn
scenes/ui/{shop,forge,gacha,fusion,catalog,mole,settings}.tscn
scripts/core/{game_clock,game_state,stage_controller}.gd
scripts/systems/{mining,spawn,battle,rest}.gd
scripts/services/{inventory,progression,collection,save}.gd
data/{ores,mines,pickaxes,golems,enemies,stages,loot,fusion,abilities}.json
tests/
```

## 4. データ設計
マスターは SPECIFICATION.md のIDを使用。IDは表示名と独立し変更しない。
|データ|主なフィールド|
|---|---|
|MoleState|id, level, xp, rebirth, stamina, pickaxeInstanceId, miningProgress, resting|
|PickaxeInstance|id, masterId, upgrade|
|GolemState|masterId, unlocked, copies, level, enabled, priority, cooldownRemaining|
|Inventory|gold, oreCounts, materialCounts|
|StageState|mode, stageId, previousBattleId, roundId, baseHp, enemyHp, bossSpawned, nextEnemyTime, resultTimer|
|UnitRuntime|id, masterId, side, x, hp, attackTimer, effects, teaDelivered|
|SaveRoot|schemaVersion, inventory, moles, equipment, golems, stageSelection, unlocks, statistics, settings, rngState|

GolemStateのcopiesは合成用、unlockedは永久解放。戦闘ユニットは永続個体と別。鉱石/G/素材は非負整数、体力・時間は浮動小数点、通貨は64bit整数で上限検証。マスターの能力は abilityId とパラメータで管理。

## 5. 更新処理
各tickで入力コマンド→体力・自然回復→採掘進捗と抽選→CT減算→生成→敵出現→移動・攻撃/差し入れ→勝敗判定→報酬確定→UI通知。採掘進捗は実効速度×dtを加算し1以上の間抽選、1を減算。乱数は注入可能にする。攻撃は同tickのダメージを集計して適用。勝敗判定後はユニット更新停止、3秒後に同ステージ再戦。採掘は待機中も継続。

## 6. ステージ遷移
戦闘→休憩：確認後、戦闘ユニットと拠点進捗を破棄、報酬なし。休憩対象を1〜5体選択。CT・在庫・体力保持。休憩→戦闘：対象全員を採掘へ戻し、直前の戦闘を新規開始。未配達ゴーレムは消滅し返金なし。通常戦闘間の変更は次周回から適用。休憩中の対象変更は即時。満タンでも手動復帰まで休憩。自動ステージ切替なし。

## 7. UI設計
|画面|操作・表示|
|---|---|
|常駐メイン|左70%戦線（左端に敵陣、右端に自陣）、右30%採掘断面（採掘所別の背景、4箇所の穴で採掘モーション）、ステージ選択、G、体力、鉱石、生成スロットとCT、各機能入口|
|休憩|左端（敵陣位置）に休憩施設と飲茶モーションのモグラ、右の自陣からお茶を運ぶゴーレム、対象選択、自然/追加回復表示|
|モグラ|5枠、個体別2Dイラスト（待機モーション）、Lv/XP/転生/体力/速度、装備中ツルハシ画像、装備変更、転生確認|
|採掘所|20カ所のカード一覧（タップで選択、選択中は枠の色で表示。ボタンなし）、解放条件、鉱石と個体別確率、非対応警告|
|編成|解放済みゴーレムのカード一覧。タップで選択／解除、選択中は枠の色＋右上のチェックマーク。選択中のみ戦場の生成スロットに表示。優先順位、費用・CT|
|ショップ|モグラ、ツルハシ、価格、購入可否|
|製作所|製作・強化、素材差分、速度比較|
|ガチャ|筐体、1回/10回、確率一覧、演出スキップ、結果・重複数、10連結果の個別再生|
|合成|素材2体、結果、所持数、費用、確認|
|図鑑|50種、絞り込み、能力、育成、レシピ|
|アイテム|所持品の一覧（タブ：ツルハシ／鉱石／素材）。画像・名前・所持数・強化値・装備中のモグラ。ツルハシを選んでモグラに装備|
|設定|最前面、高さ、音量、描画FPS、保存|

### ガチャの表示と取引

CollectionService が1回の操作で費用消費・抽選・解放・重複付与を確定する。UI は保存成功後に、排出順・レア度・NEW を含む確定済みの結果を受け取り、演出を再生する。失敗時は購入操作に戻り、演出を開始しない。再生やスキップから取引コマンドを再送しない。

|演出|画像・効果音|
|---|---|
|投入・クランク|筐体を寄りで見せ、投入音、クランクの回転と段階音を同期させる|
|落下・揺れ|カプセルを落とし、着地音のあとに小さく揺らす|
|発光・開封|レア度色でカプセルを照らし、光の筋と開封音を同期。UR は虹のオーラを重ねる|
|カードのめくり・登場|裏面からレア度別の表枠へ切り替え、立ち絵・名前・星・NEW を表示。SR 以上は高レアジングル|
|10連の結果|排出順のカード一覧に重複数を表示。選んだカードの登場演出は何度でも再生できる|

スキップ操作は現在の画面演出とその効果音を止め、1回なら登場結果、10連ならカード一覧へ遷移する。効果と音の発火点は Godot のアニメーショントラックに揃える。

## 8. 保存・障害対策
user://save.json に一時ファイル経由で保存、直前の正常版をバックアップ。30秒間隔と購入・報酬・合成・転生直後に保存。報酬と周回確定を同じスナップショットに記録。失敗時は取引をロールバックし再試行を表示。再起動時は戦闘を新規開始、休憩選択・体力・在庫・CT・採掘進捗を復元。旧版の体力欠損は満タンで移行。破損時はバックアップ、両方破損ならユーザー確認。二重起動を防ぐ。

## 9. 非機能・テスト
目標（未測定）：描画30FPS、最小化時描画停止、味方/敵各50体上限、8時間連続稼働でメモリ増加を監視。固定乱数で採掘・ガチャ・ドロップを再現。境界テスト：Lv1/1000、転生0/100、体力20%、同時生成、素材不足、ボス閾値、同時拠点破壊、差し入れ対象満タン、セーブ中断、全レシピ到達性。実装前にマスターの参照検証を自動化。

## 10. 実装順序
1. 常駐ウィンドウ、採掘、在庫、初期ゴーレム、戦闘と周回。
2. 疲労・休憩ステージ・差し入れ、セーブ。
3. 全マスター、ショップ・製作・転生・育成。
4. ガチャ・合成・図鑑、全画面、演出。
5. 自動シミュレーションで経済・戦闘・長期育成を調整。

未確定：正式タイトル、アート、OS追加対応、オフライン進行、能力の具体倍率、経済バランス。実装済みではなく設計案。
