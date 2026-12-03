class_name ToggleSwitch
extends Control
## 設定のオン／オフ（カンプ：緑の溝＋白い丸。切り替えで丸が滑る）。

signal toggled(on: bool)

var on := false:
	set(v):
		on = v
		_target = 1.0 if v else 0.0
var _k := 0.0
var _target := 0.0


func _init() -> void:
	custom_minimum_size = Vector2(56, 30)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


func _ready() -> void:
	_k = _target


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		on = not on
		toggled.emit(on)
		accept_event()


func _process(delta: float) -> void:
	if absf(_k - _target) > 0.001:
		_k = move_toward(_k, _target, delta * 8.0)
		queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#3a2b1d").lerp(Color("#5fae48"), _k)
	sb.border_color = UIKit.DARK
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(15)
	sb.anti_aliasing = true
	draw_style_box(sb, r)
	var x := lerpf(15.0, size.x - 15.0, _k)
	draw_circle(Vector2(x, 17), 10.0, Color(0, 0, 0, 0.35))
	draw_circle(Vector2(x, 15), 10.0, Color("#fff7e0"))
