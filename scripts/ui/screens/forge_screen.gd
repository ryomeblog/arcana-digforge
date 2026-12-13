extends MenuScreen
## 製作所（docs/design/Forge.dc.html / ForgeUp.dc.html / Fusion.dc.html）。タブ：製作・強化・合成。
## 製作：鍛冶師ガンテツと炉。左にレシピ、右の金床に完成品と必要素材。強化：所持ツルハシを選び +k→+k+1。
## 合成：賢者ルーナと魔法陣。左にレシピ（レア度で絞り込み）、中央に素材2体と結果。

var tab := 0
var tab_row: HBoxContainer
var _sel_recipe := "P05"
var _sel_uid := -1
var _sel_fuse := 0
var _rar := "すべて"
var _fusion_room: Control


func title() -> String:
	return "製作所"


func header_extra(row: HBoxContainer) -> void:
	tab_row = HBoxContainer.new()
	tab_row.add_theme_constant_override("separation", 4)
	tab_row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(tab_row)
	row.move_child(tab_row, 1)
	row.add_child(GoldChip.new())


func build_body(_b: Control) -> void:
	_refresh()
	Game.state_changed.connect(_refresh)


func _refresh() -> void:
	for c in tab_row.get_children():
		c.queue_free()
	for i in 3:
		var t := chip(["製作", "強化", "合成"][i], i == tab)
		t.custom_minimum_size = Vector2(0, 34)
		var k := i
		t.pressed.connect(func() -> void:
			tab = k
			_refresh())
		tab_row.add_child(t)
	for c in body.get_children():
		c.queue_free()
	match tab:
		0: _craft()
		1: _upgrade()
		2: _fusion()


func _room(path: String, rect: Rect2) -> GradBox:
	var p := GradBox.new()
	p.top_color = UIKit.DARK
	p.bottom_color = UIKit.DARK
	p.border_width = 0.0
	p.radius = 14.0
	p.clip_contents = true
	p.position = rect.position
	p.size = rect.size
	var bg := image(UIKit.tex(path), true)
	bg.size = rect.size
	p.add_child(bg)
	body.add_child(p)
	return p


func _bubble(text: String, width: float) -> PanelContainer:
	var l := UIKit.label(text, 13, Color("#3a2405"), 800)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(width, 0)
	var st := UIKit.pill(UIKit.CREAM, 12)
	st.content_margin_left = 12
	st.content_margin_right = 12
	st.content_margin_top = 8
	st.content_margin_bottom = 8
	st.shadow_color = Color(0, 0, 0, 0.4)
	st.shadow_offset = Vector2(0, 3)
	return UIKit.panel(l, st)


func _plate(text: String) -> GradBox:
	var plate := GradBox.new()
	plate.top_color = Color("#ffe7a3")
	plate.bottom_color = Color("#d9a843")
	plate.border_color = Color("#7d5c25")
	plate.radius = 8.0
	var l := UIKit.label(text, 13, Color("#3a2405"), 900)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.set_anchors_preset(Control.PRESET_FULL_RECT)
	plate.add_child(l)
	plate.size = Vector2(l.get_minimum_size().x + 32, 24)
	return plate


func _mat_box(icon: Texture2D, name: String, have: int, need: int) -> Control:
	var ok := have >= need
	var box := GradBox.new()
	box.top_color = Color(0.04, 0.03, 0.02, 0.85)
	box.bottom_color = Color(0.04, 0.03, 0.02, 0.85)
	box.border_color = Color("#4f9a3b") if ok else Color("#a8453a")
	box.radius = 12.0
	box.custom_minimum_size = Vector2(178, 60)
	var row := HBoxContainer.new()
	row.position = Vector2(8, 6)
	row.size = Vector2(162, 48)
	row.add_theme_constant_override("separation", 8)
	box.add_child(row)
	var ic := image(icon)
	ic.custom_minimum_size = Vector2(46, 46)
	row.add_child(ic)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var nl := UIKit.label(name, 11, UIKit.MUTED, 800)
	nl.clip_text = true
	nl.custom_minimum_size = Vector2(104, 0)
	v.add_child(nl)
	var h := HBoxContainer.new()
	h.add_child(UIKit.label(UIKit.fmt(have), 15, UIKit.GREEN if ok else UIKit.RED, 900))
	h.add_child(UIKit.label(" / %s" % UIKit.fmt(need), 15, UIKit.CREAM, 900))
	v.add_child(h)
	row.add_child(v)
	return box


