class_name Art
extends RefCounted
## 仮素材の描画（WIREFRAME.html の SVG を移植）。本番は ASSET_LIST.csv の画像に差し替える。
## 各キャラは「足元中央」を origin とし、s = 1 SVG 単位あたりのピクセル数。

const OUTLINE := Color(0, 0, 0, 0.33)


static func col(hex: String) -> Color:
	return Color.html(hex)


static func _begin(ci: CanvasItem, origin: Vector2, s: float, flip: float, anchor: Vector2) -> Transform2D:
	var xf := Transform2D(0.0, Vector2(s * flip, s), 0.0, origin) * Transform2D(0.0, -anchor)
	ci.draw_set_transform_matrix(xf)
	return xf


static func _end(ci: CanvasItem) -> void:
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


static func ellipse(ci: CanvasItem, c: Vector2, rx: float, ry: float, color: Color) -> void:
	var pts := PackedVector2Array()
	for i in 20:
		var a := TAU * i / 20.0
		pts.append(c + Vector2(cos(a) * rx, sin(a) * ry))
	ci.draw_colored_polygon(pts, color)


static func box(ci: CanvasItem, x: float, y: float, w: float, h: float, color: Color, outline := true) -> void:
	ci.draw_rect(Rect2(x, y, w, h), color)
	if outline:
		ci.draw_rect(Rect2(x, y, w, h), OUTLINE, false, 1.5)


static func vgrad(ci: CanvasItem, r: Rect2, top: Color, bottom: Color) -> void:
	ci.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]),
		PackedColorArray([top, top, bottom, bottom]))


static func swing_angle(phase: float) -> float:
	## 0〜15% 振りかぶり、55% で振り下ろし、70% で戻る
	var a0 := deg_to_rad(-35.0)
	var a1 := deg_to_rad(100.0)
	if phase < 0.15:
		return a0
	if phase < 0.55:
		var k := (phase - 0.15) / 0.4
		return lerpf(a0, a1, k * k)
	if phase < 0.7:
		return lerpf(a1, a0, (phase - 0.55) / 0.15)
	return a0


# ---------------- ゴーレム ----------------
static func golem(ci: CanvasItem, origin: Vector2, s: float, body: Color, role: String, t: float, bob := true, flip := 1.0) -> void:
	var dy := sin(t * TAU * 2.0) * 1.5 if bob else 0.0
	_begin(ci, origin + Vector2(0, dy * s * 0.3), s, flip, Vector2(23, 50))
	var eye := {"メイジ": "#ff9a3c", "ヒーラー": "#9dff8a", "アサシン": "#ff5a7a", "支援": "#ffe27a", "万能": "#ffffff"}.get(role, "#7ff0ff") as String
	box(ci, 13, 41, 8, 9, body)
	box(ci, 25, 41, 8, 9, body)
	box(ci, 10, 20, 26, 22, body)
	ci.draw_rect(Rect2(13, 22, 20, 4), Color(1, 1, 1, 0.2))
	box(ci, 14, 6, 18, 16, body)
	ci.draw_rect(Rect2(16, 11, 4, 3), col(eye))
	ci.draw_rect(Rect2(23, 11, 4, 3), col(eye))
	box(ci, 35, 22, 7, 13, body.darkened(0.1))
	match role:
		"タンク":
			box(ci, 0, 18, 10, 22, col("#8a8f96"))
		"メイジ":
			ci.draw_circle(Vector2(5, 19), 4.5, Color(1, 0.48, 0.17, 0.6 + 0.4 * sin(t * 6.0)))
		"ヒーラー":
			ci.draw_line(Vector2(2, 18), Vector2(10, 18), col("#9dff8a"), 3)
			ci.draw_line(Vector2(6, 14), Vector2(6, 22), col("#9dff8a"), 3)
		"アサシン":
			ci.draw_colored_polygon(PackedVector2Array([Vector2(1, 30), Vector2(-2, 16), Vector2(5, 28)]), col("#d6dde6"))
		"支援":
			ci.draw_line(Vector2(6, 40), Vector2(6, 6), col("#7b5534"), 2)
			ci.draw_colored_polygon(PackedVector2Array([Vector2(6, 6), Vector2(-4, 10), Vector2(6, 14)]), col("#ffe27a"))
		"万能":
			ci.draw_colored_polygon(PackedVector2Array([Vector2(15, 6), Vector2(17, 0), Vector2(21, 4), Vector2(23, -1), Vector2(25, 4), Vector2(29, 0), Vector2(31, 6)]), col("#ffe27a"))
	box(ci, 3, 22, 8, 15, body)
	_end(ci)


