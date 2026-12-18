class_name BattleSystem
extends RefCounted
## 生成スケジューラ＋戦闘＋周回（SPECIFICATION 6〜8章、13章）。
## レーンは 0〜1000 の1次元。左端が敵陣、右端が自陣（13章：自陣は採掘側）。

const LANE := 1000.0
const ENEMY_FRONT := 70.0
const HOME_FRONT := 930.0
const RESULT_WAIT := 3.0
const AOE_RADIUS := 50.0

var repo: MasterRepository
var rng: RandomNumberGenerator

var units: Array = []          # {uid, side:"g"/"e", id, role, hp, max, atk, speed, range, interval, timer, x, boss, hit_t}
var enemy_hp: float = 0.0
var enemy_max: float = 1.0
var home_hp: float = 0.0
var home_max: float = 1.0
var boss_spawned := false
var spawn_timer: float = 0.0
var alt := 0
var result := ""               # "", "win", "lose"
var result_timer := 0.0
var round_id := 0
var cooldowns: Dictionary = {} # golem id -> 残りCT
var pending_stage := -1
var _uid := 0
## UI 演出用（UI が取り出して空にする）
var floats: Array = []         # {x, text, kind}
var events: Array = []         # {type, ...}


func _init(r: MasterRepository, random: RandomNumberGenerator) -> void:
	repo = r
	rng = random


func stage(s: GameState) -> Dictionary:
	return repo.stage_list[s.stage_index]


func start_round(s: GameState) -> void:
	if pending_stage >= 0:
		s.stage_index = pending_stage
		pending_stage = -1
	var st := stage(s)
	units.clear()
	enemy_max = float(st["enemy_base_hp"])
	enemy_hp = enemy_max
	home_max = float(st["base_hp"])
	home_hp = home_max
	boss_spawned = false
	spawn_timer = float(st["spawn_interval"])
	alt = 0
	result = ""
	round_id += 1
	cooldowns.clear()  # 通常周回ではCT初期化
	events.append({"type": "round_start", "round": round_id})


func can_pay(s: GameState, gid: String) -> bool:
	var cost: Dictionary = repo.golems[gid]["cost"]
	for oid: String in cost:
		if s.ore(oid) < int(cost[oid]):
			return false
	return true


func count(side: String) -> int:
	var n := 0
	for u: Dictionary in units:
		if u["side"] == side:
			n += 1
	return n


func step(s: GameState, dt: float) -> void:
	if result != "":
		result_timer -= dt
		if result_timer <= 0.0:
			start_round(s)
		return
	_tick_spawns(s, dt)
	_tick_enemies(s, dt)
	_tick_units(dt)
	_check_result(s)


func _tick_spawns(s: GameState, dt: float) -> void:
	for gid: String in s.lineup:
		cooldowns[gid] = maxf(0.0, float(cooldowns.get(gid, 0.0)) - dt)
	for gid: String in s.lineup:  # 優先順（左から）
		if float(cooldowns.get(gid, 0.0)) > 0.0 or count("g") >= Rules.UNIT_CAP:
			continue
		if not s.golems[gid]["unlocked"] or not can_pay(s, gid):
			continue
		var cost: Dictionary = repo.golems[gid]["cost"]
		for oid: String in cost:  # 原子的に消費（can_pay 確認済み）
			s.ores[oid] = s.ore(oid) - int(cost[oid])
		cooldowns[gid] = float(repo.golems[gid]["cooldown"])
		_spawn_golem(s, gid)


func _spawn_golem(s: GameState, gid: String) -> void:
	var g: Dictionary = repo.golems[gid]
	var r: Dictionary = repo.roles[g["role"]]
	var lv := int(s.golems[gid]["level"])
	var hp := Rules.golem_stat(int(g["hp"]), lv)
	_uid += 1
	units.append({"uid": _uid, "side": "g", "id": gid, "role": g["role"], "hp": hp, "max": hp,
		"atk": Rules.golem_stat(int(g["atk"]), lv), "speed": float(r["move_speed"]), "range": float(r["range"]),
		"interval": float(r["attack_interval"]), "timer": 0.0, "x": HOME_FRONT - 10.0, "boss": false, "hit_t": -9.0})


func _spawn_enemy(eid: String) -> void:
	var e: Dictionary = repo.enemies[eid]
	var r: Dictionary = repo.roles[e["role"]]
	_uid += 1
	units.append({"uid": _uid, "side": "e", "id": eid, "role": e["role"], "hp": float(e["hp"]), "max": float(e["hp"]),
		"atk": float(e["atk"]), "speed": float(r["move_speed"]), "range": float(r["range"]),
		"interval": float(r["attack_interval"]), "timer": 0.0, "x": ENEMY_FRONT + 10.0, "boss": e["role"] == "ボス", "hit_t": -9.0})


func _tick_enemies(s: GameState, dt: float) -> void:
	var st := stage(s)
	spawn_timer -= dt
	if spawn_timer <= 0.0:
		spawn_timer = float(st["spawn_interval"])
		if count("e") < Rules.UNIT_CAP - 1:  # ボス用に1枠予約
			var normals: Array = st["normal_enemies"]
			_spawn_enemy(normals[alt % normals.size()])
			alt += 1
	if not boss_spawned and enemy_hp > 0.0 and enemy_hp <= enemy_max * float(st["boss_threshold"]):
		boss_spawned = true
		_spawn_enemy(st["boss"])
		events.append({"type": "boss"})


func _front_target(u: Dictionary) -> Dictionary:
	var dir := -1.0 if u["side"] == "g" else 1.0
	var best: Dictionary = {}
	var best_d := INF
	for o: Dictionary in units:
		if o["side"] == u["side"] or float(o["hp"]) <= 0.0:
			continue
		var d := (float(o["x"]) - float(u["x"])) * dir
		if d >= -5.0 and d < best_d:
			best_d = d
			best = o
	return best


