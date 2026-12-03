class_name TeaCup
extends Node2D
## 湯気の立つ湯のみ（tray=true なら木の盆に湯のみと急須）。休憩所の飲茶・差し入れに使う。

var tray := false
var _t := 0.0


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if tray:
		draw_rect(Rect2(-4, 10, 44, 6), Color("#8a5a2a"))
		draw_rect(Rect2(-4, 10, 44, 2), Color("#b07a3a"))
		_cup(Vector2(6, 10))
		# 急須
		draw_circle(Vector2(28, 3), 7.0, Color("#6e7a52"))
		draw_line(Vector2(34, 1), Vector2(40, -3), Color("#6e7a52"), 2.5)
		draw_circle(Vector2(28, -4), 2.0, Color("#4e5a3a"))
	else:
		_cup(Vector2.ZERO)


func _cup(o: Vector2) -> void:
	var pts := PackedVector2Array([o + Vector2(-7, -10), o + Vector2(7, -10), o + Vector2(5, 0), o + Vector2(-5, 0)])
	draw_colored_polygon(pts, Color("#f7ecd2"))
	draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2], pts[3], pts[0]]), Color("#6e4a10"), 1.5, true)
	draw_rect(Rect2(o + Vector2(-6, -9), Vector2(12, 2)), Color("#7aa04a"))
	for k in 2:
		var ph := _t * 2.0 + k * 1.7
		var a := clampf(0.55 - fmod(ph, 2.0) * 0.27, 0.0, 0.55)
		var y := -12.0 - fmod(ph, 2.0) * 6.0
		draw_arc(o + Vector2(-2 + k * 4 + sin(ph) * 1.5, y), 2.5, PI * 0.2, PI * 1.2, 8, Color(1, 1, 1, a), 1.5, true)