# ---------------- 製作 ----------------

func _craft_ids() -> Array:
	var ids: Array = []
	for pid: String in Game.repo.pickaxes:
		if not Game.eco.recipe(pid).is_empty():
			ids.append(pid)
	ids.sort_custom(func(a: String, b: String) -> bool:
		return (a.begins_with("P") and not b.begins_with("P")) or (a.begins_with("P") == b.begins_with("P") and a < b))
	return ids


func _craft() -> void:
	var s := Game.state
	var left := well(Rect2(0, 0, 300, body.size.y))
	body.add_child(left)
	var list := VBoxContainer.new()
	list.position = Vector2(10, 10)
	list.size = Vector2(280, body.size.y - 20)
	list.add_theme_constant_override("separation", 6)
	left.add_child(list)
	list.add_child(UIKit.label("レシピ", 12, Color("#e2bb62"), 900))
	for pid: String in _craft_ids():
		var r := Game.eco.recipe(pid)
		var pm: Dictionary = Game.repo.pickaxes[pid]
		var mats: Dictionary = r["materials"]
		var have_any := false
		var ready := s.gold >= int(r["gold"])
		var mat_txt: Array[String] = []
		for k: String in mats:
			have_any = have_any or s.mat(k) > 0
			ready = ready and s.mat(k) >= int(mats[k])
			mat_txt.append("%s %d/%d" % [Game.item_name(k).replace("の鍛造片", ""), s.mat(k), int(mats[k])])
		var row := GradBox.new()
		row.top_color = Color("#4a3826") if have_any else Color("#2a2016")
		row.bottom_color = Color("#2b2016") if have_any else Color("#140e09")
		row.radius = 12.0
		row.custom_minimum_size = Vector2(0, 62)
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		select_border(row, pid == _sel_recipe)
		var ic := image(Game.pickaxe_texture(pid))
		ic.position = Vector2(6, 6)
		ic.size = Vector2(50, 50)
		ic.modulate = Color.WHITE if have_any else Color(0, 0, 0, 0.6)
		row.add_child(ic)
		var v := VBoxContainer.new()
		v.position = Vector2(62, 8)
		v.size = Vector2(150, 46)
		v.add_theme_constant_override("separation", 0)
		v.add_child(UIKit.label(String(pm["name"]), 14, UIKit.CREAM, 900))
		var sub := UIKit.label(" ＋ ".join(mat_txt) + " ＋ %sG" % UIKit.fmt(int(r["gold"])), 10, UIKit.GREEN if ready else UIKit.MUTED, 800)
		sub.clip_text = true
		sub.custom_minimum_size = Vector2(150, 0)
		v.add_child(sub)
		row.add_child(v)
		if ready:
			var tag := UIKit.label("作れる", 10, Color.WHITE, 900)
			var ts := UIKit.pill(Color("#4f9a3b"), 9)
			ts.content_margin_left = 8
			ts.content_margin_right = 8
			ts.content_margin_top = 1
			ts.content_margin_bottom = 1
			var tp := UIKit.panel(tag, ts)
			tp.position = Vector2(214, 20)
			row.add_child(tp)
		elif not have_any:
			var lk := LockIcon.new(16.0)
			lk.position = Vector2(244, 22)
			row.add_child(lk)
		var id := pid
		row.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel_recipe = id
				_refresh())
		list.add_child(row)
	# 右：炉の部屋と金床
	var room := _room("res://assets/images/bg/room/forge.png", Rect2(312, 0, body.size.x - 312, body.size.y))
	var vign := GlowSpot.new()
	vign.color = Color(0, 0, 0, 0.0)
	room.add_child(vign)
	var npc := image(UIKit.tex("res://assets/images/npc/forge_base.png"))
	npc.position = Vector2(-30, room.size.y - 300)
	npc.size = Vector2(300, 300)
	room.add_child(npc)
	var pm2: Dictionary = Game.repo.pickaxes[_sel_recipe]
	var b := _bubble("%sか。素材がそろったら、いつでも打ってやるぞ！" % pm2["name"], 210)
	b.position = Vector2(16, 14)
	room.add_child(b)
	var pl := _plate("鍛冶師 ガンテツ")
	pl.position = Vector2(70, room.size.y - 34)
	room.add_child(pl)
	var cx := 290.0 + (room.size.x - 290.0) * 0.5
	var glow := GlowSpot.new()
	glow.color = Color(0.7, 0.5, 1.0, 0.45)
	glow.size = Vector2(260, 260)
	glow.position = Vector2(cx - 130, 0)
	room.add_child(glow)
	var rays := Rays.new()
	rays.color = Color(1.0, 0.85, 0.6, 0.12)
	rays.size = Vector2(300, 300)
	rays.position = Vector2(cx - 150, -20)
	room.add_child(rays)
	var res := image(Game.pickaxe_texture(_sel_recipe))
	res.size = Vector2(190, 190)
	res.pivot_offset = Vector2(95, 95)
	res.rotation = deg_to_rad(-14)
	res.position = Vector2(cx - 95, 20)
	room.add_child(res)
	var bob := res.create_tween().set_loops()
	bob.tween_property(res, "position:y", 12.0, 1.2).set_trans(Tween.TRANS_SINE)
	bob.tween_property(res, "position:y", 20.0, 1.2).set_trans(Tween.TRANS_SINE)
	var info := VBoxContainer.new()
	info.add_theme_constant_override("separation", 8)
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	var title_l := UIKit.label("%s　等級%d ｜ 速度 ×%.1f ｜ 補正 +%d" % [pm2["name"], int(pm2["tier"]), float(pm2["speed_multiplier"]), int(round(float(pm2["probability_bonus"]) * 100))], 15, UIKit.CREAM, 900)
	var ts2 := UIKit.pill(Color(0.04, 0.03, 0.02, 0.8), 12)
	var tp2 := UIKit.panel(title_l, ts2)
	tp2.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	info.add_child(tp2)
	var r2 := Game.eco.recipe(_sel_recipe)
	var mats_row := HBoxContainer.new()
	mats_row.alignment = BoxContainer.ALIGNMENT_CENTER
	mats_row.add_theme_constant_override("separation", 8)
	for k: String in r2["materials"]:
		mats_row.add_child(_mat_box(Game.material_texture(k), Game.item_name(k), Game.state.mat(k), int(r2["materials"][k])))
	mats_row.add_child(_mat_box(UIKit.tex("res://assets/images/ui/coin.png"), "ゴールド", Game.state.gold, int(r2["gold"])))
	info.add_child(mats_row)
	var ok := Game.state.gold >= int(r2["gold"])
	for k: String in r2["materials"]:
		ok = ok and Game.state.mat(k) >= int(r2["materials"][k])
	# 足りないときはショップと同じ暗いボタン（押すと不足の理由を出す）
	var style := {"top": Color("#ffc06a"), "bottom": Color("#e0702a"), "border": Color("#6e3a10"), "color": Color.WHITE, "shadow": Color("#6e3a10")} if ok \
		else {"top": Color("#2b2016"), "bottom": Color("#2b2016"), "border": Color("#5a4430"), "color": Color("#8c7b5e")}
	var btn := GameButton.make("鍛える" if ok else "素材が足りません", style.merged({"radius": 16.0, "font_size": 22 if ok else 18, "weight": 900, "lip": 6.0}), UIKit.tex("res://assets/images/ui/forge_anvil.png"), 34.0)
	btn.custom_minimum_size = Vector2(300, 58)
	btn.glow_color = Color(1.0, 0.6, 0.25, 0.5) if ok else Color(0, 0, 0, 0)
	btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var id2 := _sel_recipe
	btn.pressed.connect(func() -> void:
		var err := Game.craft(id2)
		if err != "":
			Toast.show_text(err, UIKit.RED)
			return
		Sfx.play("craft")
		Toast.show_text("%s が完成しました！" % Game.repo.pickaxes[id2]["name"], UIKit.GOLD))
	info.add_child(btn)
	info.position = Vector2(290, 215)
	info.size = Vector2(room.size.x - 300, room.size.y - 225)
	room.add_child(info)


