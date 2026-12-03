extends MenuScreen
## ショップ（docs/design/Shop.dc.html / ShopMole.dc.html）。左に店主と店内、中央に品物、右に詳細と購入。

var tab_row: HBoxContainer
var npc_panel: GradBox
var npc_img: TextureRect
var bubble: Label
var grid: GridContainer
var detail: VBoxContainer
var _tab := 0
var _sel := "P02"


func title() -> String:
	return "ショップ"


func header_extra(row: HBoxContainer) -> void:
	tab_row = HBoxContainer.new()
	tab_row.add_theme_constant_override("separation", 4)
	tab_row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(tab_row)
	row.move_child(tab_row, 1)
	row.add_child(GoldChip.new())


func build_body(b: Control) -> void:
	npc_panel = GradBox.new()
	npc_panel.top_color = UIKit.DARK
	npc_panel.bottom_color = UIKit.DARK
	npc_panel.border_width = 0.0
	npc_panel.radius = 14.0
	npc_panel.clip_contents = true
	npc_panel.position = Vector2.ZERO
	npc_panel.size = Vector2(250, b.size.y)
	b.add_child(npc_panel)
	var room := image(UIKit.tex("res://assets/images/bg/room/shop.png"), true)
	room.position = Vector2.ZERO
	room.size = npc_panel.size
	npc_panel.add_child(room)
	var fade := GradBox.new()
	fade.top_color = Color(0.04, 0.03, 0.02, 0.0)
	fade.bottom_color = Color(0.04, 0.03, 0.02, 0.85)
	fade.border_width = 0.0
	fade.radius = 0.0
	fade.position = Vector2(0, b.size.y * 0.5)
	fade.size = Vector2(250, b.size.y * 0.5)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	npc_panel.add_child(fade)
	npc_img = image(UIKit.tex("res://assets/images/npc/shop_base.png"))
	npc_img.position = Vector2(0, b.size.y - 34 - 250)
	npc_img.size = Vector2(250, 250)
	npc_panel.add_child(npc_img)
	bubble = UIKit.label("", 13, Color("#3a2405"), 800)
	bubble.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	bubble.custom_minimum_size = Vector2(202, 0)
	var bs := UIKit.pill(UIKit.CREAM, 12)
	bs.content_margin_left = 12
	bs.content_margin_right = 12
	bs.content_margin_top = 10
	bs.content_margin_bottom = 10
	bs.shadow_color = Color(0, 0, 0, 0.4)
	bs.shadow_offset = Vector2(0, 3)
	var bp := UIKit.panel(bubble, bs)
	bp.position = Vector2(12, 12)
	npc_panel.add_child(bp)
	var plate := GradBox.new()
	plate.top_color = Color("#ffe7a3")
	plate.bottom_color = Color("#d9a843")
	plate.border_color = Color("#7d5c25")
	plate.radius = 8.0
	plate.position = Vector2(55, b.size.y - 32)
	plate.size = Vector2(140, 24)
	var pl := UIKit.label("道具屋 ポポじい", 13, Color("#3a2405"), 900)
	pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pl.set_anchors_preset(Control.PRESET_FULL_RECT)
	plate.add_child(pl)
	npc_panel.add_child(plate)
	var mid := well(Rect2(262, 0, b.size.x - 262 - 302, b.size.y))
	b.add_child(mid)
	grid = GridContainer.new()
	grid.position = Vector2(12, 12)
	grid.size = mid.size - Vector2(24, 24)
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	mid.add_child(grid)
	var rw := well(Rect2(b.size.x - 290, 0, 290, b.size.y))
	b.add_child(rw)
	detail = VBoxContainer.new()
	detail.position = Vector2(14, 14)
	detail.size = Vector2(262, rw.size.y - 28)
	rw.clip_contents = true
	detail.add_theme_constant_override("separation", 8)
	rw.add_child(detail)
	_refresh()
	Game.state_changed.connect(_refresh)


func _refresh() -> void:
	for c in tab_row.get_children():
		c.queue_free()
	for i in 2:
		var t := chip(["ツルハシ", "モグラ"][i], i == _tab)
		t.custom_minimum_size = Vector2(0, 34)
		var k := i
		t.pressed.connect(func() -> void:
			_tab = k
			_sel = "P02" if k == 0 else ""
			_refresh())
		tab_row.add_child(t)
	for c in grid.get_children():
		c.queue_free()
	for c in detail.get_children():
		c.queue_free()
	if _tab == 0:
		_picks()
	else:
		_moles()


