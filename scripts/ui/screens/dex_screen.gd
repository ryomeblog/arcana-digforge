extends MenuScreen
## 図鑑（docs/design/Dex.dc.html / DexGacha.dc.html / GolemUp.dc.html）。
## タブ：ゴーレム（50体の一覧＋詳細＋育成）、敵、ガチャ排出率。未入手は黒いシルエット。

const RCOL := {"N": Color("#b8b8b8"), "R": Color("#5aa0f0"), "SR": Color("#c79aff"), "SSR": Color("#ffd45c"), "UR": Color("#ffb0e0")}

var tab := 0
var tab_row: HBoxContainer
var count_label: Label
var _sel := "G01"
var _rar := "すべて"


func title() -> String:
	return "図鑑"


func header_extra(row: HBoxContainer) -> void:
	tab_row = HBoxContainer.new()
	tab_row.add_theme_constant_override("separation", 4)
	tab_row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(tab_row)
	row.move_child(tab_row, 1)
	count_label = UIKit.label("", 14, UIKit.CREAM, 900)
	var p := UIKit.panel(count_label, UIKit.pill(Color(0, 0, 0, 0.55)))
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(p)


func build_body(_b: Control) -> void:
	_refresh()
	Game.state_changed.connect(_refresh)


func _got() -> int:
	var n := 0
	for gid: String in Game.state.golems:
		if Game.state.golems[gid]["unlocked"]:
			n += 1
	return n


func _refresh() -> void:
	count_label.text = "入手 %d / 50" % _got()
	for c in tab_row.get_children():
		c.queue_free()
	for i in 3:
		var t := chip(["ゴーレム", "敵", "ガチャ排出率"][i], i == tab)
		t.custom_minimum_size = Vector2(0, 34)
		var k := i
		t.pressed.connect(func() -> void:
			tab = k
			_refresh())
		tab_row.add_child(t)
	for c in body.get_children():
		c.queue_free()
	match tab:
		0: _golems()
		1: _enemies()
		2: _rates()


# ---------------- ゴーレム ----------------

func _golems() -> void:
	var left := well(Rect2(0, 0, body.size.x - 372, body.size.y))
	body.add_child(left)
	var chips := HBoxContainer.new()
	chips.add_theme_constant_override("separation", 6)
	chips.position = Vector2(10, 10)
	for r: String in ["すべて", "N", "R", "SR", "SSR", "UR"]:
		var c := chip(r, r == _rar)
		var rr := r
		c.pressed.connect(func() -> void:
			_rar = rr
			_refresh())
		chips.add_child(c)
	left.add_child(chips)
	var g := GridContainer.new()
	g.columns = 10
	g.position = Vector2(10, 50)
	g.size = Vector2(left.size.x - 20, left.size.y - 60)
	g.add_theme_constant_override("h_separation", 6)
	g.add_theme_constant_override("v_separation", 6)
	left.add_child(g)
	var cell_h := (g.size.y - 6 * 4) / 5.0
	for gd: Dictionary in Game.repo.golem_list:
		var gid := String(gd["id"])
		var rar := String(gd["rarity"])
		if _rar != "すべて" and rar != _rar:
			continue
		var has: bool = Game.state.golems[gid]["unlocked"]
		var c := GradBox.new()
		c.top_color = Color("#2b2016").lerp(RCOL[rar], 0.4) if has else Color("#241a12")
		c.bottom_color = Color("#2b2016") if has else Color("#140e09")
		c.radius = 9.0
		c.border_width = 1.0
		c.border_color = Color("#5a4430")
		c.custom_minimum_size = Vector2(0, cell_h)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.clip_contents = true
		c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		if gid == _sel:
			select_border(c, true)
		var img := image(Game.golem_texture(gid))
		img.modulate = Color.WHITE if has else Color(0, 0, 0, 0.5)
		c.add_child(img)
		var no := UIKit.outlined(UIKit.label(gid.substr(1), 9, Color(1, 1, 1, 0.8), 900), Color.BLACK, 3)
		no.position = Vector2(4, 1)
		c.add_child(no)
		var strip := ColorRect.new()
		strip.color = RCOL[rar] if has else Color("#3a2b1d")
		c.add_child(strip)
		c.resized.connect(func() -> void:
			img.position = Vector2(2, 2)
			img.size = c.size - Vector2(4, 8)
			strip.position = Vector2(2, c.size.y - 5)
			strip.size = Vector2(c.size.x - 4, 3))
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel = gid
				_refresh())
		g.add_child(c)
	_golem_detail(Rect2(body.size.x - 360, 0, 360, body.size.y))


