class_name RestSystem
extends RefCounted
## 独立ステージ「モグラの休憩所」（SPEC 4.5・13章）。UI 非依存。
## - 敵・拠点戦闘・勝敗・報酬・自動再戦は無い。休憩対象は穴にいない（digging=false）モグラ。
## - 自然回復は MiningSystem 側（待機中は最大体力の 1/600 毎秒）。
## - 編成のゴーレムを通常の鉱石費用・CT で生成し、休憩施設（左端）までお茶を運ぶ。
##   到着時に対象を再判定（体力割合が最も低い休憩個体、同率は個体番号順）し、最大体力の 5% を回復（満タンを超えない）。
##   対象がいなければ新規生成しない。全員満タンなら差し入れは止まる。差し入れ後は退場。
## - 移動中のゴーレムは、休憩所を離れると消える（返金なし）。

const TEA_RATIO := 0.05
const LODGE_X := 70.0        ## 休憩施設の前（BattleSystem.ENEMY_FRONT と同じ位置）
const HOME_X := 930.0
const EXIT_TIME := 0.8       ## 差し入れ後に退場するまでの時間

var repo: MasterRepository
var units: Array = []        ## {uid, id, x, speed, state:"go"/"serve", t}
var cooldowns: Dictionary = {}
var events: Array = []       ## {type:"tea", mole, amount, uid} / {type:"spawn", uid, id}
var _uid := 0


func _init(r: MasterRepository) -> void:
	repo = r


func reset(keep_cooldowns: Dictionary) -> void:
	units.clear()
	cooldowns = keep_cooldowns.duplicate()  # 休憩との切替では CT を保持（SPEC 13章）


static func resting(s: GameState) -> Array:
	var out: Array = []
	for i in s.moles.size():
		if not s.moles[i]["digging"]:
			out.append(i)
	return out


static func ratio(s: GameState, i: int) -> float:
	var m: Dictionary = s.moles[i]
	return float(m["stamina"]) / Rules.stamina_max(int(m["level"]), int(m["rebirth"]))


## 差し入れの対象（体力割合が最も低い休憩個体。満タンは除く）。いなければ -1
static func pick_target(s: GameState) -> int:
	var best := -1
	var best_r := 0.999999
	for i: int in resting(s):
		var r := ratio(s, i)
		if r < best_r:
			best_r = r
			best = i
	return best


func step(s: GameState, dt: float) -> void:
	for gid: String in s.lineup:
		cooldowns[gid] = maxf(0.0, float(cooldowns.get(gid, 0.0)) - dt)
	_spawn(s)
	for u: Dictionary in units:
		if u["state"] == "go":
			u["x"] = maxf(LODGE_X, float(u["x"]) - float(u["speed"]) * dt)
			if float(u["x"]) <= LODGE_X:
				_deliver(s, u)
		else:
			u["t"] = float(u["t"]) - dt
	units = units.filter(func(u: Dictionary) -> bool: return not (u["state"] == "serve" and float(u["t"]) <= 0.0))


func _pending() -> int:
	var n := 0
	for u: Dictionary in units:
		if u["state"] == "go":
			n += 1
	return n


func _spawn(s: GameState) -> void:
	if pick_target(s) < 0:
		return  # 全員満タン（または休憩中がいない）なら生成しない
	# 運んでいる途中のお茶で満タンになる見込みなら、それ以上は出さない
	var need := 0.0
	for i: int in resting(s):
		need += maxf(0.0, 1.0 - ratio(s, i))
	if _pending() * TEA_RATIO >= need:
		return
	for gid: String in s.lineup:
		if float(cooldowns.get(gid, 0.0)) > 0.0 or units.size() >= Rules.UNIT_CAP:
			continue
		if not s.golems[gid]["unlocked"]:
			continue
		var cost: Dictionary = repo.golems[gid]["cost"]
		var ok := true
		for oid: String in cost:
			if s.ore(oid) < int(cost[oid]):
				ok = false
		if not ok:
			continue  # 鉱石不足の種類は飛ばす（自然回復は続く）
		for oid: String in cost:
			s.ores[oid] = s.ore(oid) - int(cost[oid])
		cooldowns[gid] = float(repo.golems[gid]["cooldown"])
		_uid += 1
		var r: Dictionary = repo.roles[repo.golems[gid]["role"]]
		units.append({"uid": _uid, "id": gid, "x": HOME_X - 10.0, "speed": float(r["move_speed"]), "state": "go", "t": 0.0})
		events.append({"type": "spawn", "uid": _uid, "id": gid})
		return  # 1tick に1体


func _deliver(s: GameState, u: Dictionary) -> void:
	u["state"] = "serve"
	u["t"] = EXIT_TIME
	var i := pick_target(s)  # 到着時に再判定
	if i < 0:
		events.append({"type": "tea", "mole": -1, "amount": 0.0, "uid": u["uid"]})
		return
	var m: Dictionary = s.moles[i]
	var hmax := Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
	var before := float(m["stamina"])
	m["stamina"] = minf(hmax, before + hmax * TEA_RATIO)
	events.append({"type": "tea", "mole": i, "amount": float(m["stamina"]) - before, "uid": u["uid"]})
