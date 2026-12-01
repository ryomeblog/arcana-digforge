extends SceneTree
## 序盤シミュレーション：初期状態（13章）で S1 を自動周回し、勝敗と経済の推移を出す。
##   godot --headless --path . -s res://tests/sim_opening.gd

const MINUTES := 60


func _initialize() -> void:
	var repo := MasterRepository.load_default()
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	var s := GameState.new_game(repo)
	var mining := MiningSystem.new(repo, rng)
	var battle := BattleSystem.new(repo, rng)
	var eco := Economy.new(repo, rng)
	battle.start_round(s)
	var steps := int(MINUTES * 60 / GameClock.STEP)
	var first_win := -1.0
	for i in steps:
		mining.step(s, GameClock.STEP)
		battle.step(s, GameClock.STEP)
		for e: Dictionary in battle.events:
			if e["type"] == "result" and e["win"] and first_win < 0.0:
				first_win = i * GameClock.STEP
		battle.events.clear()
		battle.floats.clear()
		mining.gains.clear()
		# 簡易ボット：買えるならモグラ・銅のツルハシを買い、G02 を編成に入れる
		if i % 50 == 0:
			if eco.buy_mole(s) == "":
				print("  %5.1f分 モグラ追加（%d体）" % [i * GameClock.STEP / 60.0, s.moles.size()])
			for gid in ["G03", "G02"]:
				if not s.lineup.has(gid):
					eco.lineup_toggle(s, gid)
		if i % 6000 == 0:
			var m: Dictionary = s.moles[0]
			print("  %5.1f分 G=%d 石ころ=%d 砂岩=%d 石炭=%d ｜ ゴンタ Lv.%d 体力%d%% ｜ 勝%d 敗%d ｜ 自陣%d 敵陣%d 味方%d 敵%d" % [
				i * GameClock.STEP / 60.0, s.gold, s.ore("O01"), s.ore("O02"), s.ore("O03"), int(m["level"]),
				int(float(m["stamina"]) / Rules.stamina_max(int(m["level"]), int(m["rebirth"])) * 100),
				int(s.stats["wins"]), int(s.stats["losses"]), int(battle.home_hp), int(battle.enemy_hp), battle.count("g"), battle.count("e")])
	print("結果（%d分）: 勝%d 敗%d、初勝利 %s、到達ステージ S%d、G=%d" % [MINUTES, int(s.stats["wins"]), int(s.stats["losses"]),
		("%.1f分" % (first_win / 60.0)) if first_win >= 0 else "なし", s.cleared + 1, s.gold])
	quit(0)
