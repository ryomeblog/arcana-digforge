class_name Sfx
extends RefCounted
## 効果音・ジングルの再生（設定の音量を反映。最小化中の消音設定にも従う）。
## 名前は assets/audio/sfx/<name>.ogg（なければ .wav にフォールバック）、"jingle_*" は assets/audio/bgm/<name>.ogg。

const POOL := 8
static var _players: Array = []
static var _next := 0


static var _last: Dictionary = {}   # name -> 最後に鳴らした時刻（同じ音の鳴りすぎを防ぐ）
static var _loops: Dictionary = {}  # name -> {player, until}（鳴っているループ音）


## 効果音ファイルのパスを解決（OGG優先、WAVは互換フォールバック）
static func _resolve_path(name: String) -> String:
	if name.begins_with("jingle_"):
		var bgm := "res://assets/audio/bgm/%s.ogg" % name
		return bgm if ResourceLoader.exists(bgm) else ""
	var ogg := "res://assets/audio/sfx/%s.ogg" % name
	if ResourceLoader.exists(ogg):
		return ogg
	var wav := "res://assets/audio/sfx/%s.wav" % name
	if ResourceLoader.exists(wav):
		return wav
	return ""


## 同じ音を min_gap 秒以内に重ねない（戦闘・採掘など頻繁に起きる音用）
static func play_throttled(name: String, min_gap := 0.08, pitch := 1.0, volume_scale := 1.0) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_last.get(name, -10.0)) < min_gap:
		return
	_last[name] = now
	play(name, pitch, volume_scale)


static func play(name: String, pitch := 1.0, volume_scale := 1.0) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null:
		return
	if bool(Game.state.settings.get("mute_minimized", true)) and tree.root.mode == Window.MODE_MINIMIZED:
		return
	var path := _resolve_path(name)
	if path == "":
		return
	if _players.is_empty():
		for i in POOL:
			var p := AudioStreamPlayer.new()
			tree.root.add_child.call_deferred(p)
			_players.append(p)
		await tree.process_frame
	var pl: AudioStreamPlayer = _players[_next]
	_next = (_next + 1) % POOL
	if not pl.is_inside_tree():  # 起動直後、同じフレームに続けて鳴らすと再生機がまだ木に入っていない
		await pl.tree_entered
	pl.stream = load(path)
	pl.pitch_scale = pitch
	var vol := float(Game.state.settings.get("se", 50)) / 100.0 * volume_scale
	pl.volume_db = linear_to_db(maxf(vol, 0.0001))
	pl.play()


## ループ音を seconds 秒だけ鳴らして止める（WAV をその場でループ設定にする。インポート設定は変えない）。
## 同じ音がすでに鳴っていれば、新しく重ねずに止める時刻を延ばす
static func play_loop(name: String, seconds: float, volume_scale := 1.0) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null:
		return
	if bool(Game.state.settings.get("mute_minimized", true)) and tree.root.mode == Window.MODE_MINIMIZED:
		return
	var now := Time.get_ticks_msec() / 1000.0
	if _loops.has(name) and is_instance_valid(_loops[name]["player"]):
		_loops[name]["until"] = maxf(float(_loops[name]["until"]), now + seconds)
		return
	var path := _resolve_path(name)
	if path == "":
		return
	var src: Resource = load(path)
	var st: Resource
	if src is AudioStreamWAV:
		st = (src as AudioStreamWAV).duplicate()
		(st as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
		(st as AudioStreamWAV).loop_begin = 0
		(st as AudioStreamWAV).loop_end = int(st.get_length() * (st as AudioStreamWAV).mix_rate)
	elif src is AudioStreamOggVorbis:
		st = (src as AudioStreamOggVorbis).duplicate()
		(st as AudioStreamOggVorbis).loop = true
		(st as AudioStreamOggVorbis).loop_offset = 0.0
	else:
		play(name, 1.0, volume_scale)
		return
	var pl := AudioStreamPlayer.new()
	pl.stream = st
	var vol := float(Game.state.settings.get("se", 50)) / 100.0 * volume_scale
	pl.volume_db = linear_to_db(maxf(vol, 0.0001))
	tree.root.add_child(pl)
	pl.play()
	_loops[name] = {"player": pl, "until": now + seconds}
	while is_instance_valid(pl) and Time.get_ticks_msec() / 1000.0 < float(_loops[name]["until"]):
		await tree.create_timer(0.1).timeout
	_loops.erase(name)
	if is_instance_valid(pl):
		var tw := pl.create_tween()
		tw.tween_property(pl, "volume_db", -40.0, 0.15)
		tw.tween_callback(pl.queue_free)
