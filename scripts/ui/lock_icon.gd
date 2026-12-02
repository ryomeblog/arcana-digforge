class_name LockIcon
extends Control
## 金の南京錠（カンプの SVG と同じ形）。未解放の表示に使う。


func _init(px := 30.0) -> void:
	custom_minimum_size = Vector2(px, px * 28.0 / 24.0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var s := size.x / 24.0
	var o := Vector2((size.x - 24.0 * s) * 0.5, 0)
	var body := Rect2(o + Vector2(3, 12) * s, Vector2(18, 14) * s)
	draw_arc(o + Vector2(12, 9) * s, 5.0 * s, PI, TAU, 16, Color("#ffd45c"), 3.0 * s, true)
	draw_line(o + Vector2(7, 9) * s, o + Vector2(7, 12) * s, Color("#ffd45c"), 3.0 * s)
	draw_line(o + Vector2(17, 9) * s, o + Vector2(17, 12) * s, Color("#ffd45c"), 3.0 * s)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#ffd45c")
	sb.border_color = Color("#5a3f14")
	sb.set_border_width_all(int(maxf(1.0, 1.5 * s)))
	sb.set_corner_radius_all(int(3 * s))
	sb.anti_aliasing = true
	draw_style_box(sb, body)
	draw_circle(o + Vector2(12, 18) * s, 1.8 * s, Color("#5a3f14"))
