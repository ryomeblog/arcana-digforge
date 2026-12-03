class_name Rays
extends Control
## 中心から放射する光の筋（ショップの詳細・報酬などの背後）。ゆっくり回る。

@export var color := Color(1.0, 0.86, 0.6, 0.12)
@export var count := 12
var _a := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	_a += delta * 0.15
	queue_redraw()


func _draw() -> void:
	var c := size * 0.5
	var r := size.length()
	for i in count:
		var a := _a + TAU * i / count
		var w := PI / count * 0.45
		draw_colored_polygon(PackedVector2Array([c, c + Vector2(cos(a - w), sin(a - w)) * r, c + Vector2(cos(a + w), sin(a + w)) * r]), color)