func _golem_detail(rect: Rect2) -> void:
	var s := Game.state
	var g: Dictionary = Game.repo.golems[_sel]
	var st: Dictionary = s.golems[_sel]
	var has: bool = st["unlocked"]
	var rar := String(g["rarity"])
	var w := well(rect)
	body.add_child(w)
	var v := VBoxContainer.new()
	v.position = Vector2(12, 12)
	v.size = Vector2(rect.size.x - 24, rect.size.y - 24)
	v.add_theme_constant_override("separation", 7)
	w.add_child(v)
	var frame := GradBox.new()
	frame.top_color = RCOL[rar]
	frame.bottom_color = RCOL[rar].darkened(0.4)
	frame.border_width = 0.0
	frame.radius = 12.0
	frame.custom_minimum_size = Vector2(0, 200)
	frame.clip_contents = true
	var inner := GradBox.new()
	inner.top_color = Color("#3a2a5a").lerp(RCOL[rar], 0.25)
	inner.bottom_color = Color("#120c22")
	inner.border_width = 0.0
	inner.radius = 10.0
	inner.position = Vector2(3, 3)
	frame.add_child(inner)
	var room := image(UIKit.tex("res://assets/images/bg/room/dex.png"), true)
	room.modulate = Color(1, 1, 1, 0.35)
	inner.add_child(room)
	var por := image(Game.golem_texture(_sel))
	por.modulate = Color.WHITE if has else Color(0, 0, 0, 0.75)
	inner.add_child(por)
	frame.resized.connect(func() -> void:
		inner.size = frame.size - Vector2(6, 6)
		room.size = inner.size
		por.position = Vector2((inner.size.x - 210) * 0.5, -6)
		por.size = Vector2(210, 210))
	var rl := UIKit.label(rar, 13, Color("#1a1206"), 900)
	var rs := UIKit.pill(RCOL[rar], 6)
	rs.content_margin_left = 8
	rs.content_margin_right = 8
	rs.content_margin_top = 0
	rs.content_margin_bottom = 0
	var rp := UIKit.panel(rl, rs)
	rp.position = Vector2(10, 10)
	frame.add_child(rp)
	var info := UIKit.label("No.%d ｜ 所持 %d ｜ Lv.%d" % [int(_sel.substr(1)), int(st["copies"]), int(st["level"])] if has else "No.%d ｜ 未入手" % int(_sel.substr(1)), 11, UIKit.CREAM, 900)
	var ip := UIKit.panel(info, UIKit.pill(Color(0, 0, 0, 0.6), 6))
	frame.add_child(ip)
	frame.resized.connect(func() -> void: ip.position = Vector2(frame.size.x - ip.size.x - 10, 10))
	v.add_child(frame)
	var d: Dictionary = Game.designs.get(_sel, {})
	var nm := HBoxContainer.new()
	nm.add_theme_constant_override("separation", 8)
	nm.add_child(UIKit.label(String(g["name"]) if has else "？？？", 21, UIKit.CREAM, 900))
	var arch := {"golem": "ゴーレム", "golem_mage": "魔導ゴーレム", "golem_knight": "守護ゴーレム", "golem_assassin": "影のゴーレム", "golem_titan": "巨神ゴーレム",
		"beauty_maid": "メイド", "beauty_idol": "アイドル", "swordsman": "剣士", "dragon": "ドラゴン", "demon": "悪魔", "beast": "幻獣", "knight": "騎士", "machine": "機巧", "angel": "天使", "phoenix": "不死鳥", "mage": "魔導師"}
	var sub := UIKit.label("%s ｜ %s" % [arch.get(String(d.get("archetype", "")), ""), g["role"]], 12, RCOL[rar], 800)
	sub.size_flags_vertical = Control.SIZE_SHRINK_END
	nm.add_child(sub)
	v.add_child(nm)
	if has:
		var c := UIKit.label(String(d.get("concept_ja", "")).split("。")[0] + "。", 11, Color("#e8dcc0"), 700)
		c.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		c.custom_minimum_size = Vector2(rect.size.x - 24, 0)
		v.add_child(c)
	var lv := int(st["level"])
	for r: Array in [["HP", "hp", Rules.golem_stat(int(g["hp"]), lv), 7700.0, Color("#c8f09a"), Color("#6fae45")], ["攻撃", "atk", Rules.golem_stat(int(g["atk"]), lv), 1200.0, Color("#ff9a8a"), Color("#c8453a")]]:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var k := UIKit.stat_caption("res://assets/images/ui/icons/%s.png" % r[1], r[0], 12, UIKit.MUTED, 800)
		k.custom_minimum_size = Vector2(62, 0)
		row.add_child(k)
		var bar := UIKit.bar(198, 9, float(r[2]) / float(r[3]), r[4], r[5])
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(bar)
		var val := UIKit.label(UIKit.fmt(int(r[2])), 12, UIKit.CREAM, 900)
		val.custom_minimum_size = Vector2(50, 0)
		val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(val)
		v.add_child(row)
	var cost_row := HBoxContainer.new()
	cost_row.add_theme_constant_override("separation", 6)
	for oid: String in g["cost"]:
		var oi := image(Game.ore_texture(oid))
		oi.custom_minimum_size = Vector2(28, 28)
		cost_row.add_child(oi)
		cost_row.add_child(UIKit.label("%s ×%d" % [Game.repo.ores[oid]["name"], int(g["cost"][oid])], 12, UIKit.CREAM, 900))
	var ct := UIKit.icon("res://assets/images/ui/icons/gem_ct.png", 18.0)
	if ct:
		cost_row.add_child(ct)
	cost_row.add_child(UIKit.label("｜ 再生成 %d秒" % int(g["cooldown"]), 12, UIKit.MUTED, 800))
	v.add_child(_pill_wrap(cost_row))
	var ab := UIKit.label("能力：%s" % g["ability_text"], 12, UIKit.CREAM, 900)
	v.add_child(_pill_wrap(ab))
	v.add_child(_acq_row())
	var spc := Control.new()
	spc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(spc)
	if has:
		v.add_child(_grow_row(lv))


