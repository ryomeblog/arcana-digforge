extends MenuScreen
## アイテム（docs/design/Items*.dc.html）。所持品をタブ（ツルハシ／鉱石／素材）で一覧。
## ツルハシは強化値と装備中のモグラを表示し、右の欄でモグラを選んで装備（装備中なら入れ替え）。

const TABS := ["ツルハシ", "鉱石", "素材"]

var tab_row: HBoxContainer
var grid_well: GradBox
var grid: GridContainer
var detail: VBoxContainer
var _tab := 0
var _sel := ""   # ツルハシは uid（文字列）、他はアイテムID


func title() -> String:
	return "アイテム"


func header_extra(row: HBoxContainer) -> void:
	row.add_child(GoldChip.new())


func build_body(b: Control) -> void:
	tab_row = HBoxContainer.new()
	tab_row.position = Vector2(2, -4)
	tab_row.add_theme_constant_override("separation", 4)
	b.add_child(tab_row)
	grid_well = well(Rect2(0, 34, b.size.x - 330 - 12, b.size.y - 34))
	b.add_child(grid_well)
	var scroll := ScrollContainer.new()
	scroll.position = Vector2(4, 6)
	scroll.size = grid_well.size - Vector2(8, 12)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	grid_well.add_child(scroll)
	var pad := MarginContainer.new()
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for k in ["left", "top", "right", "bottom"]:
		pad.add_theme_constant_override("margin_" + k, 6)
	scroll.add_child(pad)
	grid = GridContainer.new()
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pad.add_child(grid)
	var rw := well(Rect2(b.size.x - 330, 0, 330, b.size.y))
	b.add_child(rw)
	detail = VBoxContainer.new()
	detail.position = Vector2(14, 14)
	detail.size = Vector2(302, rw.size.y - 28)
	detail.add_theme_constant_override("separation", 8)
	rw.add_child(detail)
	_refresh()
	Game.state_changed.connect(_refresh)


func _refresh() -> void:
	var s := Game.state
	var counts := [s.pickaxes.size(), _owned(Game.repo.ores.keys(), true).size(), _owned(_material_ids(), false).size()]
	for c in tab_row.get_children():
		c.queue_free()
	for i in TABS.size():
		var on := i == _tab
		var st := {"top": Color("#ffe08a"), "bottom": Color("#e0a23a"), "border": Color("#6e4a10"), "color": Color("#3a2405")} if on \
			else {"top": Color("#3a2b1d"), "bottom": Color("#3a2b1d"), "border": Color("#5a4430"), "color": UIKit.MUTED}
		var t := GameButton.make("%s %d" % [TABS[i], counts[i]], st.merged({"radius": 12.0, "lip": 0.0, "font_size": 14, "weight": 900}))
		t.custom_minimum_size = Vector2(0, 36)
		var k := i
		t.pressed.connect(func() -> void:
			_tab = k
			_sel = ""
			_refresh())
		tab_row.add_child(t)
	for c in grid.get_children():
		c.queue_free()
	match _tab:
		0: _fill_picks()
		1: _fill_stack(_owned(Game.repo.ores.keys(), true), true)
		2: _fill_stack(_owned(_material_ids(), false), false)
	_show_detail()


static func _material_ids() -> Array:
	var ids: Array = []
	for p in ["F", "R"]:
		for i in range(1, 11):
			ids.append("%s%02d" % [p, i])
	for i in range(1, 51):
		ids.append("C%02d" % i)
	return ids


static func _owned(ids: Array, ore: bool) -> Array:
	var out: Array = []
	var sorted := ids.duplicate()
	sorted.sort()
	for id: String in sorted:
		var n := Game.state.ore(id) if ore else Game.state.mat(id)
		if n > 0:
			out.append(id)
	return out


func _fill_picks() -> void:
	grid.columns = 5
	var s := Game.state
	var picks := s.pickaxes.duplicate()
	picks.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ta := int(Game.repo.pickaxes[a["id"]]["tier"])
		var tb := int(Game.repo.pickaxes[b["id"]]["tier"])
		return ta > tb if ta != tb else int(a["upgrade"]) > int(b["upgrade"]))
	if _sel == "" and not picks.is_empty():
		_sel = str(picks[0]["uid"])
	for p: Dictionary in picks:
		var uid := int(p["uid"])
		var c := _card(Game.pickaxe_texture(String(p["id"])), String(Game.repo.pickaxes[p["id"]]["name"]), 168, str(uid) == _sel)
		var up := UIKit.label("+%d" % int(p["upgrade"]), 13, UIKit.GOLD, 900)
		var us := UIKit.pill(Color(0, 0, 0, 0.6), 6)
		us.content_margin_left = 8
		us.content_margin_right = 8
		us.content_margin_top = 0
		us.content_margin_bottom = 0
		var upp := UIKit.panel(up, us)
		upp.position = Vector2(8, 8)
		c.add_child(upp)
		var owner := s.pick_owner(uid)
		var tag := HBoxContainer.new()
		tag.add_theme_constant_override("separation", 4)
		if owner >= 0:
			var mi := image(Game.mole_texture(int(s.moles[owner]["look"])))
			mi.custom_minimum_size = Vector2(22, 22)
			tag.add_child(mi)
		tag.add_child(UIKit.label(Game.mole_name(int(s.moles[owner]["look"])) if owner >= 0 else "未装備", 11, UIKit.CREAM, 800))
		var ts := UIKit.pill(Color(0.31, 0.6, 0.23, 0.55) if owner >= 0 else Color(0, 0, 0, 0.5), 11)
		ts.content_margin_left = 2 if owner >= 0 else 8
		ts.content_margin_right = 8
		ts.content_margin_top = 0
		ts.content_margin_bottom = 0
		var tp := UIKit.panel(tag, ts)
		tp.name = "Tag"
		c.add_child(tp)
		c.resized.connect(func() -> void: tp.position = Vector2((c.size.x - tp.size.x) * 0.5, c.size.y - 30))
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel = str(uid)
				_refresh())
		grid.add_child(c)


