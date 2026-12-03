extends MenuScreen
## ステージ選択（docs/design/Stage.dc.html）。タップで出撃先を選択。戦闘中は次の周回から切り替わる。

var cards: Array = []


func title() -> String:
	return "ステージ選択"


func subtitle() -> String:
	return "タップで出撃先を選択。戦闘中は次の周回から切り替わります"


func build_body(b: Control) -> void:
	var w := well(Rect2(0, 0, b.size.x, b.size.y))
	b.add_child(w)
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	grid.position = Vector2(12, 12)
	grid.size = Vector2(w.size.x - 24, w.size.y - 24)
	w.add_child(grid)
	for st: Dictionary in Game.repo.stage_list:
		var c := _card(st)
		cards.append(c)
		grid.add_child(c)
	grid.add_child(_rest_card())
	_refresh()
	Game.state_changed.connect(_refresh)


func _card(st: Dictionary) -> GradBox:
	var i := int(st["index"]) - 1
	var sid := String(st["id"])
	var c := GradBox.new()
	c.top_color = Color("#2b2016")
	c.bottom_color = Color("#2b2016")
	c.radius = 12.0
	c.custom_minimum_size = Vector2(0, 166)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.clip_contents = true
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var bg := image(UIKit.tex("res://assets/images/bg/stage/%s_far.png" % sid), true)
	bg.name = "Bg"
	c.add_child(bg)
	var base := image(UIKit.tex("res://assets/images/bases/enemy_%s_normal.png" % sid))
	base.name = "Base"
	c.add_child(base)
	var no := UIKit.outlined(UIKit.label("S%d" % (i + 1), 20, Color.WHITE, 900), Color.BLACK, 6)
	no.position = Vector2(8, 4)
	c.add_child(no)
	var lock := LockIcon.new(34.0)
	lock.name = "Lock"
	c.add_child(lock)
	var foot := GradBox.new()
	foot.top_color = Color("#3a2b1d")
	foot.bottom_color = Color("#241a12")
	foot.border_width = 0.0
	foot.radius = 0.0
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(foot)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.position = Vector2(10, 6)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.add_child(v)
	v.add_child(UIKit.label(String(st["name"]), 14, UIKit.CREAM, 900))
	var sub := UIKit.label("", 11, UIKit.MUTED, 700)
	sub.name = "Sub"
	v.add_child(sub)
	c.set_meta("sub", sub)
	c.set_meta("index", i)
	c.resized.connect(func() -> void:
		bg.position = Vector2(2, 2)
		bg.size = Vector2(c.size.x - 4, 110)
		base.position = Vector2(6, 22)
		base.size = Vector2(60, 88)
		lock.position = Vector2((c.size.x - 34) * 0.5, 34)
		lock.size = Vector2(34, 40)
		foot.position = Vector2(2, c.size.y - 56)
		foot.size = Vector2(c.size.x - 4, 54))
	c.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			if i > Game.state.cleared:
				Toast.show_text("S%d をクリアすると解放されます" % i, UIKit.RED)
				return
			var was_rest := Game.state.stage_mode == "rest"
			Game.select_stage(i)
			Toast.show_text(("S%d %s に出撃します" if was_rest else "次の周回から S%d %s に出撃します") % [i + 1, st["name"]]))
	return c


var rest_card: GradBox


func _rest_card() -> GradBox:
	## 非戦闘の休憩所（SPEC 4.5）。選ぶと戦闘の進み具合を捨てて切り替える
	var c := GradBox.new()
	c.top_color = Color("#2b2016")
	c.bottom_color = Color("#2b2016")
	c.radius = 12.0
	c.custom_minimum_size = Vector2(0, 166)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.clip_contents = true
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var bg := image(UIKit.tex("res://assets/images/bg/stage/REST_far.png"), true)
	c.add_child(bg)
	var lodge := image(UIKit.tex("res://assets/images/bases/lodge.png"))
	c.add_child(lodge)
	c.add_child(UIKit.outlined(UIKit.label("休", 20, Color.WHITE, 900), Color.BLACK, 6))
	c.get_child(2).position = Vector2(8, 4)
	var foot := GradBox.new()
	foot.top_color = Color("#3a2b1d")
	foot.bottom_color = Color("#241a12")
	foot.border_width = 0.0
	foot.radius = 0.0
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(foot)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.position = Vector2(10, 6)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(UIKit.label("モグラの休憩所", 14, UIKit.CREAM, 900))
	v.add_child(UIKit.label("非戦闘ステージ（モグラが休憩）", 11, Color("#9fe0ff"), 700))
	foot.add_child(v)
	c.resized.connect(func() -> void:
		bg.position = Vector2(2, 2)
		bg.size = Vector2(c.size.x - 4, 110)
		lodge.position = Vector2(6, 22)
		lodge.size = Vector2(60, 88)
		foot.position = Vector2(2, c.size.y - 56)
		foot.size = Vector2(c.size.x - 4, 54))
	c.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			if Game.state.stage_mode != "rest":
				Game.enter_rest()
				Toast.show_text("休憩所に切り替えました。戦闘の進み具合は持ち越しません", Color("#9fe0ff")))
	rest_card = c
	return c


func _refresh() -> void:
	var in_rest := Game.state.stage_mode == "rest"
	if rest_card:
		rest_card.border_color = Color("#9fe0ff") if in_rest else Color("#3a8fd0")
		rest_card.border_width = 3.0 if in_rest else 2.0
		rest_card.glow_color = Color(0.6, 0.88, 1.0, 0.5) if in_rest else Color(0, 0, 0, 0)
	var cur := Game.state.stage_index
	var pend := Game.battle.pending_stage
	for c: GradBox in cards:
		var i := int(c.get_meta("index"))
		var st: Dictionary = Game.repo.stage_list[i]
		var locked := i > Game.state.cleared
		var dim := Color(0.4, 0.38, 0.36) if locked else Color.WHITE
		c.get_node("Bg").modulate = dim
		c.get_node("Base").modulate = dim
		c.get_node("Lock").visible = locked
		var sel := (pend if pend >= 0 else cur) == i and not in_rest
		select_border(c, sel)
		var sub: Label = c.get_meta("sub")
		if locked:
			sub.text = "S%d クリアで解放" % i
			sub.add_theme_color_override("font_color", UIKit.MUTED)
		else:
			sub.text = "報酬 %sG" % UIKit.fmt(int(st["gold"]))
			if i == cur and not in_rest:
				sub.text += "　出撃中"
			elif i == pend:
				sub.text += "　次の周回から"
			if i < Game.state.cleared:
				sub.text += "　CLEAR"
			sub.add_theme_color_override("font_color", UIKit.GREEN if sel else UIKit.MUTED)
