class_name Bgm
extends Node
## BGM の再生（2つのプレイヤーでクロスフェード）。設定の BGM 音量と「最小化中は消音」に従う。
## 戦闘はステージ別（stage_SXX）、ボス出現中は bgm_boss、休憩所は bgm_rest。勝利・敗北はジングルで一時的に下げる。

const FADE := 1.2

var _a: AudioStreamPlayer
var _b: AudioStreamPlayer
var _cur := ""
var _duck := 1.0      ## ジングル中は下げる
var _duck_t := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_a = AudioStreamPlayer.new()
	_b = AudioStreamPlayer.new()
	for p: AudioStreamPlayer in [_a, _b]:
		p.volume_db = -80.0
		add_child(p)


func play(name: String) -> void:
	if name == _cur:
		return
	var path := "res://assets/audio/bgm/%s.ogg" % name
	if not ResourceLoader.exists(path):
		return
	_cur = name
	var st: AudioStream = load(path)
	if st is AudioStreamOggVorbis:
		(st as AudioStreamOggVorbis).loop = true
	var old := _a
	_a = _b
	_b = old
	_a.stream = st
	_a.volume_db = -80.0
	_a.play()


func duck(seconds: float) -> void:
	_duck_t = seconds


func _target_linear() -> float:
	var tree := get_tree()
	if bool(Game.state.settings.get("mute_minimized", true)) and tree.root.mode == Window.MODE_MINIMIZED:
		return 0.0
	return float(Game.state.settings.get("bgm", 30)) / 100.0


func _process(delta: float) -> void:
	_duck_t = maxf(0.0, _duck_t - delta)
	_duck = move_toward(_duck, 0.25 if _duck_t > 0.0 else 1.0, delta * 2.0)
	var target := _target_linear() * _duck
	var step := delta / FADE
	var va := db_to_linear(_a.volume_db)
	var vb := db_to_linear(_b.volume_db)
	va = move_toward(va, target, step)
	vb = move_toward(vb, 0.0, step)
	_a.volume_db = linear_to_db(maxf(va, 0.0001))
	_b.volume_db = linear_to_db(maxf(vb, 0.0001))
	if vb <= 0.0002 and _b.playing:
		_b.stop()
