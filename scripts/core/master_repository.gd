class_name MasterRepository
extends RefCounted
## data/*.json のマスターを読み込み、ID・参照・範囲を検証する（DESIGN 2章・9章）。
## data/*.json（roles.json 以外）は tools/gen_masters.py の生成物。

const DATA_DIR := "res://data/"
const FILES: Array[String] = [
	"ores", "mines", "pickaxes", "golems", "fusion", "enemies", "stages", "loot", "gacha", "roles",
	"mole_slots", "visuals",
]

var ores: Dictionary = {}       # id -> Dictionary
var mines: Dictionary = {}
var pickaxes: Dictionary = {}
var golems: Dictionary = {}
var enemies: Dictionary = {}
var stages: Dictionary = {}
var loot: Dictionary = {}       # stage id -> Dictionary
var fusion: Array = []
var gacha: Dictionary = {}
var roles: Dictionary = {}
var mole_slots: Array = []
var visuals: Dictionary = {}
var stage_list: Array = []    # index 順
var golem_list: Array = []    # ID 順
var errors: Array[String] = []


static func load_default() -> MasterRepository:
	var repo := MasterRepository.new()
	repo.load_from(DATA_DIR)
	return repo


func load_from(dir: String) -> bool:
	errors.clear()
	var raw: Dictionary = {}
	for f in FILES:
		var path := dir + f + ".json"
		var text := FileAccess.get_file_as_string(path)
		if text.is_empty():
			errors.append("読み込み失敗: " + path)
			continue
		var parsed: Variant = JSON.parse_string(text)
		if parsed == null:
			errors.append("JSON 解析失敗: " + path)
			continue
		raw[f] = parsed
	if not errors.is_empty():
		return false
	ores = _index(raw["ores"], "id")
	mines = _index(raw["mines"], "id")
	pickaxes = _index(raw["pickaxes"], "id")
	golems = _index(raw["golems"], "id")
	enemies = _index(raw["enemies"], "id")
	stages = _index(raw["stages"], "id")
	loot = _index(raw["loot"], "stage")
	fusion = raw["fusion"]
	gacha = raw["gacha"]
	roles = raw["roles"]
	roles.erase("_note")
	mole_slots = raw["mole_slots"]
	visuals = raw["visuals"]
	stage_list = raw["stages"]
	golem_list = raw["golems"]
	validate()
	return errors.is_empty()


func _index(rows: Array, key: String) -> Dictionary:
	var out: Dictionary = {}
	for row: Dictionary in rows:
		var id: String = row[key]
		if out.has(id):
			errors.append("ID 重複: " + id)
		out[id] = row
	return out


## 素材IDとして有効か（鍛造片 F01-F10、転生石 R01-R10、コア C01-C50、ツルハシ P01-P10）。
func is_material_id(id: String) -> bool:
	var n := id.substr(1).to_int()
	match id.left(1):
		"F", "R":
			return n >= 1 and n <= 10
		"C":
			return n >= 1 and n <= 50
		"P":
			return pickaxes.has(id)
	return false


func validate() -> void:
	for o: Dictionary in ores.values():
		var p: float = o["base_probability"]
		if p <= 0.0 or p > 1.0:
			errors.append("鉱石確率範囲外: " + o["id"])
	for p: Dictionary in pickaxes.values():
		if p["ore_whitelist"] != null:
			for oid: String in p["ore_whitelist"]:
				if not ores.has(oid):
					errors.append("ツルハシ %s: 未定義鉱石 %s" % [p["id"], oid])
		if float(p["exp_multiplier"]) <= 0.0 or float(p["speed_multiplier"]) <= 0.0:
			errors.append("ツルハシ %s: 倍率範囲外" % p["id"])
	for m: Dictionary in mines.values():
		for oid: String in m["ore_ids"]:
			if not ores.has(oid):
				errors.append("採掘所 %s: 未定義鉱石 %s" % [m["id"], oid])
		if int(m["unlock_stage"]) < 0 or int(m["unlock_stage"]) > stages.size():
			errors.append("採掘所 %s: 解放ステージ範囲外" % m["id"])
	for g: Dictionary in golems.values():
		for oid: String in g["cost"]:
			if not ores.has(oid):
				errors.append("ゴーレム %s: 未定義鉱石 %s" % [g["id"], oid])
		if not roles.has(g["role"]):
			errors.append("ゴーレム %s: 未定義役割 %s" % [g["id"], g["role"]])
	for e: Dictionary in enemies.values():
		if not roles.has(e["role"]):
			errors.append("敵 %s: 未定義役割 %s" % [e["id"], e["role"]])
	for s: Dictionary in stages.values():
		for eid: String in s["normal_enemies"] + [s["boss"]]:
			if not enemies.has(eid):
				errors.append("ステージ %s: 未定義敵 %s" % [s["id"], eid])
		if not loot.has(s["id"]):
			errors.append("ステージ %s: ドロップ表なし" % s["id"])
	for l: Dictionary in loot.values():
		for slot: Dictionary in l["slots"]:
			for item: String in slot["pool"]:
				if not is_material_id(item):
					errors.append("ドロップ %s: 未定義アイテム %s" % [l["stage"], item])
	for r: Dictionary in fusion:
		for key: String in ["output", "input_a", "input_b"]:
			if not golems.has(r[key]):
				errors.append("合成: 未定義ゴーレム %s" % r[key])
	for gid: String in gacha["pool"]:
		if not golems.has(gid):
			errors.append("ガチャ: 未定義ゴーレム %s" % gid)