func _pill_wrap(c: Control) -> Control:
	var st := UIKit.pill(Color(1, 1, 1, 0.06), 10)
	st.content_margin_left = 10
	st.content_margin_right = 10
	st.content_margin_top = 5
	st.content_margin_bottom = 5
	return UIKit.panel(c, st)


func _acq_row() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	row.add_child(UIKit.label("入手", 11, UIKit.MUTED, 800))
	var rec: Dictionary = {}
	for r: Dictionary in Game.repo.fusion:
		if r["output"] == _sel:
			rec = r
	if rec.is_empty():
		row.add_child(UIKit.label("ガチャ" if (Game.repo.gacha["pool"] as Array).has(_sel) else "初期配布", 12, UIKit.CREAM, 900))
	else:
		for k in ["input_a", "input_b"]:
			var gid := String(rec[k])
			var t := image(Game.golem_texture(gid))
			t.custom_minimum_size = Vector2(30, 30)
			t.modulate = Color.WHITE if Game.state.golems[gid]["unlocked"] else Color(0, 0, 0, 0.6)
			row.add_child(t)
			row.add_child(UIKit.label(String(Game.repo.golems[gid]["name"]), 11, UIKit.CREAM, 900))
			if k == "input_a":
				row.add_child(UIKit.label("＋", 12, Color("#d8c8ff"), 900))
	return _pill_wrap(row)


