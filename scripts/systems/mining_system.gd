class_name MiningSystem
extends RefCounted
## 採掘進捗・抽選・経験値・疲労（SPECIFICATION 4.3〜4.4、13章）。

const REST_RATE := 1.0 / 600.0   # 待機中は最大体力の 1/600 毎秒回復（暫定）

var repo: MasterRepository
var rng: RandomNumberGenerator
## UI 演出用：[{mole, ore}] / [{mole, level}]（UI が取り出して空にする）
var gains: Array = []
var level_ups: Array = []


func _init(r: MasterRepository, random: RandomNumberGenerator) -> void:
	repo = r
	rng = random


## このモグラが今の採掘所で掘れる鉱石ID
func minable_ores(s: GameState, m: Dictionary) -> Array:
	var p := s.pickaxe(int(m["pick_uid"]))
	if p.is_empty():
		return []
	var pm: Dictionary = repo.pickaxes[p["id"]]
	var out: Array = []
	for oid: String in repo.mines[s.mine_id]["ore_ids"]:
		if Rules.can_mine(pm, repo.ores[oid]):
			out.append(oid)
	return out


func effective_speed(s: GameState, m: Dictionary) -> float:
	var p := s.pickaxe(int(m["pick_uid"]))
	if p.is_empty():
		return 0.0
	var pm: Dictionary = repo.pickaxes[p["id"]]
	var hmax := Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
	var speed := Rules.mining_speed(int(m["level"]), int(m["rebirth"]), float(pm["speed_multiplier"]), int(p["upgrade"]))
	return speed * Rules.fatigue_multiplier(float(m["stamina"]) / hmax)


func probability(s: GameState, m: Dictionary, oid: String) -> float:
	var p := s.pickaxe(int(m["pick_uid"]))
	if p.is_empty():
		return 0.0
	var pm: Dictionary = repo.pickaxes[p["id"]]
	if not Rules.can_mine(pm, repo.ores[oid]):
		return 0.0
	return Rules.ore_probability(float(repo.ores[oid]["base_probability"]), int(m["level"]), float(pm["probability_bonus"]))


func step(s: GameState, dt: float) -> void:
	for i in s.moles.size():
		var m: Dictionary = s.moles[i]
		var hmax := Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
		var ores := minable_ores(s, m) if m["digging"] else []
		if ores.is_empty():
			# 待機（休み）または掘れない：疲労せず、待機なら回復
			if not m["digging"]:
				m["stamina"] = minf(hmax, float(m["stamina"]) + hmax * REST_RATE * dt)
			continue
		m["stamina"] = maxf(0.0, float(m["stamina"]) - dt / 60.0)
		m["progress"] = float(m["progress"]) + effective_speed(s, m) * dt
		while float(m["progress"]) >= 1.0:
			m["progress"] = float(m["progress"]) - 1.0
			_roll(s, i, m, ores)


func _roll(s: GameState, i: int, m: Dictionary, ores: Array) -> void:
	var pm: Dictionary = repo.pickaxes[s.pickaxe(int(m["pick_uid"]))["id"]]
	for oid: String in ores:
		if rng.randf() < probability(s, m, oid):
			s.ores[oid] = s.ore(oid) + 1
			gains.append({"mole": i, "ore": oid})
			if int(m["level"]) < Rules.MAX_LEVEL:
				m["xp"] = float(m["xp"]) + float(pm["exp_multiplier"])
				while int(m["level"]) < Rules.MAX_LEVEL and float(m["xp"]) >= Rules.xp_to_next(int(m["level"])):
					m["xp"] = float(m["xp"]) - Rules.xp_to_next(int(m["level"]))
					var ratio := float(m["stamina"]) / Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
					m["level"] = int(m["level"]) + 1
					m["stamina"] = ratio * Rules.stamina_max(int(m["level"]), int(m["rebirth"]))  # 体力割合を維持
					level_ups.append({"mole": i, "level": m["level"]})
				if int(m["level"]) >= Rules.MAX_LEVEL:
					m["xp"] = 0.0