# ---------------- 敵 ----------------
static func enemy(ci: CanvasItem, origin: Vector2, s: float, eid: String, role: String, t: float, stage_idx: int) -> void:
	var n := int(eid.substr(1))
	var hue := fmod(0.33 + stage_idx * 0.11, 1.0)
	var c := Color.from_hsv(hue, 0.55, 0.75)
	var boss := role == "ボス"
	var dy := sin(t * TAU * 2.0) * 1.5
	_begin(ci, origin + Vector2(0, dy * s * 0.3), s, 1.0, Vector2(23, 50))
	if n == 1 or n == 3 or (boss and stage_idx == 0):
		var pts := PackedVector2Array()
		for i in 13:
			var a := PI + PI * i / 12.0
			pts.append(Vector2(23 + cos(a) * 18, 46 + sin(a) * 28))
		ci.draw_colored_polygon(pts, col("#7ccf5c") if not boss else col("#5fb24a"))
		ci.draw_circle(Vector2(28, 33), 3, Color.WHITE)
		ci.draw_circle(Vector2(35, 33), 3, Color.WHITE)
		ci.draw_circle(Vector2(29, 33), 1.5, Color.BLACK)
		ci.draw_circle(Vector2(36, 33), 1.5, Color.BLACK)
	elif role == "速攻":
		ellipse(ci, Vector2(22, 40), 15, 9, c.darkened(0.2))
		ci.draw_circle(Vector2(34, 34), 7, c)
		ci.draw_circle(Vector2(33, 27), 3.5, col("#c9a0a8"))
		ci.draw_circle(Vector2(37, 33), 1.6, Color.RED)
		ci.draw_line(Vector2(8, 40), Vector2(2, 30), col("#c9a0a8"), 2)
	else:
		box(ci, 15, 40, 6, 10, c.darkened(0.3))
		box(ci, 25, 40, 6, 10, c.darkened(0.3))
		box(ci, 12, 20, 22, 22, c)
		ci.draw_circle(Vector2(23, 13), 8, c.lightened(0.1))
		ci.draw_circle(Vector2(26, 12), 1.8, Color.RED)
		match role:
			"遠距離":
				ci.draw_arc(Vector2(36, 28), 9, -1.2, 1.2, 8, col("#a77b4a"), 2)
			"タンク":
				box(ci, 32, 20, 10, 22, col("#6a6f76"))
			_:
				ci.draw_line(Vector2(34, 34), Vector2(44, 16), col("#d6dde6"), 3)
	if boss:
		ci.draw_colored_polygon(PackedVector2Array([Vector2(13, 19), Vector2(16, 9), Vector2(21, 16), Vector2(24, 7), Vector2(27, 16), Vector2(32, 9), Vector2(34, 19)]), col("#f4cf62"))
	_end(ci)