func _record_hit(u: Dictionary, x: float, target_kind: String, target_uid := 0) -> void:
	u["hit_t"] = Time.get_ticks_msec() / 1000.0
	u["hit_seq"] = int(u.get("hit_seq", 0)) + 1
	u["hit_x"] = x
	u["hit_target_kind"] = target_kind
	u["hit_target_uid"] = target_uid


func _tick_units(dt: float) -> void:
	var damage: Dictionary = {}  # uid -> dmg（同tickのダメージを集計して適用）
	var heal: Dictionary = {}
	var base_dmg := {"g": 0.0, "e": 0.0}  # 攻撃側 → 相手拠点
	for u: Dictionary in units:
		u["timer"] = maxf(0.0, float(u["timer"]) - dt)
		var dir := -1.0 if u["side"] == "g" else 1.0
		if u["role"] == "ヒーラー":
			var ally := _heal_target(u)
			if not ally.is_empty():
				if float(u["timer"]) == 0.0:
					heal[ally["uid"]] = float(heal.get(ally["uid"], 0.0)) + float(u["atk"])
					u["timer"] = float(u["interval"])
					_record_hit(u, float(ally["x"]), "ally", int(ally["uid"]))
				continue
		var t := _front_target(u)
		var base_x := ENEMY_FRONT if u["side"] == "g" else HOME_FRONT
		if not t.is_empty() and absf(float(t["x"]) - float(u["x"])) <= float(u["range"]):
			if float(u["timer"]) == 0.0 and u["role"] != "ヒーラー":
				u["timer"] = float(u["interval"])
				_record_hit(u, float(t["x"]), "unit", int(t["uid"]))
				if u["role"] == "メイジ" or u["boss"]:
					for o: Dictionary in units:
						if o["side"] != u["side"] and absf(float(o["x"]) - float(t["x"])) <= AOE_RADIUS:
							damage[o["uid"]] = float(damage.get(o["uid"], 0.0)) + float(u["atk"])
					events.append({"type": "aoe", "x": t["x"]})
				else:
					damage[t["uid"]] = float(damage.get(t["uid"], 0.0)) + float(u["atk"])
		elif absf(base_x - float(u["x"])) <= float(u["range"]):
			if float(u["timer"]) == 0.0 and u["role"] != "ヒーラー":
				u["timer"] = float(u["interval"])
				_record_hit(u, base_x, "base")
				base_dmg[u["side"]] = float(base_dmg[u["side"]]) + float(u["atk"])
		else:
			u["x"] = clampf(float(u["x"]) + dir * float(u["speed"]) * dt, ENEMY_FRONT, HOME_FRONT)
	for u: Dictionary in units:
		if damage.has(u["uid"]):
			u["hp"] = float(u["hp"]) - float(damage[u["uid"]])
			floats.append({"x": u["x"], "text": "-%d" % int(damage[u["uid"]]), "kind": "dmg"})
		if heal.has(u["uid"]):
			u["hp"] = minf(float(u["max"]), float(u["hp"]) + float(heal[u["uid"]]))
			floats.append({"x": u["x"], "text": "+%d" % int(heal[u["uid"]]), "kind": "heal"})
	if base_dmg["g"] > 0.0:
		enemy_hp = maxf(0.0, enemy_hp - float(base_dmg["g"]))
		floats.append({"x": ENEMY_FRONT, "text": "-%d" % int(base_dmg["g"]), "kind": "base"})
	if base_dmg["e"] > 0.0:
		home_hp = maxf(0.0, home_hp - float(base_dmg["e"]))
		floats.append({"x": HOME_FRONT, "text": "-%d" % int(base_dmg["e"]), "kind": "base"})
	units = units.filter(func(u: Dictionary) -> bool: return float(u["hp"]) > 0.0)


func _heal_target(u: Dictionary) -> Dictionary:
	var best: Dictionary = {}
	var best_r := 1.0
	for o: Dictionary in units:
		if o["side"] != u["side"] or o["uid"] == u["uid"]:
			continue
		var r := float(o["hp"]) / float(o["max"])
		if r < best_r and absf(float(o["x"]) - float(u["x"])) <= float(u["range"]):
			best_r = r
			best = o
	return best


func _check_result(s: GameState) -> void:
	if home_hp <= 0.0:
		_finish(s, false)  # 同時破壊は敗北扱い
	elif enemy_hp <= 0.0:
		_finish(s, true)


func _finish(s: GameState, win: bool) -> void:
	result = "win" if win else "lose"
	result_timer = RESULT_WAIT
	s.stats["rounds"] = int(s.stats["rounds"]) + 1
	if not win:
		s.stats["losses"] = int(s.stats["losses"]) + 1
		events.append({"type": "result", "win": false, "gold": 0, "drops": []})
		return
	s.stats["wins"] = int(s.stats["wins"]) + 1
	var st := stage(s)
	var gold := int(st["gold"])
	s.gold += gold
	var drops: Array = []
	for slot: Dictionary in repo.loot[st["id"]]["slots"]:
		if rng.randf() < float(slot["rate"]):
			var pool: Array = slot["pool"]
			var item: String = pool[rng.randi_range(0, pool.size() - 1)]
			if item.begins_with("P"):
				s.add_pickaxe(item)
			else:
				s.materials[item] = s.mat(item) + 1
			drops.append(item)
	var first := s.stage_index == s.cleared
	if first:
		s.cleared += 1
	events.append({"type": "result", "win": true, "gold": gold, "drops": drops, "first": first})
