extends Node
## ゲーム進行の入口（autoload: Game）。固定ステップで各システムを進め、UI へ通知する。

signal ticked                    ## 毎フレーム（進行があったとき）
signal state_changed             ## コマンド実行・周回結果などで状態が変わったとき
signal toast(text: String)
signal battle_event(e: Dictionary)

const AUTOSAVE_SEC := 30.0

var repo: MasterRepository
var state: GameState
var rng := RandomNumberGenerator.new()
var clock := GameClock.new()
var mining: MiningSystem
var battle: BattleSystem
var economy: Economy
var _save_timer := 0.0


func _ready() -> void:
	repo = MasterRepository.load_default()
	for e in repo.errors:
		push_error(e)
	rng.randomize()
	state = SaveService.load_state(repo)
	if state == null:
		state = GameState.new_game(repo)
	mining = MiningSystem.new(repo, rng)
	battle = BattleSystem.new(repo, rng)
	economy = Economy.new(repo, rng)
	battle.start_round(state)  # 再起動時は戦闘を新規開始


func _process(delta: float) -> void:
	var n := clock.advance(delta * float(state.settings.get("speed", 1)))
	for i in n:
		mining.step(state, GameClock.STEP)
		battle.step(state, GameClock.STEP)
	for e: Dictionary in battle.events:
		battle_event.emit(e)
		if e["type"] == "result":
			_save()
			state_changed.emit()
	battle.events.clear()
	if n > 0:
		ticked.emit()
	_save_timer += delta
	if _save_timer >= AUTOSAVE_SEC:
		_save()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		_save()


func _save() -> void:
	_save_timer = 0.0
	SaveService.save(state)


## UI からのコマンド実行。msg が空なら成功として保存・通知する。
func run(err: String, ok_message: String = "") -> bool:
	if err != "":
		toast.emit(err)
		return false
	_save()
	state_changed.emit()
	if ok_message != "":
		toast.emit(ok_message)
	return true


func select_stage(i: int) -> void:
	if i > state.cleared:
		toast.emit("まだ解放されていません")
		return
	if battle.result != "" or battle.units.is_empty():
		battle.pending_stage = i
		battle.start_round(state)
	else:
		battle.pending_stage = i
		toast.emit("次の周回から %s に切り替わります" % repo.stage_list[i]["name"])
	state_changed.emit()


func reset_save() -> void:
	SaveService.delete_all()
	state = GameState.new_game(repo)
	battle.start_round(state)
	state_changed.emit()
	toast.emit("最初からはじめます")


func mole_name(i: int) -> String:
	var looks: Array = repo.visuals["moles"]
	return looks[int(state.moles[i]["look"]) % looks.size()]["name"]