# ---------------- 強化 ----------------

func _upgrade() -> void:
	var s := Game.state
	if _sel_uid < 0 or s.pickaxe(_sel_uid).is_empty():
		_sel_uid = int(s.pickaxes[0]["uid"])
	var left := well(Rect2(0, 0, body.size.x - 412, body.size.y))
	body.add_child(left)
	left.add_child(_at(UIKit.label("強化するツルハシを選ぶ", 12, Color("#e2bb62"), 900), Vector2(12, 10)))
	var sc := ScrollContainer.new()
	sc.position = Vector2(6, 32)
	sc.size = Vector2(left.size.x - 12, left.size.y - 38)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(sc)
	var pad := MarginContainer.new()
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for k in ["left", "top", "right", "bottom"]:
		pad.add_theme_constant_override("margin_" + k, 6)
	sc.add_child(pad)
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 10)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pad.add_child(g)
	for p: Dictionary in s.pickaxes:
		var uid := int(p["uid"])
		var c := GradBox.new()
		c.top_color = Color("#4a3826")
		c.bottom_color = Color("#2b2016")
		c.radius = 12.0
		c.custom_minimum_size = Vector2(0, 200)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		select_border(c, uid == _sel_uid)
		var up := UIKit.label("+%d" % int(p["upgrade"]), 13, UIKit.GOLD, 900)
		var us := UIKit.pill(Color(0, 0, 0, 0.6), 6)
		us.content_margin_left = 8
		us.content_margin_right = 8
		us.content_margin_top = 0
		us.content_margin_bottom = 0
		c.add_child(_at(UIKit.panel(up, us), Vector2(8, 8)))
		var ic := image(Game.pickaxe_texture(String(p["id"])))
		ic.size = Vector2(100, 100)
		ic.pivot_offset = Vector2(50, 50)
		ic.rotation = deg_to_rad(-12)
		c.add_child(ic)
		var nm := UIKit.label(String(Game.repo.pickaxes[p["id"]]["name"]), 13, UIKit.CREAM, 900)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(nm)
		var owner := s.pick_owner(uid)
		var who := UIKit.label(Game.mole_name(int(s.moles[owner]["look"])) if owner >= 0 else "未装備", 11, UIKit.GREEN if owner >= 0 else UIKit.MUTED, 800)
		who.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(who)
		c.resized.connect(func() -> void:
			ic.position = Vector2((c.size.x - 100) * 0.5, 22)
			nm.position = Vector2(0, c.size.y - 54)
			nm.size = Vector2(c.size.x, 18)
			who.position = Vector2(0, c.size.y - 32)
			who.size = Vector2(c.size.x, 16))
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel_uid = uid
				_refresh())
		g.add_child(c)
	# 右：強化の詳細
	var room := _room("res://assets/images/bg/room/forge.png", Rect2(body.size.x - 400, 0, 400, body.size.y))
	var shade := GradBox.new()
	shade.top_color = Color(0.04, 0.03, 0.02, 0.35)
	shade.bottom_color = Color(0.04, 0.03, 0.02, 0.9)
	shade.border_width = 0.0
	shade.radius = 0.0
	shade.size = room.size
	room.add_child(shade)
	var p2 := s.pickaxe(_sel_uid)
	var pm: Dictionary = Game.repo.pickaxes[p2["id"]]
	var glow := GlowSpot.new()
	glow.color = Color(1.0, 0.65, 0.3, 0.55)
	glow.size = Vector2(220, 220)
	glow.position = Vector2(90, 0)
	room.add_child(glow)
	var ic2 := image(Game.pickaxe_texture(String(p2["id"])))
	ic2.size = Vector2(180, 180)
	ic2.pivot_offset = Vector2(90, 90)
	ic2.rotation = deg_to_rad(-14)
	ic2.position = Vector2(110, 10)
	room.add_child(ic2)
	var npc := image(UIKit.tex("res://assets/images/npc/forge_happy.png"))
	npc.position = Vector2(260, 30)
	npc.size = Vector2(170, 170)
	room.add_child(npc)
	var v := VBoxContainer.new()
	v.position = Vector2(16, 200)
	v.size = Vector2(368, room.size.y - 216)
	v.add_theme_constant_override("separation", 8)
	room.add_child(v)
	var k := int(p2["upgrade"])
	var head := HBoxContainer.new()
	head.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_theme_constant_override("separation", 12)
	head.add_child(UIKit.label(String(pm["name"]), 18, UIKit.CREAM, 900))
	head.add_child(UIKit.label("+%d" % k, 26, UIKit.MUTED, 900))
	head.add_child(UIKit.label("→", 22, UIKit.GOLD, 900))
	head.add_child(UIKit.outlined(UIKit.label("+%d" % (k + 1), 34, UIKit.GOLD, 900), Color("#6e4a10"), 6))
	v.add_child(head)
	var sp_a := Rules.mining_speed(1, 0, float(pm["speed_multiplier"]), k) / Rules.BASE_SPEED
	var sp_b := Rules.mining_speed(1, 0, float(pm["speed_multiplier"]), k + 1) / Rules.BASE_SPEED
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var kl := UIKit.label("採掘速度", 13, UIKit.MUTED, 800)
	kl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(kl)
	row.add_child(UIKit.label("×%.2f" % sp_a, 13, UIKit.MUTED, 800))
	row.add_child(UIKit.label("→", 13, UIKit.GREEN, 900))
	row.add_child(UIKit.label("×%.2f" % sp_b, 15, UIKit.GREEN, 900))
	var rs := UIKit.pill(Color(1, 1, 1, 0.06), 8)
	rs.content_margin_left = 12
	rs.content_margin_right = 12
	rs.content_margin_top = 6
	rs.content_margin_bottom = 6
	v.add_child(UIKit.panel(row, rs))
	var cap := VBoxContainer.new()
	var ch := HBoxContainer.new()
	var cl := UIKit.label("強化の上限", 12, UIKit.MUTED, 800)
	cl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ch.add_child(cl)
	ch.add_child(UIKit.label("%d / 100" % k, 12, UIKit.CREAM, 800))
	cap.add_child(ch)
	cap.add_child(UIKit.bar(340, 8, k / 100.0, Color("#ffe08a"), Color("#e0a23a")))
	v.add_child(UIKit.panel(cap, rs.duplicate()))
	var cost := Game.eco.upgrade_cost(s, _sel_uid)
	var mats := HBoxContainer.new()
	mats.add_theme_constant_override("separation", 8)
	mats.add_child(_mat_box(Game.material_texture(String(cost["shard"])), Game.item_name(String(cost["shard"])), s.mat(String(cost["shard"])), int(cost["count"])))
	mats.add_child(_mat_box(UIKit.tex("res://assets/images/ui/coin.png"), "ゴールド", s.gold, int(cost["gold"])))
	v.add_child(mats)
	var spc := Control.new()
	spc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(spc)
	var btns := HBoxContainer.new()
	btns.add_theme_constant_override("separation", 8)
	var can := k < 100 and s.gold >= int(cost["gold"]) and s.mat(String(cost["shard"])) >= int(cost["count"])
	var go_style := {"top": Color("#ffc06a"), "bottom": Color("#e0702a"), "border": Color("#6e3a10"), "color": Color.WHITE, "shadow": Color("#6e3a10")} if can \
		else {"top": Color("#2b2016"), "bottom": Color("#2b2016"), "border": Color("#5a4430"), "color": Color("#8c7b5e")}
	var go := GameButton.make("強化" if can else ("上限です" if k >= 100 else "素材が足りません"), go_style.merged({"radius": 14.0, "font_size": 20 if can else 16, "weight": 900, "lip": 5.0}))
	go.custom_minimum_size = Vector2(0, 54)
	go.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var uid2 := _sel_uid
	go.pressed.connect(func() -> void: _do_upgrade(uid2, 1))
	btns.add_child(go)
	var ten := GameButton.make("まとめて\n+10まで", UIKit.BTN_GOLD.merged({"radius": 14.0, "font_size": 14, "lip": 5.0}))
	ten.custom_minimum_size = Vector2(120, 54)
	ten.pressed.connect(func() -> void: _do_upgrade(uid2, 10 - (k % 10)))
	btns.add_child(ten)
	v.add_child(btns)