# ---------------- ツルハシ ----------------

func _picks() -> void:
	grid.columns = 3
	var ids := ["P01", "P02", "P03", "P04", "P05", "SP02"]
	var gh := (grid.size.y - 10) / 2.0
	for id: String in ids:
		var pm: Dictionary = Game.repo.pickaxes[id]
		var sold: bool = pm["shop_price"] != null
		var c := GradBox.new()
		c.top_color = Color("#4a3826") if sold else Color("#2f2418")
		c.bottom_color = Color("#2b2016") if sold else Color("#1a130c")
		c.radius = 12.0
		c.custom_minimum_size = Vector2(0, gh)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		select_border(c, id == _sel)
		var spot := GlowSpot.new()
		spot.color = Color(1.0, 0.9, 0.64, 0.35)
		spot.size = Vector2(120, 46)
		c.add_child(spot)
		var img := image(Game.pickaxe_texture(id))
		img.size = Vector2(104, 104)
		img.pivot_offset = Vector2(52, 52)
		img.rotation = deg_to_rad(-12)
		img.modulate = Color.WHITE if sold else Color(0.55, 0.5, 0.45)
		c.add_child(img)
		var pips := Pips.new(int(pm["tier"]), 4)
		pips.position = Vector2(8, 8)
		c.add_child(pips)
		var owned := _count(id)
		if owned > 0:
			var tag := UIKit.label("所持 %d" % owned, 11, Color.WHITE, 900)
			var ts := UIKit.pill(Color("#4f9a3b"), 8)
			ts.corner_radius_top_right = 0
			ts.corner_radius_bottom_right = 0
			ts.content_margin_left = 10
			ts.content_margin_right = 10
			ts.content_margin_top = 1
			ts.content_margin_bottom = 1
			var tp := UIKit.panel(tag, ts)
			c.add_child(tp)
			c.resized.connect(func() -> void: tp.position = Vector2(c.size.x - tp.size.x, 8))
		var nm := UIKit.label(String(pm["name"]), 15, UIKit.CREAM, 900)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(nm)
		var sub_t := "速度 ×%.1f" % float(pm["speed_multiplier"])
		if float(pm["probability_bonus"]) > 0.0:
			sub_t += " ｜ 補正 +%d" % int(round(float(pm["probability_bonus"]) * 100.0))
		if not sold:
			sub_t = "製作所で鍛える" if pm["recipe"] != null else "戦闘のドロップ品"
		var sub := UIKit.label(sub_t, 11, UIKit.MUTED, 800)
		sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(sub)
		var price_style := UIKit.BTN_GOLD if sold and Game.state.gold >= int(pm["shop_price"]) else \
			({"top": Color("#2b2016"), "bottom": Color("#2b2016"), "border": Color("#5a4430"), "color": UIKit.RED if sold else UIKit.MUTED})
		var btn := GameButton.make(UIKit.fmt(int(pm["shop_price"])) if sold else ("製作所へ" if pm["recipe"] != null else "ドロップ限定"),
			price_style.merged({"radius": 10.0, "font_size": 15, "weight": 900}), UIKit.tex("res://assets/images/ui/coin.png") if sold else null, 22.0)
		var pid := id
		btn.pressed.connect(func() -> void:
			if not sold:
				if pm["recipe"] != null:
					MenuHost.open("forge")
				return
			_buy(pid))
		c.add_child(btn)
		c.resized.connect(func() -> void:
			spot.position = Vector2((c.size.x - 120) * 0.5, 34)
			img.position = Vector2((c.size.x - 104) * 0.5, 6)
			nm.position = Vector2(0, c.size.y - 104)
			nm.size = Vector2(c.size.x, 20)
			sub.position = Vector2(0, c.size.y - 82)
			sub.size = Vector2(c.size.x, 16)
			btn.position = Vector2(10, c.size.y - 48)
			btn.size = Vector2(c.size.x - 20, 38))
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel = pid
				_refresh())
		grid.add_child(c)
	_pick_detail(_sel)
	_say_pick(_sel)