func _grow_row(lv: int) -> Control:
	## ゴーレム育成（GolemUp.dc.html）：専用コアを ceil(Lv/5) 個消費して Lv+1
	var cid := "C" + _sel.substr(1)
	var need := Rules.golem_level_cost(lv)
	var have := Game.state.mat(cid)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var ci := image(Game.material_texture(cid))
	ci.custom_minimum_size = Vector2(40, 40)
	row.add_child(ci)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(UIKit.label("Lv.%d → Lv.%d" % [lv, lv + 1] if lv < Rules.GOLEM_MAX_LEVEL else "最大レベル", 14, UIKit.GOLD, 900))
	v.add_child(UIKit.label("コア %d / %d" % [have, need], 11, UIKit.GREEN if have >= need else UIKit.RED, 800))
	row.add_child(v)
	var b := GameButton.make("育成する", (UIKit.BTN_GREEN if have >= need else {"top": Color("#2b2016"), "bottom": Color("#2b2016"), "border": Color("#5a4430"), "color": UIKit.MUTED}).merged({"radius": 12.0, "font_size": 15, "weight": 900}))
	b.custom_minimum_size = Vector2(110, 44)
	var gid := _sel
	b.pressed.connect(func() -> void:
		var err := Game.level_up_golem(gid)
		if err != "":
			Toast.show_text(err, UIKit.RED)
		else:
			Sfx.play("upgrade")
			Toast.show_text("%s が Lv.%d になりました！" % [Game.repo.golems[gid]["name"], int(Game.state.golems[gid]["level"])], UIKit.GOLD))
	row.add_child(b)
	return _pill_wrap(row)


# ---------------- 敵 ----------------

func _enemies() -> void:
	var w := well(Rect2(0, 0, body.size.x, body.size.y))
	body.add_child(w)
	var g := GridContainer.new()
	g.columns = 10
	g.position = Vector2(12, 12)
	g.size = w.size - Vector2(24, 24)
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	w.add_child(g)
	var seen := Game.state.cleared  # 到達済みステージの敵を表示
	for e: Dictionary in Game.repo.enemies.values():
		var eid := String(e["id"])
		var stage_i := _enemy_stage(eid)
		var known := stage_i <= seen + 1
		var c := GradBox.new()
		c.top_color = Color("#4a2a26") if known else Color("#241a12")
		c.bottom_color = Color("#2b1616") if known else Color("#140e09")
		c.radius = 10.0
		c.custom_minimum_size = Vector2(0, 160)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.clip_contents = true
		var img := image(Game.enemy_texture(eid))
		img.modulate = Color.WHITE if known else Color(0, 0, 0, 0.5)
		c.add_child(img)
		var nm := UIKit.label(String(e["name"]) if known else "？？？", 11, UIKit.CREAM, 900)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(nm)
		var sub := UIKit.label("S%d ｜ %s" % [stage_i, e["role"]] if known else "S%d" % stage_i, 9, UIKit.MUTED, 800)
		sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(sub)
		c.resized.connect(func() -> void:
			img.position = Vector2(4, 4)
			img.size = Vector2(c.size.x - 8, c.size.y - 44)
			nm.position = Vector2(0, c.size.y - 38)
			nm.size = Vector2(c.size.x, 16)
			sub.position = Vector2(0, c.size.y - 20)
			sub.size = Vector2(c.size.x, 14))
		g.add_child(c)


static func _enemy_stage(eid: String) -> int:
	for st: Dictionary in Game.repo.stage_list:
		if (st["normal_enemies"] as Array).has(eid) or st["boss"] == eid:
			return int(st["index"])
	return 0


# ---------------- ガチャ排出率 ----------------

