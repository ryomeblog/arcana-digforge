extends Control
## 常駐メイン画面（DESIGN 7章）。左70%戦線・右30%採掘。現状はレイアウト骨組みのみ。

var masters: MasterRepository
var clock := GameClock.new()


func _ready() -> void:
	masters = MasterRepository.load_default()
	for e in masters.errors:
		push_error(e)


func _process(delta: float) -> void:
	var ticks := clock.advance(delta)
	for i in ticks:
		_step(GameClock.STEP)


func _step(_dt: float) -> void:
	pass  # TODO: DESIGN 5章の更新順で各システムを呼ぶ
