class_name MagicCircle
extends Control
## 合成の魔法陣（楕円の二重円＋点線の円＋六芒星＋頂点の光点）。ゆっくり回って脈打つ。

var _t := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var c := size * 0.5
	var rx := size.x * 0.45
	var ry := size.y * 0.4
	var pulse := 0.75 + sin(_t * 2.0) * 0.25
	var violet := Color(0.75, 0.55, 1.0, 0.85 * pulse)
	var cyan := Color(0.47, 0.9, 1.0, 0.75 * pulse)
	_ellipse(c, rx, ry, violet, 3.0, 0.0, false)
	_ellipse(c, rx * 0.9, ry * 0.9, Color(violet, 0.5), 1.5, _t * 0.3, true)
	_ellipse(c, rx * 0.6, ry * 0.6, cyan, 2.5, 0.0, false)
	for tri in 2:
		var pts := PackedVector2Array()
		for k in 4:
			var a := -PI / 2.0 + TAU * (k % 3) / 3.0 + tri * PI + _t * 0.2
			pts.append(c + Vector2(cos(a) * rx * 0.9, sin(a) * ry * 0.9))
		draw_polyline(pts, Color(violet, 0.55), 1.5, true)
	for k in 6:
		var a := TAU * k / 6.0 + _t * 0.2
		draw_circle(c + Vector2(cos(a) * rx, sin(a) * ry), 4.0, Color(0.86, 0.75, 1.0, pulse))


func _ellipse(c: Vector2, rx: float, ry: float, col: Color, w: float, rot: float, dashed: bool) -> void:
	var n := 64
	for i in n:
		if dashed and i % 2 == 1:
			continue
		var a0 := TAU * i / n + rot
		var a1 := TAU * (i + 1) / n + rot
		draw_line(c + Vector2(cos(a0) * rx, sin(a0) * ry), c + Vector2(cos(a1) * rx, sin(a1) * ry), col, w, true)
