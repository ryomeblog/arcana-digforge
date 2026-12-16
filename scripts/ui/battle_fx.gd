class_name BattleFx
extends Node2D

## 技の演出（手続き描画）。golem_designs.json の effects 1件＝1演出。
## 種類は id・説明文・anchor・phase から決める：斬撃の弧／着弾の破裂／魔法陣／飛び道具／ブレス・光線／回復の光／
## 衝撃波／上空からの落下／オーラ。色はゴーレムの palette。長さは frames / 30 秒。
## codex の演出キーフレーム（golemv2_<id>_fx_<effect>_k1..kn）が揃ったら、同じ入口でスプライト再生に差し替える。

const SheetDisplay = preload("res://scripts/ui/sheet_display.gd")
var kind := "glow"
var from_p := Vector2.ZERO
var to_p := Vector2.ZERO
var dir := -1.0
var cols: Array = []
var dur := 0.5
var size_px := 84.0
var scale_mult := 1.0
var elevate_px := 0.0
var _t := 0.0
var _seed := 0
## キーフレーム画像（codex 製）があれば、それを再生する（なければ手続き描画）
var _sheet: Texture2D
var _cols := 1
var _count := 0
var _cell := 256.0
var _alpha_scale := 1.0
var _a: Sprite2D
var _b: Sprite2D


static func spawn(layer: Node, rig: GolemRig, e: Dictionary) -> void:
	var fx := BattleFx.new()
	fx.kind = classify(e, String(rig.design.get("attack", {}).get("type", "melee")))
	var sync := String(e.get("sync", ""))
	var on_attack := sync.begins_with("attack") or sync.begins_with("heal") or sync.begins_with("buff")
	if not on_attack:
		# 出現・離着陸・待機などの演出は自分の位置だけに出す（標的へ飛ばさない）
		if fx.kind in ["projectile", "beam", "fall", "slash"]:
			fx.kind = "aura" if fx.kind != "slash" else "burst"
		e = e.duplicate()
		e["anchor"] = "self" if String(e.get("anchor", "self")) not in ["self", "weapon"] else e["anchor"]
	fx.dir = rig.dir
	fx.size_px = rig.height()
	fx.scale_mult = float(e.get("scale_mult", 1.0))
	fx.elevate_px = float(e.get("elevate_px", 0.0))
	fx.dur = maxf(0.25, float(e.get("frames", 14)) / 30.0)
	fx._seed = randi()
	for c in rig.palette:
		fx.cols.append(Color(String(c)))
	while fx.cols.size() < 4:
		fx.cols.append(Color.WHITE)
	var anchor := String(e.get("anchor", "self"))
	fx.from_p = rig.anchor_point("weapon")
	fx.to_p = rig.anchor_point(anchor)
	if fx.kind in ["projectile", "beam"]:
		fx.to_p = rig.anchor_point("target")
		if anchor == "sky_above_target":
			fx.from_p = rig.anchor_point("sky_above_target")
	if fx.kind == "dust":
		fx.to_p = rig.position + Vector2(0, -2)  # 足元
		fx.dur = minf(fx.dur, 0.45)
	if fx.kind == "fall":
		fx.from_p = rig.anchor_point("sky_above_target")
		fx.to_p = rig.anchor_point("ground_target")
	fx.position = Vector2.ZERO
	fx._try_sheet(rig, e)
	layer.add_child(fx)
	if String(e.get("layer", "front")) in ["back", "ground"]:
		layer.move_child(fx, 0)


static func classify(e: Dictionary, attack_type: String) -> String:
	var s := (String(e.get("id", "")) + " " + String(e.get("description_en", ""))).to_lower()
	var anchor := String(e.get("anchor", ""))
	var has := func(words: Array) -> bool:
		for w: String in words:
			if s.contains(w):
				return true
		return false
	# "rain"は単語境界で判定する（rainbow/drain/grain等の部分文字列で落下誤判定しない）
	var rain_re := RegEx.new()
	rain_re.compile("\brain\b")
	var has_rain := rain_re.search(s) != null
	if has.call(["footstep", "step", "puff", "skid", "landing dust"]) and anchor in ["self", ""]:
		return "dust"
	if anchor == "sky_above_target" or has.call(["meteor", "falling", "drop from", "star fall", "comet"]) or has_rain:
		return "fall"
	if anchor == "projectile" or has.call(["projectile", "orb", "bolt", "fireball", "arrow", "needle", "bullet", "shot", "missile", "throw", "rolling", "boulder"]):
		return "projectile"
	if has.call(["breath", "beam", "ray", "laser", "stream", "torrent", "jet"]):
		return "beam"
	if has.call(["circle", "rune", "sigil", "glyph", "seal"]):
		return "circle"
	if has.call(["heal", "sparkle", "leaf", "petal", "note", "blessing", "restore", "revive"]):
		return "heal"
	if has.call(["slash", "arc", "claw", "blade", "cut", "rake", "swing", "sweep", "crescent"]):
		return "slash"
	if has.call(["shockwave", "quake", "ring", "wave", "crack", "dust", "stomp", "slam"]):
		return "shock"
	if has.call(["impact", "hit", "burst", "shard", "spark", "explosion", "flash"]) or String(e.get("phase", "")) == "impact":
		return "burst"
	if has.call(["aura", "shield", "barrier", "glow", "chain", "link"]):
		return "aura"
	return "burst" if attack_type == "melee" else "aura"


