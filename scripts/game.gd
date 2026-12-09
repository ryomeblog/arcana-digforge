extends Node
## autoload「Game」：マスター・状態・各システムを持ち、固定ステップで進める（DESIGN 2・5章）。
## UI はここのシグナルを受けて表示し、変更は command_* 経由でのみ行う。

signal stepped(ticks: int)                 ## 固定ステップを進めた後（描画側の更新合図）
signal battle_event(e: Dictionary)         ## round_start / result など
signal ore_gained(mole: int, ore: String)  ## 採掘成功
signal mole_level_up(mole: int, level: int)
signal state_changed                       ## 在庫・設定・編成などが変わった
signal rest_event(e: Dictionary)           ## 休憩所：spawn / tea
signal mode_changed                        ## 戦闘 ⇄ 休憩所

const AUTOSAVE_SEC := 30.0
const LOCK_PORT := 47913   ## 二重起動の検出用（127.0.0.1 のみで待ち受け、通信はしない）

var repo: MasterRepository
var state: GameState
var rng := RandomNumberGenerator.new()
var clock := GameClock.new()
var mining: MiningSystem
var battle: BattleSystem
var eco: Economy
var rest: RestSystem
var bgm: Bgm
var paused := false
var no_save := false   ## `-- --fresh`：新規データで起動し保存しない（画面確認用）
var designs: Dictionary = {}  ## data/golem_designs.json（見た目の大きさ・技名など）
var golem_sfx: Dictionary = {}  ## data/golem_sfx.json（固有技の効果音。tools/audio/golem_sfx_json.py が生成）
var _save_timer := 0.0
var _lock := TCPServer.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS  # 最小化中も進行する
	if not _single_instance():
		return
	repo = MasterRepository.load_default()
	if not repo.errors.is_empty():
		push_error("マスター検証エラー: %s" % [repo.errors])
	rng.randomize()
	_load_designs()
	no_save = OS.get_cmdline_user_args().has("--fresh")
	state = null if no_save else SaveService.load_state(repo)
	if state == null:
		state = GameState.new_game(repo)
	mining = MiningSystem.new(repo, rng)
	battle = BattleSystem.new(repo, rng)
	eco = Economy.new(repo, rng)
	rest = RestSystem.new(repo)
	battle.start_round(state)
	if state.stage_mode == "rest":
		rest.reset({})
	bgm = Bgm.new()
	add_child(bgm)
	_update_bgm()
	_flush_events()
	get_tree().auto_accept_quit = false


func _process(delta: float) -> void:
	if paused:
		return
	var n := clock.advance(delta * float(state.settings.get("speed", 1)))
	for i in n:
		mining.step(state, GameClock.STEP)
		if state.stage_mode == "rest":
			rest.step(state, GameClock.STEP)  # 休憩所：敵・勝敗・報酬なし
		else:
			battle.step(state, GameClock.STEP)
		_flush_events()
	if n > 0:
		stepped.emit(n)
	_save_timer += delta
	if _save_timer >= AUTOSAVE_SEC:
		save_now()


func _single_instance() -> bool:
	## 二重起動を防ぐ（DESIGN 8章）。同じセーブを2つのプロセスが書き換えないようにする。
	## 確認用の `--fresh`（保存しない）とテスト実行は対象外。
	var args := OS.get_cmdline_user_args()
	if args.has("--fresh") or DisplayServer.get_name() == "headless":
		return true
	if _lock.listen(LOCK_PORT, "127.0.0.1") == OK:
		return true
	OS.alert("Arcana Digforge はすでに起動しています。", "Arcana Digforge")
	get_tree().quit()
	set_process(false)
	return false


func _flush_events() -> void:
	for g: Dictionary in mining.gains:
		ore_gained.emit(int(g["mole"]), String(g["ore"]))
	mining.gains.clear()
	for l: Dictionary in mining.level_ups:
		mole_level_up.emit(int(l["mole"]), int(l["level"]))
	mining.level_ups.clear()
	var had_result := false
	for e: Dictionary in battle.events:
		battle_event.emit(e)
		if e["type"] == "result":
			had_result = true
			Sfx.play("jingle_victory" if e["win"] else "jingle_defeat", 1.0, 0.9)
			bgm.duck(4.0)
		elif e["type"] == "boss":
			Sfx.play("boss_appear")
		_update_bgm()
	battle.events.clear()
	for e: Dictionary in rest.events:
		rest_event.emit(e)
		if e["type"] == "tea" and int(e["mole"]) >= 0:
			Sfx.play("tea_deliver")
	rest.events.clear()
	if had_result:
		save_now()  # 報酬確定直後に保存（DESIGN 8章）
		state_changed.emit()


func save_now() -> void:
	_save_timer = 0.0
	if no_save:
		return
	if not SaveService.save(state):
		push_warning("セーブに失敗しました")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		quit_game()


func quit_game() -> void:
	save_now()
	get_tree().quit()


# ---------------- コマンド（UI からの変更はここだけ） ----------------

func command(result: String) -> String:
	## Economy の各操作は失敗理由（空文字なら成功）を返す。成功時は保存と通知。
	if result == "":
		save_now()
		state_changed.emit()
	return result


func set_mine(mid: String) -> String:
	return command(eco.set_mine(state, mid))