func _count(id: String) -> int:
	var n := 0
	for p: Dictionary in Game.state.pickaxes:
		if p["id"] == id:
			n += 1
	return n


func _buy(id: String) -> void:
	var err := Game.buy_pickaxe(id)
	if err != "":
		Toast.show_text(err, UIKit.RED)
		bubble.text = "おや、ゴールドが足りんようじゃな。また来ておくれ。"
		return
	npc_img.texture = UIKit.tex("res://assets/images/npc/shop_happy.png")
	Toast.show_text("%s を買いました！「アイテム」から装備できます" % Game.repo.pickaxes[id]["name"], UIKit.GOLD)
	get_tree().create_timer(1.5).timeout.connect(func() -> void:
		if is_instance_valid(npc_img):
			npc_img.texture = UIKit.tex("res://assets/images/npc/shop_base.png"))


func _say_pick(id: String) -> void:
	var pm: Dictionary = Game.repo.pickaxes[id]
	var tier := int(pm["tier"])
	var ores: Array[String] = []
	for oid: String in Game.repo.ores:
		if int(Game.repo.ores[oid]["required_tier"]) == tier:
			ores.append(String(Game.repo.ores[oid]["name"]))
	if pm["shop_price"] == null:
		bubble.text = "それはうちでは売っとらん。%s" % ("ガンテツの製作所で打ってもらうとええ。" if pm["recipe"] != null else "戦いの中で見つかるらしいぞい。")
	else:
		bubble.text = "いらっしゃい！ %sなら%sまで掘れるようになるぞい。" % [pm["name"], "・".join(ores)]


func _pick_detail(id: String) -> void:
	var pm: Dictionary = Game.repo.pickaxes[id]
	var box := GradBox.new()
	box.top_color = Color("#4a3524")
	box.bottom_color = UIKit.DARK
	box.border_width = 0.0
	box.radius = 12.0
	box.custom_minimum_size = Vector2(0, 150)
	box.clip_contents = true
	var rays := Rays.new()
	rays.size = Vector2(262, 150)
	box.add_child(rays)
	var img := image(Game.pickaxe_texture(id))
	img.size = Vector2(134, 134)
	img.position = Vector2(64, 8)
	img.pivot_offset = Vector2(67, 67)
	img.rotation = deg_to_rad(-12)
	box.add_child(img)
	detail.add_child(box)
	var nm := HBoxContainer.new()
	nm.add_theme_constant_override("separation", 8)
	nm.add_child(UIKit.label(String(pm["name"]), 20, UIKit.CREAM, 900))
	var tl := UIKit.label("等級%d" % int(pm["tier"]), 12, Color("#e2bb62"), 800)
	tl.size_flags_vertical = Control.SIZE_SHRINK_END
	nm.add_child(tl)
	detail.add_child(nm)
	var cur: Dictionary = Game.repo.pickaxes["P01"]
	for r: Array in [["採掘速度", "×%.1f" % float(cur["speed_multiplier"]), "×%.1f" % float(pm["speed_multiplier"])],
			["確率補正", "+%d" % int(round(float(cur["probability_bonus"]) * 100)), "+%d" % int(round(float(pm["probability_bonus"]) * 100))]]:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		var k := UIKit.label(r[0], 13, UIKit.MUTED, 800)
		k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(k)
		row.add_child(UIKit.label(r[1], 13, UIKit.MUTED, 800))
		row.add_child(UIKit.label("→", 13, UIKit.GREEN, 900))
		row.add_child(UIKit.label(r[2], 15, UIKit.GREEN, 900))
		var st := UIKit.pill(Color(1, 1, 1, 0.05), 8)
		st.content_margin_left = 10
		st.content_margin_right = 10
		st.content_margin_top = 5
		st.content_margin_bottom = 5
		detail.add_child(UIKit.panel(row, st))
	detail.add_child(UIKit.label("新しく掘れる鉱石", 12, Color("#e2bb62"), 900))
	var ores := HBoxContainer.new()
	ores.add_theme_constant_override("separation", 6)
	for oid: String in Game.repo.ores:
		if int(Game.repo.ores[oid]["required_tier"]) == int(pm["tier"]) and pm.get("ore_whitelist") == null:
			var v := VBoxContainer.new()
			v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			v.alignment = BoxContainer.ALIGNMENT_CENTER
			var oi := image(Game.ore_texture(oid))
			oi.custom_minimum_size = Vector2(44, 44)
			v.add_child(oi)
			var ol := UIKit.label(String(Game.repo.ores[oid]["name"]), 11, UIKit.CREAM, 800)
			ol.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			v.add_child(ol)
			var st2 := UIKit.pill(Color(1, 1, 1, 0.05), 10)
			st2.content_margin_left = 4
			st2.content_margin_right = 4
			var vp := UIKit.panel(v, st2)
			vp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ores.add_child(vp)
	detail.add_child(ores)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	detail.add_child(sp)
	if pm["shop_price"] != null:
		var note := UIKit.label("買ったツルハシは「アイテム」からモグラに装備できます", 11, UIKit.MUTED, 700)
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		note.custom_minimum_size = Vector2(250, 0)
		detail.add_child(note)
		var buy := GameButton.make("購入　%s" % UIKit.fmt(int(pm["shop_price"])), UIKit.BTN_GREEN.merged({"radius": 14.0, "font_size": 20, "weight": 900, "lip": 5.0, "shadow": Color("#24451b")}), UIKit.tex("res://assets/images/ui/coin.png"), 26.0)
		buy.custom_minimum_size = Vector2(0, 54)
		buy.glow_color = Color(0.56, 0.88, 0.48, 0.4)
		buy.pressed.connect(func() -> void: _buy(id))
		detail.add_child(buy)


