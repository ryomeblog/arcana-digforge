# Arcana Digforge

Godot 4.7 / GDScript / GL Compatibility レンダラー / Jolt Physics。デスクトップ下部に常駐する2D放置採掘・拠点攻防ゲーム（モグラ採掘 × ゴーレム大戦争、仮称）。

## 最優先ルール
- 仕様の優先順位：`docs/SPECIFICATION.md` 13章 ＞ 同1〜12章 ＞ `docs/GAME_CONCEPT_v0.4.md`。設計（モジュール・データ・保存）は `docs/DESIGN.md`。実装前に該当章を読むこと。「暫定」は未確定の実装案。
- 調整値はデータ駆動。`data/*.json` は `tools/gen_masters.py` が仕様書の表から生成する（`roles.json` のみ手書き）。生成物を直接編集せず、仕様書を直して `python tools/gen_masters.py` を再実行。
- 既存作品（にゃんこ大戦争など）の素材・キャラクター・名称・ロゴを流用しない。
- `.godot/` はエディタ生成物。読み書き禁止。
- 画面に数値だけを並べない。モグラ・ツルハシ・ゴーレム・敵・鉱石・素材・採掘所背景には画像があり、モグラは個体ごとにモーションを持つ。

## 資材
- 一覧は `docs/ASSET_LIST.csv`（UTF-8 BOM付き）。資材を追加・作成したら `status` 列と `path` 列を更新する。
- 画像資材は codex で作成。BGM は music-composer MCP（MIDI → fluidsynth + `C:/tools/soundfonts/FluidR3_GM.sf2` でWAV化）、効果音は game-sfx MCP で作成。
- 配置先は `assets/images/`（bg, bases, moles, pickaxes, golems, enemies, items, ui, fx）と `assets/audio/`（bgm, sfx）。
- ゴーレム・敵のアニメーションシートを追加・差し替えたら、`python tools/assets/unit_sheet_qa.py <unit> --out _work/qa/<purpose>` で全フレームのコンタクトシートを残して目視確認する。
- FXシートを追加・差し替えたら、`python tools/assets/normalize_fx_display.py --out _work/qa/fx_scale_normalization.json` で表示スケール・alpha補正メタデータを再生成する。
- 画像確認でGIFを直接 `read` に渡さない。GIFを作った場合は代表フレームPNGまたはPNG/WebPコンタクトシートに変換してから視覚確認する（モデルAPIがGIFを受け付けず、会話履歴に入ると以後の要求が失敗するため）。

## 構成（DESIGN 3章）
- `scenes/` main.tscn（左70%戦線・右30%採掘）、battle / rest / mining / ui
- `scripts/core/` GameClock（固定ステップ0.1秒）、MasterRepository（JSON読込・参照検証）、GameState、StageController
- `scripts/systems/` mining / spawn / battle / rest（UI非依存のシミュレーション）
- `scripts/services/` inventory / progression / collection / save
- `data/` マスター JSON、`tools/` 生成スクリプト、`tests/` ヘッドレステスト

## コーディング規約
- GDScript、型ヒント必須（`var x: int`, `func f() -> void`）。
- インデントはタブ、UTF-8、LF（`.editorconfig` / `.gitattributes` 準拠）。
- ロジックは UI 非依存でテスト可能に。UI は状態表示とコマンド送信のみ（在庫を直接変更しない）。
- ゲーム進行は GameClock の固定ステップで進め、描画 FPS と分離。最小化中も進行する。
- 乱数は注入可能なシード付き `RandomNumberGenerator` を経由。
- 在庫・G・素材の増減は原子的に（不足時は何も消費しない）。

## テスト
Godot 4.7.1 console 版で実行。バイナリのパスは環境変数 `GODOT` または `_work/godot471/` 配置を前提とし、ドキュメント中の `G` は読み替えること。
```sh
"$G" --headless --path . --import                       # 初回・アセット追加後
"$G" --headless --path . -s res://tests/run_tests.gd    # マスター検証・受け入れテスト（シート構造と軽量品質警告を含む）
"$G" --headless --path . -s res://tests/sim_opening.gd  # 序盤60分の自動周回シミュレーション
python tools/assets/sheet_quality.py --out _work/qa/sheet_quality.json  # 存在・占有率・alpha・フレーム差分の詳細レポート
python tools/assets/normalize_fx_display.py --out _work/qa/fx_scale_normalization.json  # FX表示スケール正規化メタデータの再生成
"$G" --headless --path . -s res://tests/sim_player.gd -- --min=180 --seed=42  # 遊び方に近い自動プレイ（バランス調整用）
"$G" --path .                                           # ゲーム起動（画面下端に常駐）
"$G" --path . -- --shot=<dir> --menu=mole [--tab=..]    # 画面を PNG 保存して終了（確認用）
```

## Godot MCP 運用
- 検証は godot-mcp で行う：.gd 編集後は `stop` → `run` で反映（再起動不要）。
- `project.godot` を直接編集したら `godot_project check_stale` を実行。
- スクリーンショットは外観確認のみ最小限に。値の確認は `godot_runtime_state` を優先。