# ---------------- モグラ ----------------
## mode: "dig"（スイング）, "idle"（呼吸・担ぎ揺れ・まばたき）, "tea"（飲茶）
static func mole(ci: CanvasItem, origin: Vector2, s: float, look: Dictionary, mode: String, t: float, blade: Color, period := 0.9) -> void:
	var xf := _begin(ci, origin, s, 1.0, Vector2(44, 62))
	ellipse(ci, Vector2(44, 58), 30, 8, Color(0, 0, 0, 0.45))
	var breathe := 1.0 + (0.03 * sin(t * TAU / 2.4) if mode != "dig" else 0.0)
	# 体と頭（呼吸は縦スケール）
	ci.draw_set_transform_matrix(xf * Transform2D(0.0, Vector2(1, breathe), 0.0, Vector2(0, 58 * (1 - breathe))))
	ellipse(ci, Vector2(30, 44), 16, 14, col(look["body"]))
	ellipse(ci, Vector2(26, 47), 8, 7, Color(1, 1, 1, 0.07))
	ci.draw_circle(Vector2(36, 28), 11, col(look["fur"]))
	ci.draw_colored_polygon(PackedVector2Array([Vector2(28, 21), Vector2(29, 16), Vector2(33, 12.5), Vector2(36, 12), Vector2(39, 12.5), Vector2(43, 16), Vector2(44, 21)]), col(look["hat"]))
	ci.draw_circle(Vector2(36, 16), 2.2, col("#fff6c0"))
	ellipse(ci, Vector2(46, 30), 4.5, 3.2, col("#ef9f9b"))
	match look.get("extra", ""):
		"goggles":
			box(ci, 30, 20, 16, 6, col("#2a2a2a"), false)
			ci.draw_circle(Vector2(35, 23), 2.6, col("#7fd0ff"))
			ci.draw_circle(Vector2(42, 23), 2.6, col("#7fd0ff"))
		"scarf":
			ci.draw_colored_polygon(PackedVector2Array([Vector2(24, 36), Vector2(46, 36), Vector2(46, 40), Vector2(24, 40)]), col("#d94a4a"))
			ci.draw_colored_polygon(PackedVector2Array([Vector2(28, 39), Vector2(25, 48), Vector2(30, 47)]), col("#d94a4a"))
		"bandana":
			ci.draw_colored_polygon(PackedVector2Array([Vector2(26, 34), Vector2(46, 34), Vector2(44, 38), Vector2(28, 38)]), col("#4a90d9"))
		"ribbon":
			ci.draw_colored_polygon(PackedVector2Array([Vector2(44, 14), Vector2(50, 10), Vector2(50, 18)]), col("#ff8ad0"))
	if look.get("extra", "") != "goggles":
		var blink := fmod(t, 4.0) > 3.85 and mode != "dig"
		if blink:
			ci.draw_line(Vector2(37.5, 26), Vector2(40.5, 26), Color.BLACK, 1.2)
		else:
			ci.draw_circle(Vector2(39, 26), 1.6, Color.BLACK)
	ci.draw_set_transform_matrix(xf)
	if mode == "tea":
		var sip := 0.0
		var ph := fmod(t, 3.0) / 3.0
		if ph > 0.3 and ph < 0.7:
			sip = -0.6 * sin((ph - 0.3) / 0.4 * PI)
		ci.draw_set_transform_matrix(xf * Transform2D(sip, Vector2(42, 43)))
		box(ci, 0, -9, 9, 9, Color.WHITE, false)
		ci.draw_arc(Vector2(10, -5), 2.5, -PI / 2, PI / 2, 6, Color.WHITE, 1.5)
		ci.draw_set_transform_matrix(xf)
		var steam := 0.5 + 0.5 * sin(t * 3.0)
		ci.draw_line(Vector2(45, 30), Vector2(45, 24), Color(1, 1, 1, 0.5 * steam), 1)
		ci.draw_line(Vector2(48, 30), Vector2(48, 24), Color(1, 1, 1, 0.5 * (1 - steam)), 1)
	else:
		var ang: float
		if mode == "dig":
			ang = swing_angle(fmod(t, period) / period)
		else:
			ang = deg_to_rad(-34.0 + 6.0 * sin(t * TAU / 2.4))
		ci.draw_set_transform_matrix(xf * Transform2D(ang, Vector2(40, 40)))
		ci.draw_line(Vector2(0, 0), Vector2(0, -26), col("#a77b4a"), 3.5)
		ci.draw_colored_polygon(PackedVector2Array([Vector2(-12, -22), Vector2(-6, -27), Vector2(0, -28.5), Vector2(6, -27), Vector2(12, -22), Vector2(0, -25.5)]), blade)
		ci.draw_polyline(PackedVector2Array([Vector2(-12, -22), Vector2(-6, -27), Vector2(0, -28.5), Vector2(6, -27), Vector2(12, -22)]), Color(0, 0, 0, 0.5), 1.0)
		ellipse(ci, Vector2.ZERO, 5, 3.6, col("#ef9f9b"))
		ci.draw_set_transform_matrix(xf)
		if mode == "dig":
			var ph2 := fmod(t, period) / period
			if ph2 > 0.55:
				var k := (ph2 - 0.55) / 0.45
				var a := 1.0 - k
				ci.draw_circle(Vector2(56 + 7 * k, 56 - 13 * k), 2.4, Color(0.79, 0.7, 0.55, a))
				ci.draw_circle(Vector2(59 - 6 * k, 56 - 10 * k), 1.8, Color(0.91, 0.85, 0.72, a))
	_end(ci)