func _fill_stack(ids: Array, ore: bool) -> void:
	grid.columns = 8
	if _sel == "" and not ids.is_empty():
		_sel = ids[0]
	for id: String in ids:
		var n := Game.state.ore(id) if ore else Game.state.mat(id)
		var c := _card(Game.item_texture(id), "", 92, id == _sel)
		var cnt := UIKit.outlined(UIKit.label(UIKit.fmt(n), 13, UIKit.CREAM, 900), Color.BLACK, 4)
		cnt.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		c.add_child(cnt)
		c.resized.connect(func() -> void:
			cnt.position = Vector2(4, c.size.y - 22)
			cnt.size = Vector2(c.size.x - 10, 18))
		c.tooltip_text = Game.item_name(id)
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel = id
				_show_detail()
				for k in grid.get_children():
					select_border(k, k.get_meta("id", "") == id))
		c.set_meta("id", id)
		grid.add_child(c)
	if ids.is_empty():
		var l := UIKit.label("まだ持っていません", 14, UIKit.MUTED, 800)
		grid.add_child(l)


func _card(tex: Texture2D, label: String, h: float, on: bool) -> GradBox:
	var c := GradBox.new()
	c.top_color = Color("#4a3826")
	c.bottom_color = Color("#2b2016")
	c.radius = 12.0
	c.custom_minimum_size = Vector2(0, h)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	select_border(c, on)
	var img := image(tex)
	c.add_child(img)
	var nm: Label = null
	if label != "":
		nm = UIKit.label(label, 13, UIKit.CREAM, 900)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(nm)
	c.resized.connect(func() -> void:
		if label != "":
			img.position = Vector2((c.size.x - 96) * 0.5, 12)
			img.size = Vector2(96, 96)
			nm.position = Vector2(0, c.size.y - 56)
			nm.size = Vector2(c.size.x, 20)
		else:
			img.position = Vector2(8, 6)
			img.size = Vector2(c.size.x - 16, c.size.y - 26))
	return c


func _show_detail() -> void:
	for c in detail.get_children():
		c.queue_free()
	if _sel == "":
		return
	if _tab == 0:
		_pick_detail(int(_sel))
	else:
		_stack_detail(_sel)


func _pick_detail(uid: int) -> void:
	var s := Game.state
	var p := s.pickaxe(uid)
	if p.is_empty():
		return
	var pm: Dictionary = Game.repo.pickaxes[p["id"]]
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	var slot := GradBox.new()
	slot.top_color = Color("#6a5034")
	slot.bottom_color = Color("#2b2016")
	slot.border_color = Color("#e2bb62")
	slot.radius = 14.0
	slot.custom_minimum_size = Vector2(76, 76)
	var it := image(Game.pickaxe_texture(String(p["id"])))
	it.position = Vector2(3, 3)
	it.size = Vector2(70, 70)
	slot.add_child(it)
	head.add_child(slot)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var nm := HBoxContainer.new()
	nm.add_child(UIKit.label(String(pm["name"]), 17, UIKit.CREAM, 900))
	nm.add_child(UIKit.label(" +%d" % int(p["upgrade"]), 17, UIKit.GOLD, 900))
	v.add_child(nm)
	var spd := Rules.mining_speed(1, 0, float(pm["speed_multiplier"]), int(p["upgrade"])) / Rules.BASE_SPEED
	v.add_child(UIKit.label("等級%d ｜ 速度 ×%.2f（強化込み）" % [int(pm["tier"]), spd], 12, UIKit.MUTED, 700))
	head.add_child(v)
	detail.add_child(head)
	if pm.get("ore_whitelist") != null or float(pm.get("exp_multiplier", 1.0)) != 1.0:
		var note := "掘れる鉱石：%s ｜ 経験値 ×%.1f" % ["・".join((pm["ore_whitelist"] as Array).map(func(o: String) -> String: return String(Game.repo.ores[o]["name"]))) if pm.get("ore_whitelist") != null else "等級どおり", float(pm["exp_multiplier"])]
		detail.add_child(UIKit.label(note, 11, Color("#9fe0ff"), 800))
	detail.add_child(UIKit.label("装備させるモグラを選ぶ", 13, Color("#e2bb62"), 900))
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	var owner := s.pick_owner(uid)
	for i in s.moles.size():
		var m: Dictionary = s.moles[i]
		var c := GradBox.new()
		c.top_color = Color("#4a3826")
		c.bottom_color = Color("#2b2016")
		c.radius = 12.0
		c.custom_minimum_size = Vector2(147, 104)
		c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		select_border(c, i == owner)
		var mi := image(Game.mole_texture(int(m["look"])))
		mi.position = Vector2(33, 2)
		mi.size = Vector2(80, 70)
		c.add_child(mi)
		var cur := s.pickaxe(int(m["pick_uid"]))
		var note := "装備中" if i == owner else ("%s +%d と入れ替え" % [Game.repo.pickaxes[cur["id"]]["name"].substr(0, 1), int(cur["upgrade"])] if not cur.is_empty() else "装備なし")
		var nl := UIKit.label(note, 10, UIKit.GREEN if i == owner else UIKit.GOLD, 700)
		nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nl.position = Vector2(0, 70)
		nl.size = Vector2(147, 14)
		c.add_child(nl)
		var nn := UIKit.label(Game.mole_name(int(m["look"])), 12, UIKit.CREAM, 900)
		nn.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nn.position = Vector2(0, 84)
		nn.size = Vector2(147, 16)
		c.add_child(nn)
		var idx := i
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and idx != owner:
				Game.equip(idx, uid)
				Toast.show_text("%s に装備しました" % Game.mole_name(int(s.moles[idx]["look"])), UIKit.GOLD))
		g.add_child(c)
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.add_child(g)
	detail.add_child(sc)
	var hint := UIKit.label("他のモグラが装備中のツルハシを選ぶと、2体の装備を入れ替えます。", 11, UIKit.MUTED, 700)
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.custom_minimum_size = Vector2(300, 0)
	detail.add_child(hint)


