class_name UnitSheetSprite
extends Node2D
## ゴーレム・敵の統合シートを、設計上の論理フレームに合わせてキーフレーム補間で再生する。
## シートは各モーション4キー。attack などでは hit_frame に3枚目のピークが来る。

var _anims: Dictionary = {}
var _a: Sprite2D
var _b: Sprite2D
var _cur := ""


static func create(unit_id: String, height: float) -> UnitSheetSprite:
	var folder := "golems" if unit_id.begins_with("G") else "enemies"
	var base := "res://assets/images/%s/%s_sheet" % [folder, unit_id]
	if not ResourceLoader.exists(base + ".png") or not FileAccess.file_exists(base + ".json"):
		return null
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	if not meta is Dictionary:
		return null
	var sprite := UnitSheetSprite.new()
	if sprite.setup(base, meta, height):
		return sprite
	sprite.queue_free()
	return null


func setup(base: String, meta: Dictionary, height: float) -> bool:
	var texture: Texture2D = load(base + ".png")
	if texture == null:
		return false
	_anims = meta.get("animations", {})
	if _anims.is_empty():
		return false
	var cols := maxi(1, int(meta.get("columns", 1)))
	var cell_w := maxf(1.0, float(meta.get("cell_width", 256)))
	var cell_h := maxf(1.0, float(meta.get("cell_height", 256)))
	var total := 0
	for anim: Dictionary in _anims.values():
		total += int(anim.get("frames", 1))
	var ground := Vector2(cell_w * 0.5, cell_h * 0.86)
	if meta.has("ground"):
		ground = Vector2(float(meta["ground"][0]), float(meta["ground"][1]))
	var content_h := maxf(1.0, float(meta.get("content_height", cell_h * 0.78)))
	# 幅の広い大型シート(竜等)は高さ正規化だけでは過剰に大きく見えるため、
	# シート側のdisplay_scaleで表示を調整する(既定1.0)。
	var sc := height / content_h * maxf(0.01, float(meta.get("display_scale", 1.0)))
	for i in 2:
		var sp := Sprite2D.new()
		sp.texture = texture
		sp.hframes = cols
		sp.vframes = maxi(1, int(ceil(float(total) / cols)))
		sp.centered = true
		sp.offset = Vector2(cell_w * 0.5, cell_h * 0.5) - ground
		sp.scale = Vector2.ONE * sc
		add_child(sp)
		if i == 0:
			_a = sp
		else:
			_b = sp
	set_motion_frame(String((_anims.keys()[0])), 0.0)
	return true


func has_motion(id: String) -> bool:
	return _anims.has(id)


func _resolve_motion(id: String) -> String:
	if _anims.has(id):
		return id
	if id == "walk":
		for pref: String in ["fly", "fly_hover", "hover_move", "float_move", "float_walk", "dash", "walk"]:
			for key: Variant in _anims.keys():
				if String(key).begins_with(pref):
					return String(key)
	if id == "idle":
		for key: Variant in _anims.keys():
			if String(key).ends_with("idle"):
				return String(key)
	return "idle" if _anims.has("idle") else String(_anims.keys()[0])


func set_motion_frame(id: String, logical_frame: float) -> void:
	if _a == null or _b == null:
		return
	id = _resolve_motion(id)
	var anim: Dictionary = _anims[id]
	_cur = id
	var count := maxi(1, int(anim.get("frames", 1)))
	var start := int(anim.get("start", 0))
	var logical := maxf(1.0, float(anim.get("logical_frames", count)))
	var loop := bool(anim.get("loop", false))
	var times: Array = anim.get("times", [])
	if times.size() != count:
		times = []
		for i in count:
			times.append(round(logical * float(i) / float(count)))
	var f := clampf(logical_frame, 0.0, logical)
	var pos := 0.0
	if count == 1:
		pos = 0.0
	elif loop:
		for i in count:
			var t0 := float(times[i])
			var t1 := float(times[i + 1]) if i + 1 < count else logical + float(times[0])
			if f >= t0 and f < t1:
				pos = float(i) + (f - t0) / maxf(0.001, t1 - t0)
				break
		pos = fmod(pos, float(count))
	else:
		var found := false
		for i in count - 1:
			var t0 := float(times[i])
			var t1 := float(times[i + 1])
			if f >= t0 and f < t1:
				pos = float(i) + (f - t0) / maxf(0.001, t1 - t0)
				found = true
				break
		if not found:
			pos = float(count - 1)
	var i0 := int(floor(pos))
	var i1 := mini(i0 + 1, count - 1)
	if loop and i0 == count - 1:
		i1 = 0
	var w := pos - float(i0)
	_a.frame = start + i0
	_b.frame = start + i1
	_a.modulate.a = 1.0 - w
	_b.modulate.a = w


func current_motion() -> String:
	return _cur
