extends SceneTree
## 実際の遊び方に近い自動プレイで序盤〜中盤の進み方を測る（バランス調整用、DESIGN 7-7）。
##   godot --headless --path . -s res://tests/sim_player.gd -- [--min=180] [--seed=42] [--quiet]
## ボットの方針：
## - 採掘中のモグラが全員「限界」（体力20%以下）になったら休憩所へ。全員ほぼ満タン（95%）で戦闘へ戻る。
## - 買える順に：次の等級のツルハシ → モグラ追加 → ガチャ（1回）。新しいツルハシは一番レベルの高いモグラへ。
## - 採掘所ごとに材料を掘れるゴーレムを強い順に10体選び、合計が最大の採掘所と編成にする。コアがあれば育てる。
## - 今のステージを初クリアしたら次へ。上位ステージで2連敗したら1つ戻って周回する。

var minutes := 180
var seed := 42
var quiet := false


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--min="):
			minutes = int(a.substr(6))
		elif a.begins_with("--seed="):
			seed = int(a.substr(7))
		elif a == "--quiet":
			quiet = true
	var repo := MasterRepository.load_default()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var s := GameState.new_game(repo)
	var mining := MiningSystem.new(repo, rng)
	var battle := BattleSystem.new(repo, rng)
	var rest := RestSystem.new(repo)
	var eco := Economy.new(repo, rng)
	battle.start_round(s)
	var dt := GameClock.STEP
	var steps := int(minutes * 60 / dt)
	var clear_at: Dictionary = {}      # ステージ番号 → 初クリアの分
	var mole_at: Array = []             # モグラ追加の分
	var lv_at: Dictionary = {}          # ゴンタのLv節目 → 分
	var rest_time := 0.0
	var losses_row := 0
	var per_stage: Dictionary = {}      # ステージ番号 → [勝, 敗]
	var pulls := 0
	for i in steps:
		var t := i * dt
		if s.stage_mode == "rest":
			rest_time += dt
			rest.step(s, dt)
		else:
			battle.step(s, dt)
			for e: Dictionary in battle.events:
				if e["type"] != "result":
					continue
				var k := s.stage_index + 1
				var ws: Array = per_stage.get(k, [0, 0])
				if e["win"]:
					ws[0] += 1
					losses_row = 0
					if e.get("first", false):
						clear_at[k] = t / 60.0
				else:
					ws[1] += 1
					losses_row += 1
				per_stage[k] = ws
			battle.events.clear()
		mining.step(s, dt)
		mining.gains.clear()
		mining.level_ups.clear()
		battle.floats.clear()
		rest.events.clear()
		var lv := int(s.moles[0]["level"])
		for mark in [10, 25, 50, 100, 200]:
			if lv >= mark and not lv_at.has(mark):
				lv_at[mark] = t / 60.0
		if i % 50 != 0:
			continue
		# ---- ボットの判断（5秒ごと）----
		_rest_policy(s, battle, rest)
		_shop(s, eco, mole_at, t)
		if s.gold >= int(repo.gacha["single_cost"]) and _has_pick(s, repo, 2):
			eco.gacha(s, 1)
			pulls += 1
		_plan(s, repo, eco)
		for gid: String in s.golems:  # コアがあればゴーレムを育てる
			while eco.level_up_golem(s, gid) == "":
				pass
		if s.stage_mode == "battle" and battle.pending_stage < 0:
			if s.cleared > s.stage_index and s.stage_index < repo.stage_list.size() - 1 and losses_row == 0:
				battle.pending_stage = s.stage_index + 1
			elif losses_row >= 2 and s.stage_index > 0:
				battle.pending_stage = s.stage_index - 1
				losses_row = 0
		if not quiet and i % 6000 == 0:
			var m: Dictionary = s.moles[0]
			print("  %5.1f分 S%d %s G=%d ｜ モグラ%d体 ゴンタLv.%d 体力%d%% ｜ 勝%d 敗%d ｜ 編成%d体 ツルハシ%s" % [
				t / 60.0, s.stage_index + 1, "休憩" if s.stage_mode == "rest" else "戦闘", s.gold, s.moles.size(), int(m["level"]),
				int(RestSystem.ratio(s, 0) * 100), int(s.stats["wins"]), int(s.stats["losses"]), s.lineup.size(),
				s.pickaxe(int(m["pick_uid"]))["id"]])
	print("--- 結果（%d分、seed %d）---" % [minutes, seed])
	var cl: Array = []
	for k: int in clear_at:
		cl.append("S%d %.1f分" % [k, clear_at[k]])
	print("初クリア: ", ", ".join(cl) if cl.size() > 0 else "なし")
	var ps: Array = []
	for k: int in per_stage:
		ps.append("S%d %d勝%d敗" % [k, per_stage[k][0], per_stage[k][1]])
	print("ステージ別: ", ", ".join(ps))
	var lvs: Array = []
	for k: int in lv_at:
		lvs.append("Lv.%d %.0f分" % [k, lv_at[k]])
	print("ゴンタ: ", ", ".join(lvs), "（最終 Lv.%d）" % int(s.moles[0]["level"]))
	print("モグラ追加: ", mole_at if mole_at.size() > 0 else "なし", " ／ 休憩の割合 %d%% ／ ガチャ %d回 ／ 所持G %d" % [int(rest_time / (minutes * 60.0) * 100), pulls, s.gold])
	quit(0)