# ---------------- ツルハシ・鉱石・素材 ----------------
static func pickaxe(ci: CanvasItem, center: Vector2, s: float, blade: Color, id: String, t: float) -> void:
	_begin(ci, center, s, 1.0, Vector2(20, 20))
	var special := id.begins_with("SP")
	var tier := int(id.substr(1)) if not special else 5
	if tier >= 5:
		ci.draw_circle(Vector2(22, 14), 13, Color(blade, 0.18 + 0.12 * sin(t * 3.5)))
	if id == "SP02":
		for y in [14, 20, 26]:
			ci.draw_line(Vector2(0, y), Vector2(10, y), Color(0.75, 0.96, 1, 0.6 + 0.4 * sin(t * 5 + y)), 2)
	ci.draw_line(Vector2(8, 36), Vector2(26, 10), col("#a77b4a"), 4)
	ci.draw_line(Vector2(9, 33), Vector2(11, 30), col("#5a3d20"), 4)
	var head := PackedVector2Array([Vector2(10, 8), Vector2(17, 4), Vector2(24, 3), Vector2(31, 7), Vector2(36, 14), Vector2(26, 10)])
	ci.draw_colored_polygon(head, blade)
	ci.draw_polyline(head + PackedVector2Array([Vector2(10, 8)]), Color(0, 0, 0, 0.5), 1.2)
	if id == "SP01":
		ci.draw_colored_polygon(PackedVector2Array([Vector2(25, 24), Vector2(33, 30), Vector2(30, 22)]), col("#4a90d9"))
	_end(ci)


static func ore(ci: CanvasItem, center: Vector2, r: float, color: Color) -> void:
	var pts := PackedVector2Array([center + Vector2(0, -r), center + Vector2(r, 0), center + Vector2(0, r), center + Vector2(-r, 0)])
	ci.draw_colored_polygon(pts, color)
	ci.draw_polyline(pts + PackedVector2Array([pts[0]]), Color(0, 0, 0, 0.5), 1.0)
	ci.draw_colored_polygon(PackedVector2Array([pts[0], center + Vector2(r * 0.4, -r * 0.2), center]), Color(1, 1, 1, 0.35))


static func material(ci: CanvasItem, center: Vector2, r: float, id: String, golem_color: Color) -> void:
	var n := int(id.substr(1))
	match id[0]:
		"F":
			var pts := PackedVector2Array([center + Vector2(-0.7, 0.4) * r, center + Vector2(-0.25, -0.6) * r, center + Vector2(0.7, -0.35) * r, center + Vector2(0.4, 0.6) * r])
			ci.draw_colored_polygon(pts, Color.from_hsv(fmod(n * 0.083, 1.0), 0.35, 0.6))
			ci.draw_polyline(pts + PackedVector2Array([pts[0]]), Color(0, 0, 0, 0.5), 1.0)
		"R":
			var pts := PackedVector2Array([center + Vector2(0, -r), center + Vector2(0.7 * r, 0), center + Vector2(0, r), center + Vector2(-0.7 * r, 0)])
			ci.draw_colored_polygon(pts, Color.from_hsv(fmod(0.55 + n * 0.04, 1.0), 0.6, 0.95))
			ci.draw_circle(center, r * 0.22, Color(1, 1, 1, 0.6))
		_:
			ci.draw_circle(center, r * 0.75, golem_color)
			ci.draw_arc(center, r * 0.75, 0, TAU, 20, Color(0, 0, 0, 0.5), 1.0)
			ci.draw_circle(center, r * 0.3, Color(1, 1, 1, 0.6))


static func coin(ci: CanvasItem, center: Vector2, r: float) -> void:
	ci.draw_circle(center, r, col("#c88d18"))
	ci.draw_circle(center + Vector2(-0.1, -0.1) * r, r * 0.8, col("#f2c23c"))
	ci.draw_circle(center + Vector2(-0.3, -0.3) * r, r * 0.3, col("#fff6b0"))