func _common_sheet_id(e: Dictionary) -> String:
	var s := (String(e.get("id", "")) + " " + String(e.get("description_en", ""))).to_lower()
	if s.contains("revive"):
		return "revive"
	if s.contains("burn") or s.contains("ember"):
		return "burn"
	if s.contains("freeze") or s.contains("frost") or s.contains("ice"):
		return "freeze"
	if s.contains("slow"):
		return "slow"
	if s.contains("lightning") or s.contains("thunder") or s.contains("bolt"):
		return "lightning"
	if s.contains("barrier") or s.contains("shield"):
		return "barrier"
	match kind:
		"burst":
			return "hit"
		"shock", "fall":
			return "aoe"
		"heal":
			return "heal"
	return ""


func _try_sheet(rig: GolemRig, e: Dictionary) -> void:
	var folder := "golems" if rig.is_golem else "enemies"
	var effect_id := String(e.get("id", ""))
	var base := "res://assets/images/fx/%s/%s_%s_sheet" % [folder, rig.gid, effect_id]
	if not ResourceLoader.exists(base + ".png") or not FileAccess.file_exists(base + ".json"):
		var common := _common_sheet_id(e)
		if common == "":
			return
		base = "res://assets/images/fx/%s_sheet" % common
	if not ResourceLoader.exists(base + ".png") or not FileAccess.file_exists(base + ".json"):
		return
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	if not meta is Dictionary:
		return
	_sheet = load(base + ".png")
	_cols = int(meta.get("columns", 1))
	_cell = float(meta.get("cell_width", 256))
	var anims: Dictionary = meta.get("animations", {})
	_count = int((anims.values()[0] as Dictionary).get("frames", 1)) if not anims.is_empty() else 1
	var kind_scale := 1.5
	if kind == "slash":
		kind_scale = 1.9  # 斬撃は透過マージン分だけ大きめに
	elif kind in ["beam", "fall", "burst", "projectile"]:
		kind_scale = 2.2  # 必殺演出として読める太さ・大きさに（ブレス・落下・爆発・飛び道具）
	var sc := size_px * kind_scale / _cell * SheetDisplay.scale_factor(meta) * scale_mult  # ユニットの大きさに合わせ、シート占有率を正規化する
	_alpha_scale = SheetDisplay.alpha_factor(meta)
	var scx := sc
	var scy := sc
	if kind == "beam":
		var reach := maxf(from_p.distance_to(to_p), size_px * 2.0)
		scx = reach / (_cell * 0.55)  # ビーム・ブレスは術者から対象まで伸ばす（シートの光束は幅の55%程度を占有）
		scy = maxf(sc, scx * 0.22)  # 太さも射程に比例させ、必殺技として読める光束にする
	for i in 2:
		var sp := Sprite2D.new()
		sp.texture = _sheet
		sp.hframes = _cols
		sp.vframes = int(ceil(float(_count) / _cols))
		sp.scale = Vector2(scx, scy)
		sp.flip_h = dir > 0.0 and kind in ["slash", "beam", "projectile"]
		add_child(sp)
		if i == 0:
			_a = sp
		else:
			_b = sp


func _process(delta: float) -> void:
	_t += delta
	if _t >= dur:
		queue_free()
		return
	if _sheet:
		_play_sheet()
	else:
		queue_redraw()


func _play_sheet() -> void:
	## キーフレームの間はクロスフェードでつなぐ（30fps 相当に見せる）。飛び道具・落下は軌道に沿って動かす
	var p := clampf(_t / dur, 0.0, 1.0)
	var f := p * float(_count - 1)
	var i0 := int(floor(f))
	var i1 := mini(i0 + 1, _count - 1)
	var w := f - float(i0)
	_a.frame = i0
	_b.frame = i1
	_a.modulate.a = (1.0 - w) * _alpha_scale
	_b.modulate.a = w * _alpha_scale
	var pos := to_p
	if kind == "projectile":
		var q := _ease_in(minf(p * 1.25, 1.0))
		pos = from_p.lerp(to_p, q) + Vector2(0, -sin(PI * q) * 20.0)
	elif kind == "fall":
		pos = from_p.lerp(to_p, _ease_in(minf(p * 1.6, 1.0)))
	elif kind in ["slash", "beam"]:
		pos = from_p.lerp(to_p, 0.5) if kind == "beam" else from_p
	_a.position = pos + Vector2(0, -elevate_px)
	_b.position = pos + Vector2(0, -elevate_px)


