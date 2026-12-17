class_name SpriteSheetFx
extends Node2D

## assets/images/fx/<key>_sheet.png/json を再生する汎用演出。

const SheetDisplay = preload("res://scripts/ui/sheet_display.gd")
var dur := 0.6
var cycle := 0.6
var looping := false
var life_limited := false
var _t := 0.0
var _count := 1
var _alpha_scale := 1.0
var _a: Sprite2D
var _b: Sprite2D


static func spawn(parent: Node, key: String, pos: Vector2, size_px := 96.0, duration := -1.0, loop := false) -> SpriteSheetFx:
	return spawn_sheet(parent, "res://assets/images/fx/%s_sheet" % key, pos, size_px, duration, loop)


static func spawn_sheet(parent: Node, base: String, pos: Vector2, size_px := 96.0, duration := -1.0, loop := false) -> SpriteSheetFx:
	if not ResourceLoader.exists(base + ".png") or not FileAccess.file_exists(base + ".json"):
		return null
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	if not meta is Dictionary:
		return null
	var fx := SpriteSheetFx.new()
	fx.looping = loop
	if not fx.setup(base, meta, size_px, duration):
		fx.queue_free()
		return null
	fx.position = pos
	parent.add_child(fx)
	return fx


func setup(base: String, meta: Dictionary, size_px: float, duration: float) -> bool:
	var tex: Texture2D = load(base + ".png")
	if tex == null:
		return false
	var cols := maxi(1, int(meta.get("columns", 1)))
	var cell := maxf(1.0, float(meta.get("cell_width", 256)))
	var anims: Dictionary = meta.get("animations", {})
	if anims.is_empty():
		return false
	var anim: Dictionary = anims.values()[0]
	_count = maxi(1, int(anim.get("frames", 1)))
	var fps := maxf(1.0, float(anim.get("fps", 12)))
	life_limited = duration > 0.0
	cycle = float(_count) / fps
	if looping:
		cycle = float(maxi(1, _count * 2 - 2)) / fps  # 行き帰りで繋げ、1回再生用シートの終端ジャンプを防ぐ
	dur = duration if life_limited else cycle
	var sc := size_px / cell * SheetDisplay.scale_factor(meta)
	_alpha_scale = SheetDisplay.alpha_factor(meta)
	for i in 2:
		var sp := Sprite2D.new()
		sp.texture = tex
		sp.hframes = cols
		sp.vframes = maxi(1, int(ceil(float(_count) / cols)))
		sp.scale = Vector2(sc, sc)
		add_child(sp)
		if i == 0:
			_a = sp
		else:
			_b = sp
	return true


func set_alpha_multiplier(multiplier: float) -> void:
	_alpha_scale *= clampf(multiplier, 0.0, 1.0)


func _process(delta: float) -> void:
	_t += delta
	if _t >= dur and (not looping or life_limited):
		queue_free()
		return
	var span := cycle if looping else dur
	var f := clampf(_t / span, 0.0, 1.0) * float(_count - 1)
	if looping and _count > 1:
		var pos := fmod(_t, span)
		var half := span * 0.5
		var q: float = pos / half
		if pos > half:
			q = 2.0 - q
		f = q * float(_count - 1)
	var i0 := int(floor(f))
	var i1 := mini(i0 + 1, _count - 1)
	var w := f - float(i0)
	_a.frame = i0
	_b.frame = i1
	_a.modulate.a = (1.0 - w) * _alpha_scale
	_b.modulate.a = w * _alpha_scale