func _do_upgrade(uid: int, times: int) -> void:
	var done := 0
	var err := ""
	for i in times:
		err = Game.upgrade(uid)
		if err != "":
			break
		done += 1
	if done > 0:
		Sfx.play("upgrade")
		Toast.show_text("+%d に強化しました！" % int(Game.state.pickaxe(uid)["upgrade"]), UIKit.GOLD)
	elif err != "":
		Toast.show_text(err, UIKit.RED)


# ---------------- 合成 ----------------

func _fusion() -> void:
	var s := Game.state
	var recipes: Array = Game.repo.fusion.duplicate()
	recipes.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["gold"]) > int(b["gold"]) if a["gold"] != b["gold"] else String(a["output"]) < String(b["output"]))
	var left := well(Rect2(0, 0, 330, body.size.y))
	body.add_child(left)
	var chips := HBoxContainer.new()
	chips.add_theme_constant_override("separation", 4)
	chips.position = Vector2(10, 10)
	for r: String in ["すべて", "SR", "SSR", "UR"]:
		var c := chip(r, r == _rar)
		var rr := r
		c.pressed.connect(func() -> void:
			_rar = rr
			_refresh())
		chips.add_child(c)
	left.add_child(chips)
	var sc := ScrollContainer.new()
	sc.position = Vector2(6, 48)
	sc.size = Vector2(318, left.size.y - 54)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(sc)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 6)
	sc.add_child(list)
	var shown: Array = []
	for i in recipes.size():
		var r: Dictionary = recipes[i]
		var out: Dictionary = Game.repo.golems[r["output"]]
		if _rar != "すべて" and String(out["rarity"]) != _rar:
			continue
		shown.append(r)
	if shown.is_empty():
		return
	_sel_fuse = clampi(_sel_fuse, 0, shown.size() - 1)
	for i in shown.size():
		list.add_child(_fuse_row(shown[i], i == _sel_fuse, i))
	var sel: Dictionary = shown[_sel_fuse]
	var room := _room("res://assets/images/bg/room/fusion.png", Rect2(342, 0, body.size.x - 342, body.size.y))
	_fusion_room = room
	var circle := MagicCircle.new()
	circle.size = Vector2(560, 200)
	circle.position = Vector2((room.size.x - 560) * 0.5, 240)
	room.add_child(circle)
	var out_id := String(sel["output"])
	var og: Dictionary = Game.repo.golems[out_id]
	var known: bool = s.golems[out_id]["unlocked"]
	var res := _golem_card(out_id, Vector2(210, 260), known, true)
	res.position = Vector2((room.size.x - 210) * 0.5, 16)
	room.add_child(res)
	for side in 2:
		var gid := String(sel["input_a"] if side == 0 else sel["input_b"])
		var have := int(s.golems[gid]["copies"])
		var mc := _golem_card(gid, Vector2(150, 168), bool(s.golems[gid]["unlocked"]), false)
		mc.position = Vector2(40 if side == 0 else room.size.x - 190, 240)
		var cnt := UIKit.label("所持 %d → %d" % [have, maxi(have - 1, 0)], 11, UIKit.CREAM if have > 0 else UIKit.RED, 800)
		cnt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cnt.position = Vector2(0, 148)
		cnt.size = Vector2(150, 16)
		mc.add_child(cnt)
		room.add_child(mc)
	var plus := UIKit.outlined(UIKit.label("＋", 28, Color.WHITE, 900), Color("#3a1f6e"), 8)
	plus.position = Vector2(room.size.x * 0.5 - 16, 300)
	room.add_child(plus)
	var bottom := HBoxContainer.new()
	bottom.position = Vector2(16, room.size.y - 92)
	bottom.size = Vector2(room.size.x - 32, 80)
	bottom.add_theme_constant_override("separation", 10)
	room.add_child(bottom)
	var npc := image(UIKit.tex("res://assets/images/npc/fusion_talk.png"))
	npc.custom_minimum_size = Vector2(96, 96)
	bottom.add_child(npc)
	var line := ("%sと%s……ふたつの力が交わるとき、%sが生まれるわ。" % [Game.repo.golems[sel["input_a"]]["name"], Game.repo.golems[sel["input_b"]]["name"], og["name"] if known else "新たな存在"])
	var bb := _bubble(line, 280)
	bb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bottom.add_child(bb)
	var right := VBoxContainer.new()
	right.alignment = BoxContainer.ALIGNMENT_CENTER
	var gold := HBoxContainer.new()
	gold.alignment = BoxContainer.ALIGNMENT_CENTER
	var coin := image(UIKit.tex("res://assets/images/ui/coin.png"))
	coin.custom_minimum_size = Vector2(22, 22)
	gold.add_child(coin)
	gold.add_child(UIKit.label(UIKit.fmt(int(sel["gold"])), 14, UIKit.CREAM if s.gold >= int(sel["gold"]) else UIKit.RED, 900))
	right.add_child(gold)
	var go := GameButton.make("合成する", {"top": Color("#d4a8ff"), "bottom": Color("#7a4ad8"), "border": Color("#3a1f6e"), "color": Color.WHITE, "radius": 14.0, "font_size": 20, "weight": 900, "lip": 5.0, "shadow": Color("#3a1f6e")})
	go.custom_minimum_size = Vector2(190, 52)
	go.glow_color = Color(0.75, 0.55, 1.0, 0.5)
	if not Game.eco.can_fuse(s, sel):
		go.modulate = Color(0.6, 0.6, 0.6)
	go.pressed.connect(func() -> void:
		var err := Game.fuse(sel)
		if err != "":
			Toast.show_text(err, UIKit.RED)
			return
		Sfx.play("fusion")
		Toast.show_text("%s が誕生しました！" % og["name"], UIKit.GOLD)
		_fusion_celebrate.call_deferred(out_id))
	right.add_child(go)
	bottom.add_child(right)


