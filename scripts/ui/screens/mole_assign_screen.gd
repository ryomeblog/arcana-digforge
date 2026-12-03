extends MenuScreen
## モグラの配置（docs/design/MoleAssign.dc.html）。上に4つの穴（採掘中）、下に休憩小屋のベンチ（お休み中）。
## モグラをタップ → 入れ替えたい場所をタップ。穴にいない子は休んで体力を回復する。

var holes_row: HBoxContainer
var bench_row: HBoxContainer
var _picked := -1


func title() -> String:
	return "モグラの配置"


func subtitle() -> String:
	return "モグラをタップ → 入れ替えたい場所をタップ。穴にいない子は休んで体力を回復します"


func header_extra(row: HBoxContainer) -> void:
	var auto := GameButton.make("おまかせ（体力の多い順）", {"top": Color("#9fe0ff"), "bottom": Color("#3a8fd0"), "border": Color("#2f5d8a"), "color": Color.WHITE, "radius": 16.0, "font_size": 13, "weight": 900})
	auto.custom_minimum_size = Vector2(0, 34)
	auto.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	auto.pressed.connect(_auto)
	row.add_child(auto)


func build_body(b: Control) -> void:
	var top := GradBox.new()
	top.top_color = UIKit.DARK
	top.bottom_color = UIKit.DARK
	top.border_width = 0.0
	top.radius = 14.0
	top.clip_contents = true
	top.size = Vector2(b.size.x, 300)
	b.add_child(top)
	var bg := image(UIKit.tex("res://assets/images/bg/mine/%s.png" % Game.state.mine_id), true)
	bg.size = top.size
	bg.name = "MineBg"
	top.add_child(bg)
	var shade := GradBox.new()
	shade.top_color = Color(0.04, 0.03, 0.02, 0.15)
	shade.bottom_color = Color(0.04, 0.03, 0.02, 0.55)
	shade.border_width = 0.0
	shade.radius = 0.0
	shade.size = top.size
	top.add_child(shade)
	var tl := UIKit.label("", 13, UIKit.CREAM, 900)
	tl.name = "TopLabel"
	var tp := UIKit.panel(tl, UIKit.pill(Color(0, 0, 0, 0.72)))
	tp.position = Vector2(12, 10)
	top.add_child(tp)
	holes_row = HBoxContainer.new()
	holes_row.position = Vector2(12, 46)
	holes_row.size = Vector2(b.size.x - 24, 244)
	holes_row.add_theme_constant_override("separation", 10)
	top.add_child(holes_row)
	var bottom := GradBox.new()
	bottom.top_color = UIKit.DARK
	bottom.bottom_color = UIKit.DARK
	bottom.border_width = 0.0
	bottom.radius = 14.0
	bottom.clip_contents = true
	bottom.position = Vector2(0, 310)
	bottom.size = Vector2(b.size.x, b.size.y - 310)
	b.add_child(bottom)
	var rbg := image(UIKit.tex("res://assets/images/bg/stage/REST_far.png"), true)
	rbg.size = bottom.size
	bottom.add_child(rbg)
	var rshade := GradBox.new()
	rshade.top_color = Color(0.04, 0.03, 0.02, 0.55)
	rshade.bottom_color = Color(0.04, 0.03, 0.02, 0.55)
	rshade.border_width = 0.0
	rshade.radius = 0.0
	rshade.size = bottom.size
	bottom.add_child(rshade)
	var lodge := image(UIKit.tex("res://assets/images/bases/lodge.png"))
	lodge.position = Vector2(6, -10)
	lodge.size = Vector2(170, bottom.size.y + 10)
	bottom.add_child(lodge)
	var bl := UIKit.label("お休み中 ｜ 自然回復 毎秒 1/600", 13, UIKit.CREAM, 900)
	var bp := UIKit.panel(bl, UIKit.pill(Color(0, 0, 0, 0.72)))
	bp.position = Vector2(14, 10)
	bottom.add_child(bp)
	bench_row = HBoxContainer.new()
	bench_row.position = Vector2(190, 46)
	bench_row.size = Vector2(bottom.size.x - 202, bottom.size.y - 56)
	bench_row.add_theme_constant_override("separation", 10)
	bottom.add_child(bench_row)
	_refresh()
	Game.state_changed.connect(_refresh)