func _rates() -> void:
	var left := well(Rect2(0, 0, 270, body.size.y))
	body.add_child(left)
	var v := VBoxContainer.new()
	v.position = Vector2(14, 14)
	v.size = Vector2(242, body.size.y - 28)
	v.add_theme_constant_override("separation", 8)
	left.add_child(v)
	v.add_child(UIKit.label("レア度ごとの排出率", 12, Color("#e2bb62"), 900))
	var w: Dictionary = Game.repo.gacha["rarity_weights"]
	for r: String in w:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var rl := UIKit.label(r, 12, Color("#1a1206"), 900)
		var rs := UIKit.pill(RCOL[r], 6)
		rs.content_margin_left = 8
		rs.content_margin_right = 8
		rs.content_margin_top = 0
		rs.content_margin_bottom = 0
		var rp := UIKit.panel(rl, rs)
		rp.custom_minimum_size = Vector2(44, 0)
		row.add_child(rp)
		var bar := UIKit.bar(120, 12, float(w[r]) * 2.0, RCOL[r], RCOL[r].darkened(0.3))
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(bar)
		row.add_child(UIKit.label("%d%%" % int(round(float(w[r]) * 100)), 15, UIKit.CREAM, 900))
		v.add_child(row)
	var note := UIKit.label("同じレア度の中では、どのゴーレムも同じ確率で出ます。UR は合成でのみ手に入ります。", 11, UIKit.MUTED, 700)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.custom_minimum_size = Vector2(240, 0)
	v.add_child(note)
	var price := HBoxContainer.new()
	price.add_theme_constant_override("separation", 6)
	for p: Array in [["1回", int(Game.repo.gacha["single_cost"])], ["10回", int(Game.repo.gacha["ten_cost"])]]:
		var pv := VBoxContainer.new()
		pv.alignment = BoxContainer.ALIGNMENT_CENTER
		var pl := UIKit.label(p[0], 10, UIKit.MUTED, 800)
		pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		pv.add_child(pl)
		var pg := UIKit.label("%sG" % UIKit.fmt(p[1]), 14, UIKit.CREAM, 900)
		pg.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		pv.add_child(pg)
		var pp := _pill_wrap(pv)
		pp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		price.add_child(pp)
	v.add_child(price)
	var npc := image(UIKit.tex("res://assets/images/npc/dex_talk.png"))
	npc.position = Vector2(20, body.size.y - 240)
	npc.size = Vector2(230, 230)
	left.add_child(npc)
	var right := well(Rect2(282, 0, body.size.x - 282, body.size.y))
	body.add_child(right)
	var col := VBoxContainer.new()
	col.position = Vector2(12, 10)
	col.size = right.size - Vector2(24, 20)
	col.add_theme_constant_override("separation", 6)
	right.add_child(col)
	var pool: Array = Game.repo.gacha["pool"]
	for r: String in w:
		var ids := pool.filter(func(gid: String) -> bool: return Game.repo.golems[gid]["rarity"] == r)
		var head := HBoxContainer.new()
		head.add_theme_constant_override("separation", 8)
		var rl := UIKit.label(r, 12, Color("#1a1206"), 900)
		var rs := UIKit.pill(RCOL[r], 6)
		rs.content_margin_left = 8
		rs.content_margin_right = 8
		rs.content_margin_top = 0
		rs.content_margin_bottom = 0
		head.add_child(UIKit.panel(rl, rs))
		head.add_child(UIKit.label("合計 %d%% ｜ 1体あたり %s%%" % [int(round(float(w[r]) * 100)), String.num(float(w[r]) * 100.0 / ids.size(), 1)], 11, UIKit.MUTED, 800))
		col.add_child(head)
		var g := GridContainer.new()
		g.columns = 10
		g.add_theme_constant_override("h_separation", 6)
		g.size_flags_vertical = Control.SIZE_EXPAND_FILL
		for gid: String in ids:
			var has: bool = Game.state.golems[gid]["unlocked"]
			var c := GradBox.new()
			c.top_color = Color("#2b2016").lerp(RCOL[r], 0.35)
			c.bottom_color = Color("#2b2016")
			c.border_width = 1.0
			c.border_color = Color("#5a4430")
			c.radius = 9.0
			c.custom_minimum_size = Vector2(76, 96)
			c.clip_contents = true
			var img := image(Game.golem_texture(gid))
			img.position = Vector2(2, 0)
			img.size = Vector2(72, 80)
			img.modulate = Color.WHITE if has else Color(0, 0, 0, 0.5)
			c.add_child(img)
			var nm := UIKit.outlined(UIKit.label(String(Game.repo.golems[gid]["name"]) if has else "？？？", 9, Color.WHITE, 900), Color.BLACK, 3)
			nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			nm.position = Vector2(0, 80)
			nm.size = Vector2(76, 14)
			c.add_child(nm)
			g.add_child(c)
		col.add_child(g)
