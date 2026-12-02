class_name CheckBadge
extends Control
## 選択中のカード右上に付ける緑のチェック（カンプの SVG：緑の円＋金の縁＋白いチェック）。


func _init() -> void:
	custom_minimum_size = Vector2(28, 28)
	size = Vector2(28, 28)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var c := Vector2(14, 14)
	draw_circle(c, 13.0, Color("#ffd45c"))
	draw_circle(c, 10.6, Color("#4fae3b"))
	draw_polyline(PackedVector2Array([Vector2(8, 14.5), Vector2(12, 18.5), Vector2(20, 9.5)]), Color.WHITE, 3.2, true)