func _refresh() -> void:
	var s := Game.state
	for c in holes_row.get_children():
		c.queue_free()
	for c in bench_row.get_children():
		c.queue_free()
	var digging: Array = []
	var resting: Array = []
	for i in s.moles.size():
		(digging if s.moles[i]["digging"] else resting).append(i)
	var tl: Label = holes_row.get_parent().find_child("TopLabel", true, false)
	if tl:
		tl.text = "採掘中 %d / %d ｜ %s" % [digging.size(), Rules.DIG_SPOTS, Game.repo.mines[s.mine_id]["name"]]
	for k in Rules.DIG_SPOTS:
		holes_row.add_child(_hole(k, digging[k] if k < digging.size() else -1))
	for k in Rules.MAX_MOLES - Rules.DIG_SPOTS:
		var i: int = resting[k] if k < resting.size() else -1
		bench_row.add_child(_bench(i, s.moles.size() + (k - resting.size())))


func _ratio(i: int) -> float:
	var m: Dictionary = Game.state.moles[i]
	return float(m["stamina"]) / Rules.stamina_max(int(m["level"]), int(m["rebirth"]))


func _hole(k: int, i: int) -> Control:
	var c := GradBox.new()
	c.top_color = Color(0, 0, 0, 0.0)
	c.bottom_color = Color(0, 0, 0, 0.55)
	c.border_color = Color(1, 1, 1, 0.12)
	c.radius = 14.0
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.custom_minimum_size = Vector2(0, 236)
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	if i >= 0 and i == _picked:
		select_border(c, true)
	var no := UIKit.label("穴 %d" % (k + 1), 12, Color("#e2bb62"), 900)
	no.position = Vector2(10, 6)
	c.add_child(no)
	if i >= 0:
		var m: Dictionary = Game.state.moles[i]
		var img := image(Game.mole_texture(int(m["look"])))
		img.size = Vector2(150, 150)
		c.add_child(img)
		var ratio := _ratio(i)
		var info := VBoxContainer.new()
		info.add_theme_constant_override("separation", 3)
		var top := HBoxContainer.new()
		var nm := UIKit.label(Game.mole_name(int(m["look"])), 13, UIKit.CREAM, 900)
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		top.add_child(nm)
		top.add_child(UIKit.label("Lv.%d ｜ %.2f回/秒" % [int(m["level"]), Game.mining.effective_speed(Game.state, m)], 10, UIKit.MUTED, 800))
		info.add_child(top)
		var col_t := Color("#c8f09a") if ratio >= 0.6 else (Color("#ffe08a") if ratio >= 0.4 else Color("#ff9a8a"))
		var col_b := Color("#6fae45") if ratio >= 0.6 else (Color("#e0a23a") if ratio >= 0.4 else Color("#c8453a"))
		info.add_child(UIKit.bar(200, 7, ratio, col_t, col_b))
		var note := "つかれ気味：採掘が遅くなっています" if ratio < 0.4 else "体力 %d%% ｜ %s" % [int(ratio * 100), Rules.fatigue_label(ratio)]
		info.add_child(UIKit.label(note, 10, UIKit.RED if ratio < 0.4 else UIKit.MUTED, 800))
		var st := UIKit.pill(Color(0.04, 0.03, 0.02, 0.85), 10)
		st.content_margin_left = 8
		st.content_margin_right = 8
		st.content_margin_top = 4
		st.content_margin_bottom = 4
		var ip := UIKit.panel(info, st)
		c.add_child(ip)
		c.resized.connect(func() -> void:
			img.position = Vector2((c.size.x - 150) * 0.5, 22)
			ip.position = Vector2(8, c.size.y - 66)
			ip.size = Vector2(c.size.x - 16, 58))
	else:
		var e := UIKit.label("空き", 14, UIKit.MUTED, 900)
		e.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(e)
		c.resized.connect(func() -> void:
			e.position = Vector2(0, c.size.y * 0.5 - 10)
			e.size = Vector2(c.size.x, 20))
	c.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			_tap(i, true))
	return c


