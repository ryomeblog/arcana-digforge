class_name Economy
extends RefCounted
## 購入・製作・強化・ガチャ・合成・育成・転生（SPECIFICATION 5〜6・9・13章）。
## 各コマンドは成功時 ""、失敗時は理由を返す。失敗時は何も消費しない。

## 特殊ツルハシの暫定レシピ（仕様未定。5.1 参照）
const SPECIAL_RECIPES := {"SP01": {"materials": {"F01": 20}, "gold": 5000}}

var repo: MasterRepository
var rng: RandomNumberGenerator


func _init(r: MasterRepository, random: RandomNumberGenerator) -> void:
	repo = r
	rng = random


# ---------- モグラ ----------
func next_mole_slot(s: GameState) -> Dictionary:
	if s.moles.size() >= Rules.MAX_MOLES:
		return {}
	return repo.mole_slots[s.moles.size()]


func mole_requirement_met(s: GameState, slot: Dictionary) -> bool:
	var b := s.best_mole()
	var rb := int(slot["req_rebirth"])
	return int(b["rebirth"]) > rb or (int(b["rebirth"]) == rb and int(b["level"]) >= int(slot["req_level"]))


func buy_mole(s: GameState) -> String:
	var slot := next_mole_slot(s)
	if slot.is_empty():
		return "これ以上モグラを迎えられません"
	if not mole_requirement_met(s, slot):
		return "解放条件を満たしていません"
	if s.gold < int(slot["price"]):
		return "ゴールドが足りません"
	s.gold -= int(slot["price"])
	s.add_mole(repo, s.free_pickaxe_uid())
	return ""


func set_digging(s: GameState, i: int, on: bool) -> String:
	if on and s.digging_count() >= Rules.DIG_SPOTS:
		return "穴は4箇所までです"
	s.moles[i]["digging"] = on
	return ""


func equip(s: GameState, i: int, uid: int) -> String:
	var owner := s.pick_owner(uid)
	if owner >= 0 and owner != i:
		s.moles[owner]["pick_uid"] = s.moles[i]["pick_uid"]  # 入れ替え
	s.moles[i]["pick_uid"] = uid
	return ""


func rebirth(s: GameState, i: int) -> String:
	var m: Dictionary = s.moles[i]
	if int(m["level"]) < Rules.MAX_LEVEL:
		return "Lv.1000 で転生できます"
	var r := int(m["rebirth"]) + 1
	if r > Rules.MAX_REBIRTH:
		return "転生は100回までです"
	var gold := Rules.rebirth_gold(r)
	var mats := Rules.rebirth_materials(r)
	if s.gold < gold:
		return "ゴールドが足りません"
	for k: String in mats:
		if s.mat(k) < int(mats[k]):
			return "転生石が足りません"
	s.gold -= gold
	for k: String in mats:
		s.materials[k] = s.mat(k) - int(mats[k])
	m["rebirth"] = r
	m["level"] = 1
	m["xp"] = 0.0
	m["stamina"] = Rules.stamina_max(1, r)  # 新しい最大体力で全回復
	return ""


# ---------- ツルハシ ----------
func buy_pickaxe(s: GameState, id: String) -> String:
	var price = repo.pickaxes[id]["shop_price"]
	if price == null:
		return "ショップでは買えません"
	if s.gold < int(price):
		return "ゴールドが足りません"
	s.gold -= int(price)
	s.add_pickaxe(id)
	return ""


func recipe(id: String) -> Dictionary:
	if SPECIAL_RECIPES.has(id):
		return SPECIAL_RECIPES[id]
	var r = repo.pickaxes[id]["recipe"]
	return r if r != null else {}


func craft(s: GameState, id: String) -> String:
	var r := recipe(id)
	if r.is_empty():
		return "製作できません"
	if s.gold < int(r["gold"]):
		return "ゴールドが足りません"
	for k: String in r["materials"]:
		if s.mat(k) < int(r["materials"][k]):
			return "素材が足りません"
	s.gold -= int(r["gold"])
	for k: String in r["materials"]:
		s.materials[k] = s.mat(k) - int(r["materials"][k])
	s.add_pickaxe(id)
	return ""


func upgrade_cost(s: GameState, uid: int) -> Dictionary:
	var p := s.pickaxe(uid)
	var tier := int(repo.pickaxes[p["id"]]["tier"])
	var k := int(p["upgrade"]) + 1
	return {"gold": Rules.upgrade_gold(tier, k), "shard": Rules.upgrade_shard(tier), "count": ceili(k / 10.0), "next": k}