# ---------------- 拠点 ----------------
static func base_home(ci: CanvasItem, origin: Vector2, s: float, t: float) -> void:
	_begin(ci, origin, s, 1.0, Vector2(55, 128))
	box(ci, 16, 56, 78, 72, col("#8a7a66"))
	ci.draw_colored_polygon(PackedVector2Array([Vector2(10, 58), Vector2(55, 26), Vector2(100, 58)]), col("#a0523a"))
	box(ci, 70, 18, 14, 30, col("#6e5f50"))
	var k := fmod(t, 2.5) / 2.5
	ci.draw_circle(Vector2(77, 12 - 16 * k), 6 + 3 * k, Color(0.85, 0.85, 0.85, 0.7 * (1 - k)))
	box(ci, 32, 84, 34, 44, col("#2b1d12"), false)
	ci.draw_rect(Rect2(36, 100, 26, 24), Color(1, 0.54, 0.17, 0.75 + 0.25 * sin(t * 5)))
	_end(ci)


static func base_enemy(ci: CanvasItem, origin: Vector2, s: float, stage_idx: int, t: float) -> void:
	var c := Color.from_hsv(fmod(0.75 + stage_idx * 0.07, 1.0), 0.35, 0.38)
	_begin(ci, origin, s, 1.0, Vector2(55, 128))
	box(ci, 18, 40, 74, 88, c)
	for x in [24, 55, 86]:
		var h := 30.0 if x == 55 else 20.0
		ci.draw_colored_polygon(PackedVector2Array([Vector2(x - 10, 42), Vector2(x, 42 - h), Vector2(x + 10, 42)]), c.lightened(0.15))
	ci.draw_rect(Rect2(44, 92, 22, 36), Color(0.1, 0.07, 0.15))
	var glow := 0.7 + 0.3 * sin(t * 4)
	ci.draw_circle(Vector2(35, 62), 5, Color(1, 0.35, 0.35, glow))
	ci.draw_circle(Vector2(75, 62), 5, Color(1, 0.35, 0.35, glow))
	ci.draw_line(Vector2(55, 12), Vector2(55, -2), Color.BLACK, 2)
	var wave := sin(t * 4) * 2
	ci.draw_colored_polygon(PackedVector2Array([Vector2(55, -2), Vector2(72, 3 + wave), Vector2(55, 8)]), col("#c43c3c"))
	_end(ci)


static func lodge(ci: CanvasItem, origin: Vector2, s: float, _t: float) -> void:
	_begin(ci, origin, s, 1.0, Vector2(55, 128))
	box(ci, 14, 60, 82, 68, col("#c8a777"))
	ci.draw_colored_polygon(PackedVector2Array([Vector2(6, 62), Vector2(55, 28), Vector2(104, 62)]), col("#6f9a5a"))
	box(ci, 42, 92, 26, 36, col("#7b5534"))
	_end(ci)


# ---------------- 背景 ----------------
static func battle_bg(ci: CanvasItem, r: Rect2, theme: Array) -> void:
	vgrad(ci, Rect2(r.position, Vector2(r.size.x, r.size.y * 0.75)), col(theme[0]), col(theme[1]))
	var w := r.size.x
	var base_y := r.end.y - 52
	var hill1 := PackedVector2Array()
	var hill2 := PackedVector2Array()
	for i in 41:
		var x := r.position.x + w * i / 40.0
		hill1.append(Vector2(x, base_y - 40 - 22 * sin(i * 0.45) - 10 * sin(i * 1.3)))
		hill2.append(Vector2(x, base_y - 14 - 10 * sin(i * 0.33 + 1.0)))
	hill1.append(Vector2(r.end.x, base_y))
	hill1.append(Vector2(r.position.x, base_y))
	hill2.append(Vector2(r.end.x, base_y))
	hill2.append(Vector2(r.position.x, base_y))
	ci.draw_colored_polygon(hill1, col(theme[2]))
	ci.draw_colored_polygon(hill2, col(theme[3]))
	ci.draw_rect(Rect2(r.position.x, base_y, w, 8), col(theme[4]))
	ci.draw_rect(Rect2(r.position.x, base_y + 8, w, r.end.y - base_y - 8), col(theme[5]))
	ci.draw_rect(Rect2(r.position.x, base_y + 8, w, 2), Color(0, 0, 0, 0.15))