# ---------------- モグラ ----------------

func _moles() -> void:
	grid.columns = 4
	var s := Game.state
	var next := s.moles.size()
	var gh := (grid.size.y - 10) / 2.0
	for i in Rules.MAX_MOLES:
		var owned := i < s.moles.size()
		var is_next := i == next
		var c := GradBox.new()
		c.top_color = Color("#4a3826") if owned else Color("#2a2016")
		c.bottom_color = Color("#2b2016") if owned else Color("#140e09")
		c.radius = 12.0
		c.custom_minimum_size = Vector2(0, gh)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.clip_contents = true
		select_border(c, is_next)
		var img := image(Game.mole_texture(i))
		img.size = Vector2(128, 128)
		if not owned:
			img.modulate = Color(0.12, 0.1, 0.08) if is_next else Color(0, 0, 0, 0.55)
		c.add_child(img)
		var no := UIKit.outlined(UIKit.label(str(i + 1), 18, Color(1, 1, 1, 0.85), 900), Color.BLACK, 4)
		no.position = Vector2(8, 4)
		c.add_child(no)
		if not owned and not is_next:
			var lock := LockIcon.new(30.0)
			c.add_child(lock)
			c.resized.connect(func() -> void: lock.position = Vector2((c.size.x - 30) * 0.5, 58))
		var slot: Dictionary = Game.repo.mole_slots[i]
		var nm := UIKit.label(Game.mole_name(i), 14, UIKit.CREAM, 900)
		var sub := UIKit.label("はじめの仲間" if i == 0 else ("購入済み ｜ %sG" % UIKit.fmt(int(slot["price"])) if owned else "%s ｜ %sG" % [_gate(slot), UIKit.fmt(int(slot["price"]))]), 10, UIKit.GREEN if owned else (UIKit.GOLD if is_next else Color("#8c7b5e")), 800)
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 0)
		v.add_child(nm)
		v.add_child(sub)
		c.add_child(v)
		c.resized.connect(func() -> void:
			img.position = Vector2((c.size.x - 128) * 0.5, 14)
			v.position = Vector2(8, c.size.y - 42))
		grid.add_child(c)
	if next < Rules.MAX_MOLES:
		_mole_detail(next)
	else:
		bubble.text = "8匹そろったのう。立派な採掘団じゃ！"


static func _gate(slot: Dictionary) -> String:
	var rb := int(slot["req_rebirth"])
	return ("転生%d回・Lv.%d" % [rb, int(slot["req_level"])]) if rb > 0 else "Lv.%d" % int(slot["req_level"])


