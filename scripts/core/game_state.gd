class_name GameState
extends RefCounted
## 永続状態の唯一の所有者（DESIGN 2章）。UI からは Game 経由のコマンドでのみ変更する。

const SCHEMA_VERSION := 1

var gold: int = 0
var ores: Dictionary = {}        # ore id -> int
var materials: Dictionary = {}   # F/R/C id -> int
## モグラ: {look, level, xp, rebirth, stamina, digging, progress, pick_uid}
var moles: Array = []
## ツルハシ個体: {uid, id, upgrade}
var pickaxes: Array = []
var next_uid: int = 1
## ゴーレム: id -> {unlocked, copies, level}
var golems: Dictionary = {}
var lineup: Array = []
var mine_id: String = "M01"
var stage_index: int = 0         # 0 始まり
var stage_mode: String = "battle"  # "battle" ／ "rest"（モグラの休憩所）
var cleared: int = 0             # 初回クリア済みステージ数
var stats: Dictionary = {"wins": 0, "losses": 0, "rounds": 0}
var settings: Dictionary = {"always_on_top": true, "height": 280, "speed": 1, "bgm": 30, "se": 50}


static func new_game(repo: MasterRepository) -> GameState:
	var s := GameState.new()
	for gid: String in repo.golems:
		s.golems[gid] = {"unlocked": false, "copies": 0, "level": 1}
	for gid in ["G01", "G02", "G03"]:  # 13章：G01〜03解放、G01のみ生成ON
		s.golems[gid] = {"unlocked": true, "copies": 1, "level": 1}
	s.lineup = ["G01"]
	var uid := s.add_pickaxe("P01")
	s.add_mole(repo, uid)
	return s


func add_pickaxe(id: String, upgrade: int = 0) -> int:
	var uid := next_uid
	next_uid += 1
	pickaxes.append({"uid": uid, "id": id, "upgrade": upgrade})
	return uid


func add_mole(_repo: MasterRepository, pick_uid: int) -> void:
	var digging := digging_count() < Rules.DIG_SPOTS
	moles.append({
		"look": moles.size(), "level": 1, "xp": 0.0, "rebirth": 0,
		"stamina": Rules.stamina_max(1, 0), "digging": digging, "progress": 0.0, "pick_uid": pick_uid,
	})


func digging_count() -> int:
	var n := 0
	for m: Dictionary in moles:
		if m["digging"]:
			n += 1
	return n


func pickaxe(uid: int) -> Dictionary:
	for p: Dictionary in pickaxes:
		if int(p["uid"]) == uid:
			return p
	return {}


func pick_owner(uid: int) -> int:
	for i in moles.size():
		if int(moles[i]["pick_uid"]) == uid:
			return i
	return -1


func free_pickaxe_uid() -> int:
	for p: Dictionary in pickaxes:
		if pick_owner(int(p["uid"])) < 0:
			return int(p["uid"])
	return 0


func best_mole() -> Dictionary:
	var best: Dictionary = moles[0]
	for m: Dictionary in moles:
		if int(m["rebirth"]) > int(best["rebirth"]) or (int(m["rebirth"]) == int(best["rebirth"]) and int(m["level"]) > int(best["level"])):
			best = m
	return best


func ore(id: String) -> int:
	return int(ores.get(id, 0))


func mat(id: String) -> int:
	return int(materials.get(id, 0))


func to_dict() -> Dictionary:
	return {
		"schemaVersion": SCHEMA_VERSION, "gold": gold, "ores": ores, "materials": materials,
		"moles": moles, "pickaxes": pickaxes, "next_uid": next_uid, "golems": golems, "lineup": lineup,
		"mine_id": mine_id, "stage_index": stage_index, "stage_mode": stage_mode, "cleared": cleared, "stats": stats, "settings": settings,
	}


static func from_dict(d: Dictionary, repo: MasterRepository) -> GameState:
	var s := GameState.new_game(repo)
	s.gold = int(d.get("gold", 0))
	s.ores = d.get("ores", {})
	s.materials = d.get("materials", {})
	s.moles = d.get("moles", s.moles)
	s.pickaxes = d.get("pickaxes", s.pickaxes)
	s.next_uid = int(d.get("next_uid", s.next_uid))
	for gid: String in d.get("golems", {}):
		s.golems[gid] = d["golems"][gid]
	s.lineup = d.get("lineup", s.lineup)
	s.mine_id = d.get("mine_id", "M01")
	s.stage_index = int(d.get("stage_index", 0))
	s.stage_mode = String(d.get("stage_mode", "battle"))
	s.cleared = int(d.get("cleared", 0))
	s.stats.merge(d.get("stats", {}), true)
	s.settings.merge(d.get("settings", {}), true)
	# JSON は数値を float で返すので整数項目を戻す
	for m: Dictionary in s.moles:
		for k in ["look", "level", "rebirth", "pick_uid"]:
			m[k] = int(m[k])
	for p: Dictionary in s.pickaxes:
		p["uid"] = int(p["uid"])
		p["upgrade"] = int(p["upgrade"])
	for gid: String in s.golems:
		s.golems[gid]["copies"] = int(s.golems[gid]["copies"])
		s.golems[gid]["level"] = int(s.golems[gid]["level"])
	for k: String in s.ores.keys():
		s.ores[k] = int(s.ores[k])
	for k: String in s.materials.keys():
		s.materials[k] = int(s.materials[k])
	return s