func _draw() -> void:
	var p := clampf(_t / dur, 0.0, 1.0)
	var a := 1.0 - _ease_in(p)
	var c0: Color = cols[0]
	var c1: Color = cols[1]
	var c2: Color = cols[2]
	var s := size_px / 84.0 * 1.4  # 戦場の縮尺で見えるよう大きめに
	match kind:
		"slash":
			# 3本までの弧が前方を薙ぐ（溜めの残光つき）
			for k in 3:
				var ofs := Vector2(0, (k - 1) * 10.0 * s)
				var sweep := _ease_out(clampf(p * 1.6 - k * 0.12, 0.0, 1.0))
				var center := from_p + Vector2(dir * 10.0 * s, 0) + ofs
				var start := -PI * 0.75 if dir < 0.0 else -PI * 0.25
				var span := PI * 0.9 * sweep * (-1.0 if dir < 0.0 else 1.0)
				_arc_crescent(center, 34.0 * s, start, span, 9.0 * s * (1.0 - p * 0.5), Color(c2, a), Color(c0, a * 0.8))
		"burst":
			_burst(to_p, 28.0 * s * _ease_out(p), a, 10)
		"circle":
			var r := 34.0 * s * _ease_out(minf(p * 2.0, 1.0))
			var center := to_p
			_ellipse(center, r, r * 0.35, Color(c0, a), 3.0, _t * 2.0, false)
			_ellipse(center, r * 0.72, r * 0.25, Color(c2, a * 0.8), 2.0, -_t * 3.0, true)
			for k in 6:
				var ang := TAU * k / 6.0 + _t * 2.0
				draw_circle(center + Vector2(cos(ang) * r, sin(ang) * r * 0.35), 3.0 * s, Color(c2, a))
			draw_line(center, center + Vector2(0, -60.0 * s * p), Color(c0, a * 0.35), 10.0 * s)
		"projectile":
			var q := _ease_in(minf(p * 1.25, 1.0))
			var pos := from_p.lerp(to_p, q) + Vector2(0, -sin(PI * q) * 20.0 * s)
			for k in 8:  # 尾
				var qq := maxf(0.0, q - k * 0.03)
				var tp := from_p.lerp(to_p, qq) + Vector2(0, -sin(PI * qq) * 20.0 * s)
				draw_circle(tp, (9.0 - k) * s, Color(c0, a * (1.0 - k / 8.0) * 0.6))
			draw_circle(pos, 10.0 * s, Color(c0, a))
			draw_circle(pos, 6.0 * s, Color(c2, a))
			if p > 0.8:
				_burst(to_p, 26.0 * s * (p - 0.8) * 5.0, a, 8)
		"beam":
			var grow := _ease_out(minf(p * 3.0, 1.0))
			var end := from_p.lerp(to_p, grow)
			var w := 14.0 * s * (1.0 - p * 0.4)
			var flick := 0.85 + sin(_t * 60.0) * 0.15
			draw_line(from_p, end, Color(c1, a * 0.5), w * 2.0 * flick, true)
			draw_line(from_p, end, Color(c0, a), w * flick, true)
			draw_line(from_p, end, Color(c2, a), w * 0.4, true)
			if grow >= 1.0:
				_burst(to_p, 22.0 * s * (0.8 + sin(_t * 30.0) * 0.2), a, 8)
				_ellipse(to_p + Vector2(0, 30.0 * s), 30.0 * s * p + 10.0, 8.0 * s, Color(c0, a * 0.7), 3.0, 0.0, false)
		"heal":
			var rng := RandomNumberGenerator.new()
			rng.seed = _seed
			for k in 10:
				var x := rng.randf_range(-24.0, 24.0) * s
				var y := -rng.randf_range(0.0, 50.0) * s - 60.0 * s * p
				var pp := to_p + Vector2(x, y)
				_star(pp, (4.0 + rng.randf() * 3.0) * s, Color(c2 if k % 2 else Color("#a8f08a"), a))
			_ellipse(to_p + Vector2(0, 34.0 * s), 30.0 * s, 9.0 * s, Color(Color("#a8f08a"), a * 0.7), 3.0, 0.0, false)
		"shock":
			for k in 2:
				var r2 := (20.0 + 70.0 * _ease_out(clampf(p - k * 0.15, 0.0, 1.0))) * s
				_ellipse(to_p, r2, r2 * 0.25, Color(c0, a * (1.0 - k * 0.4)), 4.0 - k, 0.0, false)
			var rng2 := RandomNumberGenerator.new()
			rng2.seed = _seed
			for k in 8:
				var ang := rng2.randf_range(PI, TAU)
				var d := 40.0 * s * _ease_out(p)
				draw_circle(to_p + Vector2(cos(ang) * d, sin(ang) * d * 0.6), (5.0 - p * 4.0) * s, Color(c1, a))
		"fall":
			var q2 := _ease_in(minf(p * 1.6, 1.0))
			var pos2 := from_p.lerp(to_p, q2)
			draw_line(pos2 - (to_p - from_p).normalized() * 50.0 * s, pos2, Color(c0, a * 0.6), 10.0 * s, true)
			draw_circle(pos2, 11.0 * s, Color(c2, a))
			if q2 >= 1.0:
				_burst(to_p, 36.0 * s * clampf((p - 0.62) * 3.0, 0.0, 1.0), a, 12)
				_ellipse(to_p, 50.0 * s * p, 12.0 * s, Color(c0, a), 3.0, 0.0, false)
		"dust":
			var rng3 := RandomNumberGenerator.new()
			rng3.seed = _seed
			for k in 4:
				var off := Vector2(rng3.randf_range(-12.0, 12.0) * s, 0)
				var rise := Vector2(-dir * rng3.randf_range(4.0, 12.0), -rng3.randf_range(2.0, 8.0)) * s * _ease_out(p)
				draw_circle(to_p + off + rise, (3.0 + 4.0 * p) * s * 0.6, Color(0.85, 0.78, 0.65, a * 0.55))
		_:  # aura
			var r3 := 40.0 * s * (0.8 + 0.2 * sin(_t * 8.0))
			_ellipse(to_p, r3, r3 * 1.1, Color(c0, a * 0.45), 4.0, 0.0, false)
			_ellipse(to_p, r3 * 0.8, r3 * 0.9, Color(c2, a * 0.35), 2.0, 0.0, true)


