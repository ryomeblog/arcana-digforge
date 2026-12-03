class_name SpeedLines
extends Control
## 開封時の集中線（中心に向かう白い線が明滅する）。

var center := Vector2.ZERO
var _t := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(_t * 20.0)
	var r := size.length()
	for i in 70:
		var a := rng.randf() * TAU
		var inner := rng.randf_range(r * 0.22, r * 0.38)
		var w := rng.randf_range(1.0, 4.0)
		var dir := Vector2(cos(a), sin(a))
		var nrm := Vector2(-dir.y, dir.x)
		draw_colored_polygon(PackedVector2Array([center + dir * inner, center + dir * r + nrm * w * 3.0, center + dir * r - nrm * w * 3.0]), Color(1, 1, 1, rng.randf_range(0.15, 0.45)))
