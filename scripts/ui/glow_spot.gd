class_name GlowSpot
extends Control
## 楕円の放射グラデーション（スポットライト・足元の影）。中心が color、外周で透明。

@export var color := Color(1, 1, 1, 0.3):
	set(v):
		color = v
		queue_redraw()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var c := size * 0.5
	var steps := 24
	for i in steps:
		var t := 1.0 - float(i) / steps
		var col := color
		col.a = color.a / steps
		var pts := PackedVector2Array()
		for k in 40:
			var a := TAU * k / 40.0
			pts.append(c + Vector2(cos(a) * c.x * t, sin(a) * c.y * t))
		draw_colored_polygon(pts, Color(col.r, col.g, col.b, minf(col.a, 1.0)))