func _burst(c: Vector2, r: float, a: float, n: int) -> void:
	var c0: Color = cols[0]
	var c2: Color = cols[2]
	var rng := RandomNumberGenerator.new()
	rng.seed = _seed
	for k in n:
		var ang := TAU * k / n + rng.randf() * 0.3
		var l := r * (0.7 + rng.randf() * 0.6)
		var dirv := Vector2(cos(ang), sin(ang))
		var nrm := Vector2(-dirv.y, dirv.x) * 3.0
		draw_colored_polygon(PackedVector2Array([c + nrm, c + dirv * l, c - nrm]), Color(c0, a))
	draw_circle(c, r * 0.35, Color(c2, a * 0.9))
	draw_circle(c, r * 0.18, Color(1, 1, 1, a))


func _arc_crescent(c: Vector2, r: float, start: float, span: float, w: float, col_in: Color, col_out: Color) -> void:
	var n := 18
	var outer := PackedVector2Array()
	var inner := PackedVector2Array()
	for i in n + 1:
		var t := float(i) / n
		var ang := start + span * t
		var thick := w * sin(PI * t)
		outer.append(c + Vector2(cos(ang), sin(ang)) * (r + thick))
		inner.append(c + Vector2(cos(ang), sin(ang)) * (r - thick * 0.3))
	inner.reverse()
	var poly := outer + inner
	if poly.size() >= 3 and absf(span) > 0.05:
		draw_colored_polygon(poly, col_out)
		draw_polyline(outer, col_in, 2.0, true)


func _ellipse(c: Vector2, rx: float, ry: float, col: Color, w: float, rot: float, dashed: bool) -> void:
	var n := 40
	for i in n:
		if dashed and i % 2 == 1:
			continue
		var a0 := TAU * i / n + rot
		var a1 := TAU * (i + 1) / n + rot
		draw_line(c + Vector2(cos(a0) * rx, sin(a0) * ry), c + Vector2(cos(a1) * rx, sin(a1) * ry), col, w, true)


func _star(c: Vector2, r: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 8:
		var ang := PI / 4.0 * i - PI / 2.0
		var rr := r if i % 2 == 0 else r * 0.4
		pts.append(c + Vector2(cos(ang), sin(ang)) * rr)
	draw_colored_polygon(pts, col)


static func _ease_out(x: float) -> float:
	return 1.0 - pow(1.0 - x, 3.0)


static func _ease_in(x: float) -> float:
	return x * x
