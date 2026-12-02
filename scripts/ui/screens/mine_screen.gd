extends MenuScreen
## 採掘所（docs/design/Mine.dc.html）。カードのタップで選択、選択中は枠の色で示す（ボタンは置かない）。

var cards: Dictionary = {}   # mine id -> GradBox
var detail: Control
var _shown := ""


func title() -> String:
	return "採掘所"


func subtitle() -> String:
	return "カードをタップして採掘所を切り替え"


func build_body(b: Control) -> void:
	var left := well(Rect2(0, 0, b.size.x - 330 - 12, b.size.y))
	b.add_child(left)
	var grid := GridContainer.new()
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.position = Vector2(10, 10)
	grid.size = Vector2(left.size.x - 20, left.size.y - 20)
	left.add_child(grid)
	var ids: Array = Game.repo.mines.keys()
	ids.sort()
	for mid: String in ids:
		var c := _card(mid)
		cards[mid] = c
		grid.add_child(c)
	var right := well(Rect2(b.size.x - 330, 0, 330, b.size.y))
	b.add_child(right)
	detail = VBoxContainer.new()
	detail.position = Vector2(14, 14)
	detail.size = Vector2(302, right.size.y - 28)
	detail.add_theme_constant_override("separation", 10)
	right.add_child(detail)
	_refresh()
	Game.state_changed.connect(_refresh)


func _unlocked(mid: String) -> bool:
	return int(Game.repo.mines[mid].get("unlock_stage", 0)) <= Game.state.cleared


func _card(mid: String) -> GradBox:
	var m: Dictionary = Game.repo.mines[mid]
	var c := GradBox.new()
	c.top_color = Color("#2b2016")
	c.bottom_color = Color("#2b2016")
	c.radius = 12.0
	c.custom_minimum_size = Vector2(0, 118)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.clip_contents = true
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var img := image(UIKit.tex("res://assets/images/bg/mine/%s.png" % mid), true)
	img.position = Vector2(2, 2)
	img.name = "Img"
	c.add_child(img)
	var foot := GradBox.new()
	foot.top_color = Color("#3a2b1d")
	foot.bottom_color = Color("#241a12")
	foot.border_width = 0.0
	foot.radius = 0.0
	foot.name = "Foot"
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(foot)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 0)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.add_child(v)
	var n := UIKit.label(String(m["name"]), 12, UIKit.CREAM, 900)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)
	var sub := UIKit.label("", 10, UIKit.MUTED, 700)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.name = "Sub"
	v.add_child(sub)
	foot.set_meta("sub", sub)
	var lock := LockIcon.new(30.0)
	lock.name = "Lock"
	c.add_child(lock)
	c.resized.connect(func() -> void:
		img.size = Vector2(c.size.x - 4, 80)
		foot.position = Vector2(2, c.size.y - 38)
		foot.size = Vector2(c.size.x - 4, 36)
		lock.position = Vector2((c.size.x - 30.0) * 0.5, 24)
		lock.size = Vector2(30, 35))
	c.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			_select(mid))
	c.mouse_entered.connect(func() -> void: _show(mid))
	c.mouse_exited.connect(func() -> void: _show(Game.state.mine_id))
	return c


func _select(mid: String) -> void:
	if not _unlocked(mid):
		Toast.show_text("S%d をクリアすると解放されます" % int(Game.repo.mines[mid]["unlock_stage"]), UIKit.RED)
		return
	var err := Game.set_mine(mid)
	if err != "":
		Toast.show_text(err, UIKit.RED)


func _refresh() -> void:
	for mid: String in cards:
		var c: GradBox = cards[mid]
		var open := _unlocked(mid)
		var cur := mid == Game.state.mine_id
		select_border(c, cur)
		var img: TextureRect = c.get_node("Img")
		img.modulate = Color.WHITE if open else Color(0.35, 0.33, 0.3)
		c.get_node("Lock").visible = not open
		var sub: Label = c.get_node("Foot").get_meta("sub")
		sub.text = "採掘中" if cur else ("解放済み" if open else "S%d クリアで解放" % int(Game.repo.mines[mid]["unlock_stage"]))
		sub.add_theme_color_override("font_color", UIKit.GREEN if cur else UIKit.MUTED)
	_show(Game.state.mine_id)