func _fusion_celebrate(out_id: String) -> void:
	## 合成後の再構築が終わった部屋へ、誕生フラッシュ（UR は虹リング）を出す
	if tab != 2 or body.get_child_count() < 2:
		return
	var room := _fusion_room
	if not is_instance_valid(room) or room.is_queued_for_deletion():
		return
	var center := Vector2(room.size.x * 0.5, 150.0)
	SpriteSheetFx.spawn(room, "spawn", center, 250.0, 0.8)
	if String(Game.repo.golems[out_id]["rarity"]) == "UR":
		SpriteSheetFx.spawn(room, "gacha_rainbow", center, 430.0, 1.2)


func _fuse_row(r: Dictionary, on: bool, idx: int) -> Control:
	var s := Game.state
	var out := String(r["output"])
	var og: Dictionary = Game.repo.golems[out]
	var known: bool = s.golems[out]["unlocked"]
	var row := GradBox.new()
	row.top_color = Color("#4a3826")
	row.bottom_color = Color("#2b2016")
	row.radius = 12.0
	row.custom_minimum_size = Vector2(0, 64)
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	select_border(row, on)
	if on:
		row.border_color = Color("#c79aff")
		row.glow_color = Color(0.78, 0.6, 1.0, 0.5)
	var face := GradBox.new()
	face.top_color = Color("#2b2016").lerp(_rcol(String(og["rarity"])), 0.5)
	face.bottom_color = Color("#2b2016")
	face.border_width = 0.0
	face.radius = 10.0
	face.position = Vector2(4, 4)
	face.size = Vector2(56, 56)
	face.clip_contents = true
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fi := image(Game.golem_texture(out))
	fi.size = Vector2(56, 56)
	fi.modulate = Color.WHITE if known else Color(0, 0, 0, 0.6)
	face.add_child(fi)
	row.add_child(face)
	var v := VBoxContainer.new()
	v.position = Vector2(68, 8)
	v.size = Vector2(170, 48)
	v.add_theme_constant_override("separation", 0)
	var nh := HBoxContainer.new()
	nh.add_theme_constant_override("separation", 6)
	var rl := UIKit.label(String(og["rarity"]), 10, Color("#1a1206"), 900)
	var rs := UIKit.pill(_rcol(String(og["rarity"])), 5)
	rs.content_margin_left = 6
	rs.content_margin_right = 6
	rs.content_margin_top = 0
	rs.content_margin_bottom = 0
	nh.add_child(UIKit.panel(rl, rs))
	nh.add_child(UIKit.label(String(og["name"]) if known else "？？？", 14, UIKit.CREAM, 900))
	v.add_child(nh)
	var f := UIKit.label("%s ＋ %s ｜ %sG" % [Game.repo.golems[r["input_a"]]["name"], Game.repo.golems[r["input_b"]]["name"], UIKit.fmt(int(r["gold"]))], 10, UIKit.MUTED, 800)
	f.clip_text = true
	f.custom_minimum_size = Vector2(170, 0)
	v.add_child(f)
	row.add_child(v)
	var ok := Game.eco.can_fuse(s, r)
	var have_mats: bool = int(s.golems[r["input_a"]]["copies"]) > 0 and int(s.golems[r["input_b"]]["copies"]) > 0
	var st_txt := "作れる" if ok else ("素材不足" if not have_mats else "G不足")
	var sl := UIKit.label(st_txt, 10, Color.WHITE if ok else UIKit.RED, 900)
	var ss := UIKit.pill(Color("#4f9a3b") if ok else Color("#2b2016"), 9)
	ss.content_margin_left = 8
	ss.content_margin_right = 8
	ss.content_margin_top = 1
	ss.content_margin_bottom = 1
	var sp := UIKit.panel(sl, ss)
	sp.position = Vector2(240, 22)
	row.add_child(sp)
	row.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			_sel_fuse = idx
			_refresh())
	return row


