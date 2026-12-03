class_name Sfx
extends RefCounted
## 効果音・ジングルの再生（設定の音量を反映。最小化中の消音設定にも従う）。
## 名前は assets/audio/sfx/<name>.wav、"jingle_*" は assets/audio/bgm/<name>.ogg。

const POOL := 8
static var _players: Array = []
static var _next := 0


static func play(name: String, pitch := 1.0, volume_scale := 1.0) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null:
		return
	if bool(Game.state.settings.get("mute_minimized", true)) and tree.root.mode == Window.MODE_MINIMIZED:
		return
	var path := ("res://assets/audio/bgm/%s.ogg" if name.begins_with("jingle_") else "res://assets/audio/sfx/%s.wav") % name
	if not ResourceLoader.exists(path):
		return
	if _players.is_empty():
		for i in POOL:
			var p := AudioStreamPlayer.new()
			tree.root.add_child.call_deferred(p)
			_players.append(p)
		await tree.process_frame
	var pl: AudioStreamPlayer = _players[_next]
	_next = (_next + 1) % POOL
	pl.stream = load(path)
	pl.pitch_scale = pitch
	var vol := float(Game.state.settings.get("se", 50)) / 100.0 * volume_scale
	pl.volume_db = linear_to_db(maxf(vol, 0.0001))
	pl.play()