func _mole_detail(i: int) -> void:
	var s := Game.state
	var slot: Dictionary = Game.repo.mole_slots[i]
	var box := GradBox.new()
	box.top_color = Color("#4a3524")
	box.bottom_color = UIKit.DARK
	box.border_width = 0.0
	box.radius = 12.0
	box.custom_minimum_size = Vector2(0, 170)
	var img := image(Game.mole_texture(i))
	img.position = Vector2(46, 2)
	img.size = Vector2(170, 166)
	var met := Game.eco.mole_requirement_met(s, slot)
	img.modulate = Color.WHITE if met else Color(0.15, 0.12, 0.1)
	box.add_child(img)
	var tag := UIKit.label("%d体目" % (i + 1), 11, Color("#3a2405"), 900)
	var ts := UIKit.pill(Color("#ffd45c"), 8)
	ts.content_margin_left = 10
	ts.content_margin_right = 10
	ts.content_margin_top = 1
	ts.content_margin_bottom = 1
	var tp := UIKit.panel(tag, ts)
	tp.position = Vector2(8, 8)
	box.add_child(tp)
	detail.add_child(box)
	detail.add_child(UIKit.label(Game.mole_name(i), 20, UIKit.CREAM, 900))
	detail.add_child(UIKit.label("仲間になる条件", 12, Color("#e2bb62"), 900))
	var b := s.best_mole()
	var rb := int(slot["req_rebirth"])
	var conds: Array = []
	if rb > 0:
		conds.append(["転生 %d回" % rb, "%d / %d" % [int(b["rebirth"]), rb], minf(float(b["rebirth"]) / rb, 1.0), int(b["rebirth"]) >= rb])
	conds.append(["Lv.%d" % int(slot["req_level"]), "%s Lv.%d" % [Game.mole_name(int(b["look"])), int(b["level"])], minf(float(b["level"]) / maxf(1.0, float(slot["req_level"])), 1.0), met])
	for cnd: Array in conds:
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 4)
		var row := HBoxContainer.new()
		row.add_child(UIKit.label(("✓ " if cnd[3] else "・ ") + String(cnd[0]), 12, UIKit.GREEN if cnd[3] else UIKit.CREAM, 800))
		var spc := Control.new()
		spc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(spc)
		row.add_child(UIKit.label(cnd[1], 12, UIKit.GREEN if cnd[3] else UIKit.GOLD, 900))
		v.add_child(row)
		v.add_child(UIKit.bar(240, 6, cnd[2], Color("#a8f08a") if cnd[3] else Color("#ffe08a"), Color("#4f9a3b") if cnd[3] else Color("#e0a23a")))
		var st := UIKit.pill(Color(1, 1, 1, 0.05), 8)
		st.content_margin_left = 10
		st.content_margin_right = 10
		st.content_margin_top = 6
		st.content_margin_bottom = 6
		detail.add_child(UIKit.panel(v, st))
	detail.add_child(UIKit.label("いずれか1体のモグラが達成すればOK", 11, UIKit.MUTED, 700))
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	detail.add_child(sp)
	var price := int(slot["price"])
	var ok := met and s.gold >= price
	var style := UIKit.BTN_GREEN if ok else {"top": Color("#2b2016"), "bottom": Color("#2b2016"), "border": Color("#5a4430"), "color": Color("#8c7b5e")}
	var btn := GameButton.make(("仲間にする　%s" if met else "条件未達成　%s") % UIKit.fmt(price), style.merged({"radius": 14.0, "font_size": 17, "weight": 900, "lip": 5.0}), UIKit.tex("res://assets/images/ui/coin.png"), 24.0)
	btn.custom_minimum_size = Vector2(0, 54)
	btn.pressed.connect(func() -> void:
		var err := Game.buy_mole()
		if err != "":
			Toast.show_text(err, UIKit.RED)
		else:
			Toast.show_text("%s が仲間になりました！" % Game.mole_name(i), UIKit.GOLD))
	detail.add_child(btn)
	detail.clip_contents = true
	bubble.text = "腕のいい掘り手が育つと、新しい仲間が訪ねてくるんじゃ。%sはもうすぐかのう。" % Game.mole_name(i) if not met \
		else "%sが仲間になりたそうにしておるぞい！" % Game.mole_name(i)
	npc_img.texture = UIKit.tex("res://assets/images/npc/shop_talk.png")