func lineup_toggle(gid: String) -> String:
	return command(eco.lineup_toggle(state, gid))


func set_digging(i: int, on: bool) -> String:
	return command(eco.set_digging(state, i, on))


func equip(i: int, uid: int) -> String:
	return command(eco.equip(state, i, uid))


func rebirth(i: int) -> String:
	return command(eco.rebirth(state, i))


func buy_mole() -> String:
	return command(eco.buy_mole(state))


func buy_pickaxe(id: String) -> String:
	return command(eco.buy_pickaxe(state, id))


func craft(id: String) -> String:
	return command(eco.craft(state, id))


func upgrade(uid: int) -> String:
	return command(eco.upgrade(state, uid))


func gacha(n: int) -> Array:
	## 取引を先に確定して保存し、確定済みの結果を返す（演出は結果を再生するだけ）
	var res := eco.gacha(state, n)
	if not res.is_empty():
		save_now()
		state_changed.emit()
	return res


func fuse(recipe: Dictionary) -> String:
	return command(eco.fuse(state, recipe))


func level_up_golem(gid: String) -> String:
	return command(eco.level_up_golem(state, gid))


func set_setting(key: String, value: Variant) -> void:
	state.settings[key] = value
	save_now()
	state_changed.emit()


func enter_rest() -> void:
	## 戦闘→休憩所：戦闘の進み具合は破棄（報酬なし）、CT・在庫・体力は保持（DESIGN 6章）
	if state.stage_mode == "rest":
		return
	rest.reset(battle.cooldowns)
	battle.units.clear()
	state.stage_mode = "rest"
	_after_mode_change()


func leave_rest() -> void:
	## 休憩所→戦闘：直前の戦闘ステージを新しく始める。運んでいる途中のお茶は消える（返金なし）
	if state.stage_mode != "rest":
		return
	state.stage_mode = "battle"
	battle.start_round(state)
	battle.cooldowns = rest.cooldowns.duplicate()  # 休憩との切替では CT を保持
	rest.reset({})
	_flush_events()
	_after_mode_change()


func _after_mode_change() -> void:
	save_now()
	_update_bgm()
	mode_changed.emit()
	state_changed.emit()


func _update_bgm() -> void:
	if bgm == null:
		return
	if state.stage_mode == "rest":
		bgm.play("bgm_rest")
	elif battle.boss_spawned and battle.result == "":
		bgm.play("bgm_boss")
	else:
		bgm.play("stage_%s" % battle.stage(state)["id"])


func select_stage(index: int) -> void:
	if state.stage_mode == "rest":
		state.stage_index = index
		leave_rest()
		return
	battle.pending_stage = index  # 戦闘間の変更は次周回から（SPEC 13章）
	state_changed.emit()


# ---------------- 表示用の参照 ----------------

func golem_texture(gid: String) -> Texture2D:
	return _tex("res://assets/images/golems/%s_portrait.png" % gid)


func enemy_texture(eid: String) -> Texture2D:
	return _tex("res://assets/images/enemies/%s_portrait.png" % eid)


func mole_texture(look: int) -> Texture2D:
	return _tex("res://assets/images/moles/mole%d_portrait.png" % (look + 1))


func ore_texture(oid: String) -> Texture2D:
	return _tex("res://assets/images/items/ores/%s.png" % oid)


func pickaxe_texture(pid: String) -> Texture2D:
	return _tex("res://assets/images/pickaxes/%s.png" % pid)


func material_texture(mid: String) -> Texture2D:
	return _tex("res://assets/images/items/materials/%s.png" % mid)


func item_texture(id: String) -> Texture2D:
	if repo.pickaxes.has(id):
		return pickaxe_texture(id)
	if repo.ores.has(id):
		return ore_texture(id)
	return material_texture(id)


func golem_size(gid: String) -> String:
	return String(designs.get(gid, {}).get("size", "medium"))


func item_name(id: String) -> String:
	if repo.pickaxes.has(id):
		return String(repo.pickaxes[id]["name"])
	if repo.ores.has(id):
		return String(repo.ores[id]["name"])
	if id.begins_with("C") and repo.golems.has("G" + id.substr(1)):
		return "%sのコア" % repo.golems["G" + id.substr(1)]["name"]
	var idx := int(id.substr(1)) - 1
	if idx >= 0 and idx < repo.stage_list.size():
		var sn := String(repo.stage_list[idx]["name"])
		if id.begins_with("F"):
			return "%sの鍛造片" % sn
		if id.begins_with("R"):
			return "%sの転生石" % sn
	return id


func _load_designs() -> void:
	## ゴーレム（G01〜）と敵（E01〜）のデザインバイブル
	for path in ["res://data/golem_designs.json", "res://data/enemy_designs.json"]:
		var arr: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if arr is Array:
			for d: Dictionary in arr:
				designs[d["id"]] = d
	var sfx: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/golem_sfx.json"))
	if sfx is Dictionary:
		golem_sfx = sfx


func mole_name(look: int) -> String:
	var v: Array = repo.visuals.get("moles", [])
	return String(v[look]["name"]) if look < v.size() else "モグラ"


var _cache: Dictionary = {}


func _tex(path: String) -> Texture2D:
	if _cache.has(path):
		return _cache[path]
	var t: Texture2D = load(path) if ResourceLoader.exists(path) else null
	_cache[path] = t
	return t
