extends MenuScreen
## 編成（docs/design/Team.dc.html）。解放済みゴーレムの一覧。タップで出撃に選択／解除。
## 選択中は枠の色＋右上のチェック、左上に出撃順。選択中のゴーレムだけが戦場の生成スロットに出る。

const RBG := {
	"N": [Color(0.55, 0.55, 0.55, 0.35), Color("#2b2016")], "R": [Color(0.23, 0.5, 0.82, 0.45), Color("#2b2016")],
	"SR": [Color(0.59, 0.35, 0.86, 0.45), Color("#2b2016")], "SSR": [Color(0.88, 0.64, 0.23, 0.5), Color("#2b2016")],
	"UR": [Color(1.0, 0.54, 0.82, 0.45), Color("#2b2016")],
}
const RCHIP := {"N": "#b8b8b8", "R": "#5aa0f0", "SR": "#c79aff", "SSR": "#ffd45c", "UR": "#ffb0e0"}
const ROLES := ["すべて", "タンク", "戦士", "メイジ", "ヒーラー", "アサシン", "支援", "万能"]

var grid: GridContainer
var chips_row: HBoxContainer
var detail: VBoxContainer
var count_label: Label
var _role := "すべて"
var _focus := ""
var _cards: Dictionary = {}


func title() -> String:
	return "編成"


func subtitle() -> String:
	return "タップで出撃に選択／解除。選択したゴーレムだけが戦場に出ます"


func header_extra(row: HBoxContainer) -> void:
	count_label = UIKit.label("", 14, UIKit.CREAM, 900)
	var p := UIKit.panel(count_label, UIKit.pill(Color(0, 0, 0, 0.55)))
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(p)


func build_body(b: Control) -> void:
	var left := well(Rect2(0, 0, b.size.x - 300 - 12, b.size.y))
	b.add_child(left)
	chips_row = HBoxContainer.new()
	chips_row.add_theme_constant_override("separation", 6)
	chips_row.position = Vector2(10, 10)
	left.add_child(chips_row)
	var scroll := ScrollContainer.new()
	scroll.position = Vector2(4, 46)
	scroll.size = Vector2(left.size.x - 8, left.size.y - 50)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(scroll)
	grid = GridContainer.new()
	grid.columns = 6
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pad := MarginContainer.new()
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for k in ["left", "top", "right", "bottom"]:
		pad.add_theme_constant_override("margin_" + k, 6)
	pad.add_child(grid)
	scroll.add_child(pad)
	var right := well(Rect2(b.size.x - 300, 0, 300, b.size.y))
	b.add_child(right)
	detail = VBoxContainer.new()
	detail.position = Vector2(14, 14)
	detail.size = Vector2(272, right.size.y - 28)
	detail.add_theme_constant_override("separation", 8)
	right.add_child(detail)
	_focus = Game.state.lineup[0] if not Game.state.lineup.is_empty() else "G01"
	_build_chips()
	_build_grid()
	Game.state_changed.connect(_refresh)


func _build_chips() -> void:
	for c in chips_row.get_children():
		c.queue_free()
	for r: String in ROLES:
		var b := chip(r, r == _role)
		b.pressed.connect(func() -> void:
			_role = r
			_build_chips()
			_build_grid())
		chips_row.add_child(b)


func _build_grid() -> void:
	for c in grid.get_children():
		c.queue_free()
	_cards.clear()
	for g: Dictionary in Game.repo.golem_list:
		var gid := String(g["id"])
		if not Game.state.golems[gid]["unlocked"]:
			continue
		if _role != "すべて" and String(g["role"]) != _role:
			continue
		var c := _card(g)
		_cards[gid] = c
		grid.add_child(c)
	_refresh()


func _card(g: Dictionary) -> GradBox:
	var gid := String(g["id"])
	var rar := String(g["rarity"])
	var c := GradBox.new()
	var tint: Color = RBG[rar][0]
	c.top_color = Color("#2b2016").lerp(Color(tint, 1.0), tint.a)
	c.bottom_color = RBG[rar][1]
	c.radius = 12.0
	c.custom_minimum_size = Vector2(0, 150)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.clip_contents = true
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var img := image(Game.golem_texture(gid))
	img.position = Vector2(4, 4)
	img.size = Vector2(110, 112)
	img.name = "Img"
	c.add_child(img)
	var shade := GradBox.new()
	shade.top_color = Color(0, 0, 0, 0)
	shade.bottom_color = Color(0, 0, 0, 0.78)
	shade.border_width = 0.0
	shade.radius = 0.0
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.name = "Shade"
	c.add_child(shade)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", -2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.name = "Text"
	var n := UIKit.label(String(g["name"]), 12, UIKit.CREAM, 900)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)
	var sub := UIKit.label("%s ｜ %s" % [rar, g["role"]], 10, UIKit.MUTED, 800)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(sub)
	c.add_child(v)
	var badge := CheckBadge.new()
	badge.name = "Check"
	c.add_child(badge)
	var order := UIKit.label("", 11, UIKit.GOLD, 900)
	var os := UIKit.pill(Color(0, 0, 0, 0.7), 10)
	os.content_margin_left = 6
	os.content_margin_right = 6
	os.content_margin_top = 0
	os.content_margin_bottom = 0
	var op := UIKit.panel(order, os)
	op.name = "Order"
	op.position = Vector2(5, 5)
	op.set_meta("label", order)
	c.add_child(op)
	c.resized.connect(func() -> void:
		img.size = Vector2(c.size.x - 8, 112)
		shade.position = Vector2(2, c.size.y - 50)
		shade.size = Vector2(c.size.x - 4, 48)
		v.position = Vector2(0, c.size.y - 40)
		v.size = Vector2(c.size.x, 36)
		badge.position = Vector2(c.size.x - 33, 5))
	c.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			_focus = gid
			var err := Game.lineup_toggle(gid)
			if err != "":
				Toast.show_text(err, UIKit.RED)
			_show_detail())
	c.mouse_entered.connect(func() -> void:
		_focus = gid
		_show_detail())
	return c


