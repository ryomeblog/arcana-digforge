@tool
class_name GradBox
extends Control
## 角丸・縦グラデーション・縁取り・下側の厚み（押せるボタンの段差）を持つパネル。
## カンプ（docs/design/*.dc.html）の `linear-gradient` ＋ `border-bottom-width` を再現する。

@export var top_color := Color("#5a4430"):
	set(v):
		top_color = v
		queue_redraw()
@export var bottom_color := Color("#2f2318"):
	set(v):
		bottom_color = v
		queue_redraw()
@export var border_color := Color("#6a5034"):
	set(v):
		border_color = v
		queue_redraw()
@export var border_width := 2.0:
	set(v):
		border_width = v
		queue_redraw()
@export var lip := 0.0:  ## 下側の厚み（px）。押下時は 0 に近づける
	set(v):
		lip = v
		queue_redraw()
@export var radius := 12.0:
	set(v):
		radius = v
		queue_redraw()
@export var glow_color := Color(0, 0, 0, 0):  ## 外側の発光（選択中の枠など）
	set(v):
		glow_color = v
		queue_redraw()
@export var inner_shadow := false:  ## 凹んだパネル（inset 0 2px 10px #000）
	set(v):
		inner_shadow = v
		queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	if glow_color.a > 0.0:
		for i in 4:
			var g := glow_color
			g.a *= 0.22 * (4 - i) / 4.0
			_fill(r.grow(2.0 + i * 3.0), radius + 2.0 + i * 3.0, g, g)
	if lip > 0.0:
		_fill(r, radius, border_color.darkened(0.2), border_color.darkened(0.35))
		r.size.y -= lip
	if border_width > 0.0:
		_fill(r, radius, border_color, border_color)
		r = r.grow(-border_width)
	_fill(r, maxf(radius - border_width, 0.0), top_color, bottom_color)
	if inner_shadow:
		for i in 5:
			var c := Color(0, 0, 0, 0.16 - i * 0.03)
			draw_polyline(_shape(r.grow(-i), maxf(radius - border_width - i, 0.0)), c, 2.0, true)


func _fill(r: Rect2, rad: float, c_top: Color, c_bottom: Color) -> void:
	var pts := _shape(r, rad)
	var cols := PackedColorArray()
	for p in pts:
		var t := clampf((p.y - r.position.y) / maxf(r.size.y, 1.0), 0.0, 1.0)
		cols.append(c_top.lerp(c_bottom, t))
	draw_polygon(pts, cols)


static func _shape(r: Rect2, rad: float) -> PackedVector2Array:
	rad = minf(rad, minf(r.size.x, r.size.y) * 0.5)
	var pts := PackedVector2Array()
	var corners := [
		[r.position + Vector2(r.size.x - rad, rad), -PI / 2.0],
		[r.position + Vector2(r.size.x - rad, r.size.y - rad), 0.0],
		[r.position + Vector2(rad, r.size.y - rad), PI / 2.0],
		[r.position + Vector2(rad, rad), PI],
	]
	for c: Array in corners:
		var center: Vector2 = c[0]
		var a0: float = c[1]
		for k in 7:
			var a := a0 + PI / 2.0 * k / 6.0
			pts.append(center + Vector2(cos(a), sin(a)) * rad)
	return pts