func _bench(i: int, slot_index: int) -> Control:
	var c := GradBox.new()
	c.top_color = Color(0.04, 0.03, 0.02, 0.7)
	c.bottom_color = Color(0.04, 0.03, 0.02, 0.7)
	c.border_color = Color(1, 1, 1, 0.12)
	c.radius = 14.0
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.clip_contents = true
	if i >= 0:
		c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		if i == _picked:
			select_border(c, true)
		else:
			c.border_color = Color("#ffd45c")
			c.border_width = 2.0
		var m: Dictionary = Game.state.moles[i]
		var img := image(Game.mole_texture(int(m["look"])))
		img.size = Vector2(104, 104)
		c.add_child(img)
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 2)
		v.add_child(UIKit.label(Game.mole_name(int(m["look"])), 15, UIKit.CREAM, 900))
		v.add_child(UIKit.label("Lv.%d ｜ 休憩中" % int(m["level"]), 11, Color("#9fe0ff"), 800))
		var ratio := _ratio(i)
		v.add_child(UIKit.bar(100, 7, ratio, Color("#7fd0ff"), Color("#c8f0ff")))
		var hmax := Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
		var remain := (1.0 - ratio) * hmax / (hmax / 600.0) / 60.0
		v.add_child(UIKit.label("満タンまで 約%d分" % ceili(remain) if ratio < 0.999 else "満タン", 10, Color("#9fe0ff"), 800))
		c.add_child(v)
		c.resized.connect(func() -> void:
			img.position = Vector2(6, c.size.y - 104)
			v.position = Vector2(112, 14)
			v.size = Vector2(c.size.x - 118, 80))
		c.gui_input.connect(func(ev: InputEvent) -> void:
			if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
				_tap(i, false))
	elif slot_index < Rules.MAX_MOLES:
		var slot: Dictionary = Game.repo.mole_slots[slot_index]
		var img := image(Game.mole_texture(slot_index))
		img.size = Vector2(104, 104)
		img.modulate = Color(0, 0, 0, 0.5)
		c.add_child(img)
		var lock := LockIcon.new(26.0)
		c.add_child(lock)
		var v := VBoxContainer.new()
		v.add_child(UIKit.label(Game.mole_name(slot_index), 15, UIKit.CREAM, 900))
		var rb := int(slot["req_rebirth"])
		v.add_child(UIKit.label(("転生%d回・Lv.%d" % [rb, int(slot["req_level"])]) if rb > 0 else "Lv.%d" % int(slot["req_level"]), 11, Color("#8c7b5e"), 800))
		c.add_child(v)
		c.resized.connect(func() -> void:
			img.position = Vector2(6, c.size.y - 104)
			lock.position = Vector2(44, c.size.y - 76)
			v.position = Vector2(112, 14))
	return c


func _tap(i: int, in_hole: bool) -> void:
	var s := Game.state
	if _picked < 0:
		if i >= 0:
			_picked = i
			_refresh()
		return
	var a := _picked
	_picked = -1
	if i == a:
		_refresh()
		return
	var a_dig: bool = s.moles[a]["digging"]
	if i < 0:
		# 空き場所へ移動
		if in_hole != a_dig:
			var err := Game.set_digging(a, in_hole)
			if err != "":
				Toast.show_text(err, UIKit.RED)
		_refresh()
		return
	var b_dig: bool = s.moles[i]["digging"]
	if a_dig != b_dig:
		# 穴とベンチで入れ替え（先に休ませてから入れると4体上限に当たらない）
		var off := a if a_dig else i
		var on := i if a_dig else a
		Game.set_digging(off, false)
		Game.set_digging(on, true)
		Sfx.play("equip")
	_refresh()


func _auto() -> void:
	## 体力の割合が高い順に4体を穴へ
	var s := Game.state
	var order := range(s.moles.size())
	order.sort_custom(func(a: int, b: int) -> bool: return _ratio(a) > _ratio(b))
	for i in s.moles.size():
		Game.set_digging(i, false)
	for k in mini(Rules.DIG_SPOTS, order.size()):
		Game.set_digging(order[k], true)
	Sfx.play("equip")
	Toast.show_text("体力の多い順に配置しました", UIKit.GOLD)
