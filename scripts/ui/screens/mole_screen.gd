extends MenuScreen
## モグラ（docs/design/Mole.dc.html）。左に8体の一覧（未加入は解放条件）、中央に大きな立ち絵、右にステータスと装備。

var list_box: VBoxContainer
var stage: Control
var big: TextureRect
var big_anim: MoleActionSprite
var name_pill: Label
var stage_note: Label
var right: VBoxContainer
var gold_label: Label
var _sel := 0
var _t := 0.0


func title() -> String:
	return "モグラ"


var open_rebirth := false  ## 開いたらすぐ転生の確認を出す（確認用）


func header_extra(row: HBoxContainer) -> void:
	var assign := GameButton.make("穴の配置を変える", {"top": Color("#9fe0ff"), "bottom": Color("#3a8fd0"), "border": Color("#2f5d8a"), "color": Color.WHITE, "radius": 16.0, "font_size": 13, "weight": 900})
	assign.custom_minimum_size = Vector2(0, 34)
	assign.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	assign.pressed.connect(func() -> void: MenuHost.open("assign"))
	row.add_child(assign)
	row.add_child(GoldChip.new())


func build_body(b: Control) -> void:
	var left := well(Rect2(0, 0, 220, b.size.y))
	b.add_child(left)
	list_box = VBoxContainer.new()
	list_box.position = Vector2(8, 8)
	list_box.size = Vector2(204, b.size.y - 16)
	list_box.add_theme_constant_override("separation", 6)
	left.add_child(list_box)
	stage = GradBox.new()
	(stage as GradBox).top_color = Color("#3a2b1d")
	(stage as GradBox).bottom_color = Color("#120c07")
	(stage as GradBox).border_width = 0.0
	(stage as GradBox).radius = 14.0
	(stage as GradBox).inner_shadow = true
	stage.position = Vector2(232, 0)
	stage.size = Vector2(b.size.x - 232 - 372, b.size.y)
	stage.clip_contents = true
	b.add_child(stage)
	var glow := GlowSpot.new()
	glow.color = Color(1.0, 0.9, 0.64, 0.22)
	glow.position = Vector2(0, 0)
	glow.size = Vector2(stage.size.x, stage.size.y * 0.75)
	stage.add_child(glow)
	var shadow := GlowSpot.new()
	shadow.color = Color(0, 0, 0, 0.65)
	shadow.size = Vector2(300, 40)
	shadow.position = Vector2((stage.size.x - 300) * 0.5, stage.size.y - 70)
	stage.add_child(shadow)
	big = image(null)
	big.size = Vector2(330, 330)
	big.pivot_offset = Vector2(165, 330)
	big.position = Vector2((stage.size.x - 330) * 0.5, stage.size.y - 46 - 330)
	stage.add_child(big)
	name_pill = UIKit.label("", 20, UIKit.CREAM, 900)
	var ps := UIKit.pill(Color(0, 0, 0, 0.7))
	ps.border_color = Color("#7d5c25")
	ps.set_border_width_all(2)
	ps.content_margin_left = 20
	ps.content_margin_right = 20
	var pp := UIKit.panel(name_pill, ps)
	pp.name = "NamePill"
	stage.add_child(pp)
	stage_note = UIKit.label("", 13, UIKit.MUTED, 700)
	stage_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stage_note.position = Vector2(0, stage.size.y - 30)
	stage_note.size = Vector2(stage.size.x, 20)
	stage.add_child(stage_note)
	var rw := well(Rect2(b.size.x - 360, 0, 360, b.size.y))
	b.add_child(rw)
	right = VBoxContainer.new()
	right.position = Vector2(14, 14)
	right.size = Vector2(332, rw.size.y - 28)
	right.add_theme_constant_override("separation", 10)
	rw.add_child(right)
	_refresh()
	Game.state_changed.connect(_refresh)
	if open_rebirth:
		RebirthDialog.new().open_on(self, _sel)


func _process(delta: float) -> void:
	## 待機モーション（呼吸）。カットアウトの idle が揃ったら差し替える
	_t += delta
	if big and big.visible:
		big.scale = Vector2(1.0 + sin(_t * 2.2) * 0.006, 1.0 + sin(_t * 2.2) * 0.018)
	var pp: Control = stage.get_node_or_null("NamePill") if stage else null
	if pp:
		pp.position = Vector2((stage.size.x - pp.size.x) * 0.5, 14)


func _refresh() -> void:
	var s := Game.state
	_sel = clampi(_sel, 0, s.moles.size() - 1)
	for c in list_box.get_children():
		c.queue_free()
	for i in Rules.MAX_MOLES:
		list_box.add_child(_row(i))
	var m: Dictionary = s.moles[_sel]
	var look := int(m["look"])
	big.texture = Game.mole_texture(look)
	big.visible = true
	if big_anim != null:
		big_anim.queue_free()
		big_anim = null
	var idle := MoleActionSprite.create(look, "idle", 300.0)
	if idle != null:
		big.visible = false
		idle.position = big.position + Vector2(165, 330)
		stage.add_child(idle)
		big_anim = idle
	var stars := mini(5, int(m["rebirth"]) / 20 + 1)
	name_pill.text = "%s  %s" % [Game.mole_name(int(m["look"])), "★".repeat(stars) + "☆".repeat(5 - stars)]
	var mine := String(Game.repo.mines[s.mine_id]["name"])
	stage_note.text = ("%sで採掘中" % mine) if m["digging"] else "お休み中（体力を回復しています）"
	_build_right(m)


