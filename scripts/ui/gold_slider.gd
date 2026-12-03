class_name GoldSlider
extends Control
## 金のつまみのスライダー（黒い溝＋金色の中身）。ドラッグ中は changed_value、離したら committed。

signal changed_value(v: float)
signal committed(v: float)

var min_value := 0.0
var max_value := 100.0
var value := 50.0
var _drag := false


func _init() -> void:
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_drag = e.pressed
		if e.pressed:
			_set_from(e.position.x)
		else:
			committed.emit(value)
		accept_event()
	elif e is InputEventMouseMotion and _drag:
		_set_from(e.position.x)


func _set_from(x: float) -> void:
	var t := clampf((x - 11.0) / maxf(size.x - 22.0, 1.0), 0.0, 1.0)
	value = round(lerpf(min_value, max_value, t))
	changed_value.emit(value)
	queue_redraw()


func _draw() -> void:
	var t := (value - min_value) / maxf(max_value - min_value, 0.001)
	var y := size.y * 0.5
	var track := Rect2(Vector2(0, y - 5), Vector2(size.x, 10))
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color.BLACK
	sb.set_corner_radius_all(5)
	sb.anti_aliasing = true
	draw_style_box(sb, track)
	var x := lerpf(11.0, size.x - 11.0, t)
	var fill := sb.duplicate() as StyleBoxFlat
	fill.bg_color = Color("#e0a23a")
	draw_style_box(fill, Rect2(Vector2(0, y - 5), Vector2(x, 10)))
	draw_circle(Vector2(x, y), 11.0, Color("#6e4a10"))
	draw_circle(Vector2(x, y), 9.0, Color("#f0c060"))
	draw_circle(Vector2(x - 2, y - 2), 4.0, Color("#fff3c0"))