static func _rcol(r: String) -> Color:
	return {"N": Color("#b8b8b8"), "R": Color("#5aa0f0"), "SR": Color("#c79aff"), "SSR": Color("#ffd45c"), "UR": Color("#ffb0e0")}[r]


func _golem_card(gid: String, sz: Vector2, known: bool, big: bool) -> Control:
	var g: Dictionary = Game.repo.golems[gid]
	var rar := String(g["rarity"])
	var c := Control.new()
	c.size = sz
	var bg := GradBox.new()
	bg.top_color = Color("#3a2a5a").lerp(_rcol(rar), 0.35)
	bg.bottom_color = Color("#120c22")
	bg.border_color = _rcol(rar)
	bg.border_width = 3.0
	bg.radius = 14.0
	bg.glow_color = Color(_rcol(rar), 0.6) if big else Color(0, 0, 0, 0)
	bg.size = sz
	c.add_child(bg)
	var img := image(Game.golem_texture(gid))
	img.size = Vector2(sz.x, sz.y - 30)
	img.modulate = Color.WHITE if known else Color(0, 0, 0, 0.7)
	c.add_child(img)
	var nm := UIKit.outlined(UIKit.label(String(g["name"]) if known else "？？？", 18 if big else 13, Color.WHITE, 900), Color.BLACK, 5)
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nm.position = Vector2(0, sz.y - (52 if big else 46))
	nm.size = Vector2(sz.x, 22)
	c.add_child(nm)
	if big:
		var sub := UIKit.label("%s ｜ %s" % [rar, g["role"]], 11, _rcol(rar), 800)
		sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		sub.position = Vector2(0, sz.y - 28)
		sub.size = Vector2(sz.x, 16)
		c.add_child(sub)
	var rl := UIKit.label(rar, 12, Color("#1a1206"), 900)
	var rs := UIKit.pill(_rcol(rar), 6)
	rs.content_margin_left = 8
	rs.content_margin_right = 8
	rs.content_margin_top = 0
	rs.content_margin_bottom = 0
	c.add_child(_at(UIKit.panel(rl, rs), Vector2(8, 8)))
	return c


static func _at(c: Control, p: Vector2) -> Control:
	c.position = p
	return c