func _row(i: int) -> Control:
	var s := Game.state
	var owned := i < s.moles.size()
	var c := GradBox.new()
	c.custom_minimum_size = Vector2(0, 58)
	c.radius = 12.0
	c.top_color = Color("#4a3826") if owned else Color("#2a2018")
	c.bottom_color = Color("#2b2016") if owned else Color("#1a130d")
	select_border(c, owned and i == _sel)
	var face := GradBox.new()
	face.top_color = UIKit.DARK
	face.bottom_color = UIKit.DARK
	face.border_color = Color.BLACK
	face.radius = 23.0
	face.position = Vector2(8, 6)
	face.size = Vector2(46, 46)
	face.clip_contents = true
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(face)
	var look := int(s.moles[i]["look"]) if owned else i
	var t := image(Game.mole_texture(look))
	t.position = Vector2(-10, -2)
	t.size = Vector2(62, 62)
	t.modulate.a = 1.0 if owned else 0.35
	face.add_child(t)
	var v := VBoxContainer.new()
	v.position = Vector2(62, 6)
	v.size = Vector2(130, 46)
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(v)
	v.add_child(UIKit.label(Game.mole_name(look), 14, UIKit.CREAM, 900))
	var sub := ""
	if owned:
		var m: Dictionary = s.moles[i]
		sub = "Lv.%d %s" % [int(m["level"]), "採掘中" if m["digging"] else "待機（回復中）"]
	else:
		var slot: Dictionary = Game.repo.mole_slots[i]
		sub = _gate_text(slot)
	var sl := UIKit.label(sub, 11, UIKit.MUTED, 700)
	sl.clip_text = true
	sl.custom_minimum_size = Vector2(130, 0)
	v.add_child(sl)
	if owned:
		var m2: Dictionary = s.moles[i]
		var ratio := float(m2["stamina"]) / Rules.stamina_max(int(m2["level"]), int(m2["rebirth"]))
		var bar := UIKit.bar(130, 5, ratio, Color("#c8f09a"), Color("#6fae45"))
		v.add_child(bar)
		c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		c.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_sel = i
				_refresh())
	return c


static func _gate_text(slot: Dictionary) -> String:
	var rb := int(slot["req_rebirth"])
	var lv := int(slot["req_level"])
	if rb > 0:
		return "転生%d回のLv.%dで解放" % [rb, lv]
	return "Lv.%dで解放（ショップ）" % lv


func _build_right(m: Dictionary) -> void:
	for c in right.get_children():
		c.queue_free()
	var s := Game.state
	var lv := int(m["level"])
	var rb := int(m["rebirth"])
	var hmax := Rules.stamina_max(lv, rb)
	var ratio := float(m["stamina"]) / hmax
	var speed := Game.mining.effective_speed(s, m)
	right.add_child(_section("ステータス"))
	var rows := [
		["レベル", "exp", float(lv) / Rules.MAX_LEVEL, "%d / %d" % [lv, Rules.MAX_LEVEL], Color("#9fe0ff"), Color("#3a8fd0")],
		["転生", "rebirth", float(rb) / Rules.MAX_REBIRTH, "%d / %d" % [rb, Rules.MAX_REBIRTH], Color("#ffe08a"), Color("#e0a23a")],
		["体力", "stamina", ratio, "%d%% %s" % [int(ratio * 100.0), Rules.fatigue_label(ratio)], Color("#c8f09a"), Color("#6fae45")],
		["採掘速度", "", minf(speed / 1.2, 1.0), "%.2f 回/秒" % speed, Color("#ffe08a"), Color("#e0a23a")],
	]
	for r: Array in rows:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var icon_path := "res://assets/images/ui/icons/%s.png" % r[1] if String(r[1]) != "" else ""
		var k: Control = UIKit.stat_caption(icon_path, r[0], 13, UIKit.MUTED, 800) if icon_path != "" else UIKit.label(r[0], 13, UIKit.MUTED, 800)
		k.custom_minimum_size = Vector2(70, 0)
		row.add_child(k)
		var bar := UIKit.bar(146, 10, r[2], r[4], r[5])
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(bar)
		var val := UIKit.label(r[3], 13, UIKit.CREAM, 900)
		val.custom_minimum_size = Vector2(92, 0)
		val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(val)
		right.add_child(row)
	right.add_child(_section("装備"))
	right.add_child(_equip_box(m))
	right.add_child(_section("この採掘所で掘れる鉱石"))
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 6)
	flow.add_theme_constant_override("v_separation", 6)
	var can := Game.mining.minable_ores(s, m)
	for oid: String in Game.repo.mines[s.mine_id]["ore_ids"]:
		var ok := can.has(oid)
		var txt := "%s %s" % [Game.repo.ores[oid]["name"], ("%d%%" % int(round(Game.mining.probability(s, m, oid) * 100.0))) if ok else "×"]
		flow.add_child(_ore_pill(oid, txt, ok))
	right.add_child(flow)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(sp)
	var btns := HBoxContainer.new()
	btns.alignment = BoxContainer.ALIGNMENT_END
	btns.add_theme_constant_override("separation", 8)
	var i := _sel
	var rest := GameButton.make("休ませる" if m["digging"] else "採掘に戻す", UIKit.BTN_BROWN.merged({"font_size": 14, "weight": 900, "lip": 5.0}))
	rest.custom_minimum_size = Vector2(0, 44)
	rest.pressed.connect(func() -> void:
		var err := Game.set_digging(i, not m["digging"])
		if err != "":
			Toast.show_text(err, UIKit.RED))
	btns.add_child(rest)
	var can_rb := lv >= Rules.MAX_LEVEL
	var rbs := {"top": Color("#ffe7a3"), "bottom": Color("#b28aff"), "border": Color("#3a1f6e"), "color": Color.WHITE} if can_rb \
		else {"top": Color("#8a8378"), "bottom": Color("#5e584f"), "border": Color("#2e2a25"), "color": Color("#e8e2d6")}
	var rbb := GameButton.make("転生" if can_rb else "転生（Lv.1000で解放）", rbs.merged({"font_size": 14, "weight": 900, "lip": 5.0}))
	rbb.custom_minimum_size = Vector2(0, 44)
	rbb.pressed.connect(func() -> void:
		if not can_rb:
			Toast.show_text("Lv.1000 で転生できます", UIKit.RED)
			return
		RebirthDialog.new().open_on(self, i))
	btns.add_child(rbb)
	right.add_child(btns)


