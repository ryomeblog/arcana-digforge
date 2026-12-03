class_name Pips
extends Control
## 等級などを示す菱形の粒（埋まった数 n / 最大 max）。


var _n := 0
var _max := 4


func _init(n := 0, max_n := 4) -> void:
	_n = n
	_max = max_n
	custom_minimum_size = Vector2(max_n * 12, 12)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	for i in _max:
		var c := Vector2(6 + i * 12, 6)
		var pts := PackedVector2Array([c + Vector2(0, -5.5), c + Vector2(5.5, 0), c + Vector2(0, 5.5), c + Vector2(-5.5, 0)])
		draw_colored_polygon(pts, UIKit.DARK)
		var inner := PackedVector2Array([c + Vector2(0, -4.2), c + Vector2(4.2, 0), c + Vector2(0, 4.2), c + Vector2(-4.2, 0)])
		draw_colored_polygon(inner, UIKit.GOLD if i < _n else Color("#3a2b1d"))