func _show(mid: String) -> void:
	if _shown == mid and detail.get_child_count() > 0:
		return
	_shown = mid
	for ch in detail.get_children():
		ch.queue_free()
	var s := Game.state
	var m: Dictionary = Game.repo.mines[mid]
	var prev := GradBox.new()
	prev.custom_minimum_size = Vector2(0, 180)
	prev.radius = 12.0
	prev.clip_contents = true
	select_border(prev, mid == s.mine_id)
	var pimg := image(UIKit.tex("res://assets/images/bg/mine/%s.png" % mid), true)
	pimg.position = Vector2(3, 3)
	pimg.size = Vector2(296, 174)
	prev.add_child(pimg)
	var diggers: Array = []
	for i in s.moles.size():
		if s.moles[i]["digging"]:
			diggers.append(i)
	var mrow := HBoxContainer.new()
	mrow.alignment = BoxContainer.ALIGNMENT_CENTER
	mrow.add_theme_constant_override("separation", 12)
	mrow.position = Vector2(0, 112)
	mrow.size = Vector2(302, 64)
	for i: int in diggers:
		var t := image(Game.mole_texture(int(s.moles[i]["look"])))
		t.custom_minimum_size = Vector2(58, 58)
		mrow.add_child(t)
	prev.add_child(mrow)
	detail.add_child(prev)
	var nm := HBoxContainer.new()
	nm.add_theme_constant_override("separation", 8)
	nm.add_child(UIKit.label(String(m["name"]), 19, UIKit.CREAM, 900))
	var status := "採掘中" if mid == s.mine_id else ("解放済み" if _unlocked(mid) else "未解放")
	var sl := UIKit.label(status, 12, UIKit.GREEN if mid == s.mine_id else UIKit.MUTED, 900)
	sl.size_flags_vertical = Control.SIZE_SHRINK_END
	nm.add_child(sl)
	detail.add_child(nm)
	detail.add_child(UIKit.label("産出鉱石と各モグラの確率", 13, Color("#e2bb62"), 900))
	for oid: String in m["ore_ids"]:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 4)
		var t: Texture2D = Game.ore_texture(oid)
		if t:
			var ti := image(t)
			ti.custom_minimum_size = Vector2(22, 22)
			row.add_child(ti)
		var on := UIKit.label(String(Game.repo.ores[oid]["name"]), 12, UIKit.CREAM, 800)
		on.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(on)
		for i: int in diggers:
			var mo: Dictionary = s.moles[i]
			var can := Game.mining.minable_ores(s, mo).has(oid) if mid == s.mine_id else _can_with_pick(mo, oid)
			var p := Game.mining.probability(s, mo, oid) if can else 0.0
			var pl := UIKit.label(("%d%%" % int(round(p * 100.0))) if can else "×", 12, UIKit.GREEN if can else UIKit.RED, 800)
			pl.custom_minimum_size = Vector2(40, 0)
			pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			row.add_child(pl)
		var st := UIKit.pill(Color(0, 0, 0, 0.5), 10)
		st.content_margin_left = 8
		st.content_margin_right = 8
		st.content_margin_top = 6
		st.content_margin_bottom = 6
		detail.add_child(UIKit.panel(row, st))
	var names := HBoxContainer.new()
	names.add_theme_constant_override("separation", 4)
	var spn := Control.new()
	spn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	names.add_child(spn)
	for i: int in diggers:
		var l := UIKit.label(Game.mole_name(int(s.moles[i]["look"])), 10, UIKit.MUTED, 700)
		l.custom_minimum_size = Vector2(40, 0)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		names.add_child(l)
	var ns := StyleBoxEmpty.new()
	ns.content_margin_left = 8
	ns.content_margin_right = 8
	detail.add_child(UIKit.panel(names, ns))
	detail.add_child(UIKit.label("× は今のツルハシでは掘れない鉱石（等級を上げると掘れます）", 10, UIKit.MUTED, 700))


func _can_with_pick(mo: Dictionary, oid: String) -> bool:
	var pk: Dictionary = Game.repo.pickaxes[Game.state.pickaxe(int(mo["pick_uid"]))["id"]]
	return Rules.can_mine(pk, Game.repo.ores[oid])