static func mine_bg(ci: CanvasItem, r: Rect2, th: Dictionary, seed_val: int, t: float) -> void:
	var l: Array = th["l"]
	var stops := [0.0, 0.34, 0.58, 0.8, 1.0]
	for i in 4:
		ci.draw_rect(Rect2(r.position.x, r.position.y + r.size.y * stops[i], r.size.x, r.size.y * (stops[i + 1] - stops[i]) + 1), col(l[i]))
	var top_h := r.size.y * 0.16
	if th["sky"] != null:
		vgrad(ci, Rect2(r.position, Vector2(r.size.x, top_h)), col(th["sky"][0]), col(th["sky"][1]))
		ci.draw_rect(Rect2(r.position.x, r.position.y + top_h, r.size.x, 7), col(th["top"]))
	else:
		ci.draw_rect(Rect2(r.position, Vector2(r.size.x, top_h)), col(th["top"]))
		var rr := RandomNumberGenerator.new()
		rr.seed = seed_val
		for k in 16:
			var x := r.position.x + rr.randf() * r.size.x
			var w := rr.randf_range(6, 14)
			var h := rr.randf_range(8, 22)
			ci.draw_colored_polygon(PackedVector2Array([Vector2(x - w / 2, r.position.y + top_h), Vector2(x, r.position.y + top_h + h), Vector2(x + w / 2, r.position.y + top_h)]), col(th["top"]))
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_val * 7 + 3
	var a := col(th["a"])
	for k in 18:
		var x := r.position.x + rng.randf() * r.size.x
		var y := r.position.y + r.size.y * rng.randf_range(0.3, 0.75)
		var sz := rng.randf_range(4, 10)
		var tw := 0.55 + 0.45 * sin(t * 2.8 + k)
		match th["deco"]:
			"rocks":
				ellipse(ci, Vector2(x, y), sz, sz * 0.6, Color(a, 0.45))
			"strata":
				ci.draw_line(Vector2(r.position.x, y), Vector2(r.end.x, y + rng.randf_range(-8, 8)), Color(a, 0.3), 2)
			"veins":
				var p1 := Vector2(x, y)
				var p2 := p1 + Vector2(rng.randf_range(-14, 14), rng.randf_range(-8, 8))
				ci.draw_polyline(PackedVector2Array([p1, p2, p2 + Vector2(rng.randf_range(-14, 14), rng.randf_range(-8, 8))]), Color(a, 0.7), 2.5)
				ci.draw_circle(p1, 2.4, a)
			"lava":
				ci.draw_polyline(PackedVector2Array([Vector2(x, y), Vector2(x + rng.randf_range(-10, 10), y + 12), Vector2(x + rng.randf_range(-6, 6), y + 26)]), Color(a, 0.5 + 0.4 * tw), 3)
			"crystal", "gems":
				var c: Color = a if th["deco"] == "crystal" else [col("#e0445a"), col("#3d6fe0"), col("#2fbf71")][k % 3]
				ci.draw_colored_polygon(PackedVector2Array([Vector2(x, y), Vector2(x + sz * 0.5, y - sz * 1.8), Vector2(x + sz, y)]), Color(c, 0.65 + 0.3 * tw))
			"roots":
				ci.draw_polyline(PackedVector2Array([Vector2(x, r.position.y + top_h), Vector2(x + rng.randf_range(-20, 20), y), Vector2(x + rng.randf_range(-10, 10), y + 40)]), col("#4a3520"), rng.randf_range(2, 4))
				if k % 3 == 0:
					ci.draw_circle(Vector2(x, y), 3, Color(a, tw))
			"bones":
				if k % 2 == 0:
					ci.draw_arc(Vector2(x, y + 10), 14, PI * 1.15, PI * 1.85, 8, Color(a, 0.55), 4)
			"ruins":
				if k % 3 == 0:
					ci.draw_rect(Rect2(x, y - 30, 12, 34), Color(a, 0.35))
					ci.draw_rect(Rect2(x - 3, y - 34, 18, 5), Color(a, 0.45))
			"stars":
				ci.draw_circle(Vector2(x, r.position.y + r.size.y * rng.randf_range(0.1, 0.8)), rng.randf_range(0.8, 2.2), Color(a, tw))