func _stack_detail(id: String) -> void:
	var ore := Game.repo.ores.has(id)
	var n := Game.state.ore(id) if ore else Game.state.mat(id)
	var box := GradBox.new()
	box.top_color = Color("#3a2b1d")
	box.bottom_color = Color("#120c07")
	box.border_width = 0.0
	box.radius = 12.0
	box.custom_minimum_size = Vector2(0, 150)
	var spot := GlowSpot.new()
	spot.color = Color(1.0, 0.85, 0.6, 0.35)
	spot.position = Vector2(50, 10)
	spot.size = Vector2(200, 130)
	box.add_child(spot)
	var it := image(Game.item_texture(id))
	it.position = Vector2(86, 10)
	it.size = Vector2(130, 130)
	box.add_child(it)
	detail.add_child(box)
	var nm := HBoxContainer.new()
	nm.add_theme_constant_override("separation", 8)
	nm.add_child(UIKit.label(Game.item_name(id), 20, UIKit.CREAM, 900))
	var cnt := UIKit.label("×%s" % UIKit.fmt(n), 15, UIKit.GOLD, 900)
	cnt.size_flags_vertical = Control.SIZE_SHRINK_END
	nm.add_child(cnt)
	detail.add_child(nm)
	for r: Array in _info(id, ore):
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 0)
		v.add_child(UIKit.label(r[0], 10, UIKit.MUTED, 800))
		var val := UIKit.label(r[1], 12, UIKit.CREAM, 900)
		val.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		val.custom_minimum_size = Vector2(280, 0)
		v.add_child(val)
		var st := UIKit.pill(Color(1, 1, 1, 0.06), 10)
		st.content_margin_left = 10
		st.content_margin_top = 6
		st.content_margin_bottom = 6
		detail.add_child(UIKit.panel(v, st))


func _info(id: String, ore: bool) -> Array:
	var r := Game.repo
	if ore:
		var mines: Array[String] = []
		for mid: String in r.mines:
			if (r.mines[mid]["ore_ids"] as Array).has(id):
				mines.append(String(r.mines[mid]["name"]))
		var uses: Array[String] = []
		for g: Dictionary in r.golem_list:
			if (g["cost"] as Dictionary).has(id):
				uses.append("%s ×%d" % [g["name"], int(g["cost"][id])])
		return [["掘れる場所（等級%d以上のツルハシ）" % int(r.ores[id]["required_tier"]), "・".join(mines)], ["使い道", "／".join(uses) + " の生成" if not uses.is_empty() else "—"]]
	var idx := int(id.substr(1))
	if id.begins_with("F"):
		return [["手に入る場所", "S%d %s のクリア報酬" % [idx, r.stage_list[idx - 1]["name"]]], ["使い道", "ツルハシの製作・強化"]]
	if id.begins_with("R"):
		return [["手に入る場所", "S%d %s のクリア報酬" % [idx, r.stage_list[idx - 1]["name"]]], ["使い道", "モグラの転生"]]
	return [["手に入る場所", "S%d %s のクリア報酬" % [ceili(idx / 5.0), r.stage_list[ceili(idx / 5.0) - 1]["name"]]], ["使い道", "%s の育成（各ゴーレム専用）" % r.golems["G%02d" % idx]["name"]]]