func _section(text: String) -> Label:
	return UIKit.label(text, 13, Color("#e2bb62"), 900)


func _equip_box(m: Dictionary) -> Control:
	var p := Game.state.pickaxe(int(m["pick_uid"]))
	var box := GradBox.new()
	box.top_color = Color("#3a2b1d")
	box.bottom_color = Color("#241a12")
	box.border_color = Color("#7d5c25")
	box.radius = 12.0
	box.custom_minimum_size = Vector2(0, 86)
	var row := HBoxContainer.new()
	row.position = Vector2(10, 10)
	row.size = Vector2(312, 66)
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	var slot := GradBox.new()
	slot.top_color = Color("#6a5034")
	slot.bottom_color = Color("#2b2016")
	slot.border_color = Color("#e2bb62")
	slot.radius = 12.0
	slot.custom_minimum_size = Vector2(64, 64)
	row.add_child(slot)
	if p.is_empty():
		row.add_child(UIKit.label("ツルハシなし（採掘しません）", 13, UIKit.RED, 900))
	else:
		var pm: Dictionary = Game.repo.pickaxes[p["id"]]
		var it := image(Game.pickaxe_texture(String(p["id"])))
		it.position = Vector2(4, 4)
		it.size = Vector2(56, 56)
		slot.add_child(it)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		var nm := UIKit.label("%s +%d" % [pm["name"], int(p["upgrade"])], 14, UIKit.CREAM, 900)
		v.add_child(nm)
		var tags := HBoxContainer.new()
		tags.add_theme_constant_override("separation", 4)
		tags.add_child(_tag("等級%d" % int(pm["tier"]), Color(1, 1, 1, 0.12)))
		tags.add_child(_tag("速度×%.1f" % float(pm["speed_multiplier"]), Color(0.31, 0.6, 0.23, 0.45)))
		v.add_child(tags)
		row.add_child(v)
	var chg := GameButton.make("変更", {"top": Color("#7cc8ff"), "bottom": Color("#3a7fd0"), "border": Color("#173d6a"), "color": Color.WHITE, "font_size": 14, "weight": 900, "lip": 5.0})
	chg.custom_minimum_size = Vector2(0, 40)
	chg.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	chg.pressed.connect(func() -> void: MenuHost.open("items"))
	row.add_child(chg)
	return box


func _tag(text: String, bg: Color) -> Control:
	var st := UIKit.pill(bg)
	st.content_margin_left = 8
	st.content_margin_right = 8
	st.content_margin_top = 1
	st.content_margin_bottom = 1
	return UIKit.panel(UIKit.label(text, 11, UIKit.CREAM, 800), st)


func _ore_pill(oid: String, text: String, ok: bool) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	var t := Game.ore_texture(oid)
	if t:
		var ti := image(t)
		ti.custom_minimum_size = Vector2(26, 26)
		row.add_child(ti)
	row.add_child(UIKit.label(text, 12, UIKit.CREAM if ok else UIKit.RED, 800))
	var st := UIKit.pill(Color(0, 0, 0, 0.6))
	st.content_margin_left = 2
	st.content_margin_right = 10
	st.content_margin_top = 2
	st.content_margin_bottom = 2
	return UIKit.panel(row, st)