func _rest_policy(s: GameState, battle: BattleSystem, rest: RestSystem) -> void:
	if s.stage_mode == "battle":
		var worst := 1.0
		var any := false
		for i in s.moles.size():
			if s.moles[i]["digging"]:
				any = true
				worst = minf(worst, RestSystem.ratio(s, i))
		var best := 0.0
		for i in s.moles.size():
			if s.moles[i]["digging"]:
				best = maxf(best, RestSystem.ratio(s, i))
		if any and best <= 0.2:
			# 休憩所へ（戦闘の進み具合は破棄、CT 保持）
			rest.reset(battle.cooldowns)
			battle.units.clear()
			for m: Dictionary in s.moles:
				m["digging"] = false
			s.stage_mode = "rest"
	else:
		var low := 1.0
		for i in s.moles.size():
			low = minf(low, RestSystem.ratio(s, i))
		if low >= 0.95:
			for i in s.moles.size():
				s.moles[i]["digging"] = i < Rules.DIG_SPOTS
			s.stage_mode = "battle"
			battle.start_round(s)
			battle.cooldowns = rest.cooldowns.duplicate()
			rest.reset({})


func _has_pick(s: GameState, repo: MasterRepository, tier: int) -> bool:
	for p: Dictionary in s.pickaxes:
		if int(repo.pickaxes[p["id"]]["tier"]) >= tier:
			return true
	return false


func _shop(s: GameState, eco: Economy, mole_at: Array, t: float) -> void:
	var repo := eco.repo
	var best_tier := 0
	for p: Dictionary in s.pickaxes:
		best_tier = maxi(best_tier, int(repo.pickaxes[p["id"]]["tier"]))
	for pid: String in repo.pickaxes:
		var pm: Dictionary = repo.pickaxes[pid]
		if pm["shop_price"] != null and int(pm["tier"]) == best_tier + 1 and pm.get("ore_whitelist") == null:
			if eco.buy_pickaxe(s, pid) == "":
				var uid := int(s.pickaxes[-1]["uid"])
				var top := 0
				for i in s.moles.size():
					if int(s.moles[i]["level"]) > int(s.moles[top]["level"]):
						top = i
				eco.equip(s, top, uid)
			break
	if eco.buy_mole(s) == "":
		mole_at.append(snappedf(t / 60.0, 0.1))
		var m: Dictionary = s.moles[-1]
		if int(m["pick_uid"]) == 0 or s.pickaxe(int(m["pick_uid"])).is_empty():
			m["pick_uid"] = s.add_pickaxe("P01")


func _plan(s: GameState, repo: MasterRepository, eco: Economy) -> void:
	## 採掘所ごとに「そこで材料を全部掘れるゴーレム」を強い順に10体まで選び、合計の強さが最大の採掘所と編成にする
	var best_mid := s.mine_id
	var best_team: Array = []
	var best_score := -1.0
	for mid: String in repo.mines:
		if int(repo.mines[mid]["unlock_stage"]) > s.cleared:
			continue
		var ok_ores: Dictionary = {}
		for oid: String in repo.mines[mid]["ore_ids"]:
			for m: Dictionary in s.moles:
				var p := s.pickaxe(int(m["pick_uid"]))
				if not p.is_empty() and Rules.can_mine(repo.pickaxes[p["id"]], repo.ores[oid]):
					ok_ores[oid] = true
		var team: Array = []
		for gid: String in s.golems:
			if not s.golems[gid]["unlocked"]:
				continue
			var ok := true
			for oid: String in repo.golems[gid]["cost"]:
				if not ok_ores.has(oid):
					ok = false
			if ok:
				team.append(gid)
		team.sort_custom(func(a: String, b: String) -> bool: return _power(s, repo, a) > _power(s, repo, b))
		team = team.slice(0, Rules.LINEUP_MAX)
		var score := 0.0
		for gid: String in team:
			score += _power(s, repo, gid)
		if score > best_score + 0.001 or (absf(score - best_score) <= 0.001 and mid == s.mine_id):
			best_score = score
			best_mid = mid
			best_team = team
	if best_mid != s.mine_id:
		eco.set_mine(s, best_mid)
	if best_team != s.lineup:
		s.lineup = best_team.duplicate()


func _power(s: GameState, repo: MasterRepository, gid: String) -> float:
	var g: Dictionary = repo.golems[gid]
	var lv := int(s.golems[gid]["level"])
	return sqrt(Rules.golem_stat(int(g["hp"]), lv) * Rules.golem_stat(int(g["atk"]), lv))