func _refresh() -> void:
	var lineup: Array = Game.state.lineup
	count_label.text = "出撃 %d / %d" % [lineup.size(), Rules.LINEUP_MAX]
	for gid: String in _cards:
		var c: GradBox = _cards[gid]
		var idx := lineup.find(gid)
		select_border(c, idx >= 0)
		c.get_node("Check").visible = idx >= 0
		var op: Control = c.get_node("Order")
		op.visible = idx >= 0
		(op.get_meta("label") as Label).text = str(idx + 1)
	_show_detail()


func _show_detail() -> void:
	for ch in detail.get_children():
		ch.queue_free()
	var g: Dictionary = Game.repo.golems[_focus]
	var st: Dictionary = Game.state.golems[_focus]
	var lv := int(st["level"])
	var stage := GradBox.new()
	stage.custom_minimum_size = Vector2(0, 190)
	stage.top_color = Color("#3a2b1d")
	stage.bottom_color = Color("#120c07")
	stage.border_width = 0.0
	stage.radius = 12.0
	var img := image(Game.golem_texture(_focus))
	img.position = Vector2(0, 7)
	img.size = Vector2(272, 176)
	stage.add_child(img)
	detail.add_child(stage)
	var nm := HBoxContainer.new()
	nm.alignment = BoxContainer.ALIGNMENT_CENTER
	nm.add_theme_constant_override("separation", 8)
	nm.add_child(UIKit.label(String(g["name"]), 20, UIKit.CREAM, 900))
	var rc := UIKit.label(String(g["rarity"]), 12, Color("#1a1206"), 900)
	var rs := UIKit.pill(Color(RCHIP[g["rarity"]]), 6)
	rs.content_margin_left = 8
	rs.content_margin_right = 8
	rs.content_margin_top = 0
	rs.content_margin_bottom = 0
	var rp := UIKit.panel(rc, rs)
	rp.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	nm.add_child(rp)
	detail.add_child(nm)
	var idx := Game.state.lineup.find(_focus)
	var info := UIKit.label("%s ｜ Lv.%d ｜ %s" % [g["role"], lv, ("出撃 %d番目" % (idx + 1)) if idx >= 0 else "待機中"], 12, UIKit.MUTED, 700)
	info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	detail.add_child(info)
	var role: Dictionary = Game.repo.roles[g["role"]]
	var rows := [
		["HP", "hp", Rules.golem_stat(int(g["hp"]), lv), 8000.0, Color("#c8f09a"), Color("#6fae45")],
		["攻撃", "atk", Rules.golem_stat(int(g["atk"]), lv), 1300.0, Color("#ff9a8a"), Color("#c8453a")],
		["射程", "", float(role["range"]), 150.0, Color("#ffe08a"), Color("#e0a23a")],
	]
	for r: Array in rows:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var icon_path := "res://assets/images/ui/icons/%s.png" % r[1] if String(r[1]) != "" else ""
		var k: Control = UIKit.stat_caption(icon_path, r[0], 13, UIKit.MUTED, 800) if icon_path != "" else UIKit.label(r[0], 13, UIKit.MUTED, 800)
		k.custom_minimum_size = Vector2(70, 0)
		row.add_child(k)
		var bar := UIKit.bar(128.0, 10, float(r[2]) / float(r[3]), r[4], r[5])
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(bar)
		var v := UIKit.label(UIKit.fmt(int(r[2])), 13, UIKit.CREAM, 900)
		v.custom_minimum_size = Vector2(54, 0)
		v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(v)
		detail.add_child(row)
	var cost_parts: Array[String] = []
	for oid: String in g["cost"]:
		cost_parts.append("%s ×%d" % [Game.repo.ores[oid]["name"], int(g["cost"][oid])])
	var cp_row := HBoxContainer.new()
	cp_row.add_theme_constant_override("separation", 4)
	cp_row.add_child(UIKit.label("生成：%s" % " ".join(cost_parts), 12, UIKit.CREAM, 800))
	var ct := UIKit.icon("res://assets/images/ui/icons/gem_ct.png", 17.0)
	if ct:
		ct.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		cp_row.add_child(ct)
	cp_row.add_child(UIKit.label("／ 再生成 %d秒" % int(g["cooldown"]), 12, UIKit.CREAM, 800))
	var cpp := UIKit.panel(cp_row, UIKit.pill(Color(0, 0, 0, 0.55)))
	cpp.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	detail.add_child(cpp)
	var ab := UIKit.label(String(g["ability_text"]), 12, UIKit.CREAM, 800)
	var abs_st := UIKit.pill(Color(1, 1, 1, 0.1))
	abs_st.border_color = Color(1, 1, 1, 0.25)
	abs_st.set_border_width_all(1)
	var abp := UIKit.panel(ab, abs_st)
	abp.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	detail.add_child(abp)