func upgrade(s: GameState, uid: int) -> String:
	var p := s.pickaxe(uid)
	if int(p["upgrade"]) >= 100:
		return "強化は+100までです"
	var c := upgrade_cost(s, uid)
	if s.gold < int(c["gold"]):
		return "ゴールドが足りません"
	if s.mat(c["shard"]) < int(c["count"]):
		return "鍛造片が足りません"
	s.gold -= int(c["gold"])
	s.materials[c["shard"]] = s.mat(c["shard"]) - int(c["count"])
	p["upgrade"] = int(c["next"])
	return ""


# ---------- ゴーレム ----------
func gacha(s: GameState, n: int) -> Array:
	var cost := int(repo.gacha["single_cost"]) if n == 1 else int(repo.gacha["ten_cost"])
	if s.gold < cost:
		return []
	s.gold -= cost
	var weights: Dictionary = repo.gacha["rarity_weights"]
	var out: Array = []
	for i in n:
		var x := rng.randf()
		var acc := 0.0
		var rarity := "N"
		for r: String in weights:
			acc += float(weights[r])
			if x < acc:
				rarity = r
				break
		var pool: Array = repo.gacha["pool"].filter(func(gid: String) -> bool: return repo.golems[gid]["rarity"] == rarity)
		var gid: String = pool[rng.randi_range(0, pool.size() - 1)]
		var is_new: bool = not s.golems[gid]["unlocked"]
		s.golems[gid]["unlocked"] = true
		s.golems[gid]["copies"] = int(s.golems[gid]["copies"]) + 1
		out.append({"id": gid, "new": is_new})
	return out


func can_fuse(s: GameState, r: Dictionary) -> bool:
	var a: String = r["input_a"]
	var b: String = r["input_b"]
	if a == b:
		return int(s.golems[a]["copies"]) >= 2 and s.gold >= int(r["gold"])
	return int(s.golems[a]["copies"]) >= 1 and int(s.golems[b]["copies"]) >= 1 and s.gold >= int(r["gold"])


func fuse(s: GameState, r: Dictionary) -> String:
	if not can_fuse(s, r):
		return "素材またはゴールドが足りません"
	s.gold -= int(r["gold"])
	s.golems[r["input_a"]]["copies"] = int(s.golems[r["input_a"]]["copies"]) - 1
	s.golems[r["input_b"]]["copies"] = int(s.golems[r["input_b"]]["copies"]) - 1
	var o: Dictionary = s.golems[r["output"]]
	o["unlocked"] = true
	o["copies"] = int(o["copies"]) + 1
	return ""


func core_id(gid: String) -> String:
	return "C" + gid.substr(1)


func level_up_golem(s: GameState, gid: String) -> String:
	var g: Dictionary = s.golems[gid]
	if not g["unlocked"]:
		return "未解放です"
	if int(g["level"]) >= Rules.GOLEM_MAX_LEVEL:
		return "最大レベルです"
	var need := Rules.golem_level_cost(int(g["level"]))
	var cid := core_id(gid)
	if s.mat(cid) < need:
		return "コアが足りません"
	s.materials[cid] = s.mat(cid) - need
	g["level"] = int(g["level"]) + 1
	return ""


# ---------- 採掘所・編成 ----------
func set_mine(s: GameState, mid: String) -> String:
	if int(repo.mines[mid]["unlock_stage"]) > s.cleared:
		return "まだ解放されていません"
	s.mine_id = mid
	for m: Dictionary in s.moles:
		m["progress"] = 0.0  # 切替時は採掘周期リセット
	return ""


func lineup_toggle(s: GameState, gid: String) -> String:
	var i := s.lineup.find(gid)
	if i >= 0:
		s.lineup.remove_at(i)
		return ""
	if not s.golems[gid]["unlocked"]:
		return "未解放です"
	if s.lineup.size() >= Rules.LINEUP_MAX:
		return "編成枠がいっぱいです"
	s.lineup.append(gid)
	return ""


func lineup_move(s: GameState, from: int, to: int) -> void:
	if from < 0 or from >= s.lineup.size():
		return
	var g = s.lineup[from]
	s.lineup.remove_at(from)
	s.lineup.insert(clampi(to, 0, s.lineup.size()), g)
