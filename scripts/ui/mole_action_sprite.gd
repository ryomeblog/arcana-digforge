class_name MoleActionSprite
extends Node2D
## モグラの待機・休憩・歓喜シートを再生する小さなプレイヤー。
## まず統合シート moleN_sheet を探し、なければ生成中の moleN_<action>_sheet を使う。

signal finished(action: String)

var action := ""
var looping := true
var speed := 1.0
var free_on_finish := false
var _t := 0.0
var _fps := 8.0
var _start := 0
var _count := 1
var _anims: Dictionary = {}
var _a: Sprite2D
var _b: Sprite2D
var _done := false


static func create(look: int, action_name: String, height := 84.0, flip := false) -> MoleActionSprite:
	var n := look + 1
	var unified := "res://assets/images/moles/mole%d_sheet" % n
	var single := "res://assets/images/moles/mole%d_%s_sheet" % [n, action_name]
	for base in [unified, single]:
		if not ResourceLoader.exists(base + ".png") or not FileAccess.file_exists(base + ".json"):
			continue
		var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
		if not meta is Dictionary:
			continue
		var anims: Dictionary = (meta as Dictionary).get("animations", {})
		var clip := action_name if anims.has(action_name) else "default"
		if not anims.has(clip):
			continue
		var fx := MoleActionSprite.new()
		if fx.setup(base, meta, clip, height, flip):
			return fx
		fx.queue_free()
	return null


func setup(base: String, meta: Dictionary, clip: String, height: float, flip := false) -> bool:
	var texture: Texture2D = load(base + ".png")
	if texture == null:
		return false
	_anims = meta.get("animations", {})
	if not _anims.has(clip):
		return false
	var cols := maxi(1, int(meta.get("columns", 1)))
	var cell_w := maxf(1.0, float(meta.get("cell_width", 256)))
	var cell_h := maxf(1.0, float(meta.get("cell_height", 256)))
	var total := 0
	for a: Dictionary in _anims.values():
		total += int(a.get("frames", 1))
	var ground := Vector2(cell_w * 0.5, cell_h * 0.86)
	if meta.has("ground"):
		ground = Vector2(float(meta["ground"][0]), float(meta["ground"][1]))
	# 生成セルには上下の透過余白がある。高さはキャラ本体の近似（セルの78%）に合わせる
	var sc := height / maxf(1.0, cell_h * 0.78)
	for i in 2:
		var sp := Sprite2D.new()
		sp.texture = texture
		sp.hframes = cols
		sp.vframes = maxi(1, int(ceil(float(total) / cols)))
		sp.centered = true
		sp.offset = Vector2(cell_w * 0.5, cell_h * 0.5) - ground
		sp.scale = Vector2(-sc if flip else sc, sc)
		add_child(sp)
		if i == 0:
			_a = sp
		else:
			_b = sp
	play(clip)
	return true


func play(clip: String, loop := true) -> void:
	if not _anims.has(clip):
		return
	var anim: Dictionary = _anims[clip]
	action = clip
	looping = loop
	_start = int(anim.get("start", 0))
	_count = maxi(1, int(anim.get("frames", 1)))
	_fps = maxf(1.0, float(anim.get("fps", 8)))
	_t = 0.0
	_done = false


func _process(delta: float) -> void:
	if _a == null or _b == null:
		return
	_t += delta * speed
	var pos := _t * _fps
	if looping:
		pos = fmod(pos, float(_count))
	elif pos >= float(_count - 1):
		pos = float(_count - 1)
		if not _done:
			_done = true
			finished.emit(action)
			if free_on_finish:
				queue_free()
				return
	var i0 := int(floor(pos))
	var i1 := mini(i0 + 1, _count - 1)
	if looping and i0 == _count - 1:
		i1 = 0
	var w := pos - float(i0)
	_a.frame = _start + i0
	_b.frame = _start + i1
	_a.modulate.a = 1.0 - w
	_b.modulate.a = w
