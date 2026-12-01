class_name MineView
extends Control
## 採掘断面の描画。採掘所ごとの背景と、4つの穴でツルハシを振るモグラ。

signal open_mine
signal open_moles

var _gains: Array = []   # {spot, text, t}


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP


func _process(delta: float) -> void:
	var diggers := _diggers()
	for gn: Dictionary in Game.mining.gains:
		var spot := diggers.find(int(gn["mole"]))
		if spot >= 0 and _gains.size() < 24:
			_gains.append({"spot": spot, "text": "+1 " + Game.repo.ores[gn["ore"]]["name"], "t": 0.0})
	Game.mining.gains.clear()
	Game.mining.level_ups.clear()
	for g: Dictionary in _gains:
		g["t"] = float(g["t"]) + delta
	_gains = _gains.filter(func(g: Dictionary) -> bool: return float(g["t"]) < 0.9)
	queue_redraw()


func _diggers() -> Array:
	var out: Array = []
	for i in Game.state.moles.size():
		if Game.state.moles[i]["digging"]:
			out.append(i)
	return out


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		if e.position.y < 30:
			open_mine.emit()
		else:
			open_moles.emit()


func _draw() -> void:
	var s := Game.state
	var v: Dictionary = Game.repo.visuals
	var t := Time.get_ticks_msec() / 1000.0
	var f := UIKit.font()
	Art.mine_bg(self, Rect2(Vector2.ZERO, size), v["mine_themes"][s.mine_id], int(s.mine_id.substr(1)), t)
	# 採掘所名
	var name := "⛏ " + str(Game.repo.mines[s.mine_id]["name"]) + " ▾"
	var nw := f.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 20
	draw_style_box(UIKit.sb(Color(0, 0, 0, 0.75), UIKit.TRIM_D, 1, 999), Rect2(6, 5, nw, 22))
	draw_string(f, Vector2(16, 21), name, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.CREAM)
	# 鉱石在庫
	var x := 6.0
	for oid: String in Game.repo.mines[s.mine_id]["ore_ids"]:
		var txt := "%s %s" % [Game.repo.ores[oid]["name"], UIKit.fmt(s.ore(oid))]
		var w := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x + 26
		draw_style_box(UIKit.sb(Color(0, 0, 0, 0.65), Color(0, 0, 0, 0), 0, 999), Rect2(x, 31, w, 18))
		Art.ore(self, Vector2(x + 10, 40), 5, Art.col(v["ore_colors"][oid]))
		draw_string(f, Vector2(x + 19, 45), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UIKit.CREAM)
		x += w + 4
	# 4つの穴
	var diggers := _diggers()
	var spot_w := (size.x - 12) / Rules.DIG_SPOTS
	var ms := minf(spot_w / 86.0, (size.y - 90) / 70.0)
	for k in Rules.DIG_SPOTS:
		var cx := 6 + spot_w * (k + 0.5)
		var by := size.y - 34
		Art.ellipse(self, Vector2(cx + 4 * ms, by - 2), 28 * ms, 7 * ms, Color(0, 0, 0, 0.55))
		if k >= diggers.size():
			_center_text(f, "空き", Vector2(cx, by + 14), 11, UIKit.DIM)
			continue
		var i: int = diggers[k]
		var m: Dictionary = s.moles[i]
		var hmax := Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
		var ratio := float(m["stamina"]) / hmax
		var p := s.pickaxe(int(m["pick_uid"]))
		var blade := Art.col(v["pickaxe_colors"][p["id"]]) if not p.is_empty() else Color.GRAY
		var can := not Game.mining.minable_ores(s, m).is_empty()
		var period := 0.9 / Rules.fatigue_multiplier(ratio)
		Art.mole(self, Vector2(cx + 4 * ms, by), ms, v["moles"][int(m["look"]) % 8], "dig" if can else "idle", t + i * 0.23, blade, period)
		_center_text(f, "%s Lv.%d" % [Game.mole_name(i), int(m["level"])], Vector2(cx, by + 11), 10, UIKit.CREAM if can else UIKit.NG)
		var br := Rect2(cx - spot_w * 0.36, by + 15, spot_w * 0.72, 5)
		draw_rect(br, Color(0, 0, 0, 0.7))
		Art.vgrad(self, Rect2(br.position, Vector2(br.size.x * ratio, br.size.y)), Art.col("#c8f09a"), Art.col("#6fae45"))
		_center_text(f, "%d%% %s" % [int(ratio * 100), Rules.fatigue_label(ratio)] if can else "掘れる鉱石なし", Vector2(cx, by + 31), 10, UIKit.CREAM if can else UIKit.NG)
	for g: Dictionary in _gains:
		var k2 := float(g["t"]) / 0.9
		var gx := 6 + spot_w * (int(g["spot"]) + 0.5)
		var gy := size.y - 100 - 26 * k2
		draw_string_outline(f, Vector2(gx - 20, gy), g["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 4, Color(0, 0, 0, 1 - k2))
		draw_string(f, Vector2(gx - 20, gy), g["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1, 1, 1, 1 - k2))


func _center_text(f: Font, text: String, pos: Vector2, fs: int, c: Color) -> void:
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	draw_string_outline(f, Vector2(pos.x - w / 2, pos.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 3, Color(0, 0, 0, 0.8))
	draw_string(f, Vector2(pos.x - w / 2, pos.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)
