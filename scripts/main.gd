extends Control
## 常駐ウィンドウ（DESIGN 7章）。画面下端に横長で配置し、左70%戦線・右30%採掘・下部メニュー。

const NAV := [["mole", "モグラ"], ["mine", "採掘所"], ["team", "編成"], ["shop", "ショップ"], ["forge", "製作所"],
	["gacha", "ガチャ"], ["fuse", "合成"], ["dex", "図鑑"], ["set", "設定"]]

var menu: MenuWindow
var _stage_btn: Button
var _gold: Label
var _toast: Label
var _toast_t := 0.0
var _slots: HBoxContainer
var _nav_buttons: Dictionary = {}


func _ready() -> void:
	theme = UIKit.theme()
	get_window().min_size = Vector2i(900, 240)
	_build()
	menu = MenuWindow.new()
	menu.visible = false
	add_child(menu)
	apply_window_settings()
	Game.state_changed.connect(_refresh)
	Game.ticked.connect(_on_tick)
	Game.toast.connect(func(t: String) -> void:
		_toast.text = t
		_toast_t = 2.5)
	_refresh()
	_debug_shot()


## 確認用：-- --shot=<dir> [--menu=<screen>] [--tab=<tab>] で画面を保存して終了する
func _debug_shot() -> void:
	var args := {}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else ""
	if not args.has("shot"):
		return
	await get_tree().create_timer(2.5).timeout
	if args.has("menu"):
		_open(args["menu"])
		if args.has("tab"):
			menu.set_tab(args["tab"])
		await get_tree().create_timer(1.0).timeout
		menu.get_texture().get_image().save_png(args["shot"] + "/menu_%s%s.png" % [args["menu"], args.get("tab", "")])
	else:
		get_viewport().get_texture().get_image().save_png(args["shot"] + "/main.png")
	get_tree().quit()


func apply_window_settings() -> void:
	var w := get_window()
	var screen := w.current_screen
	var usable := DisplayServer.screen_get_usable_rect(screen)
	var h := int(Game.state.settings.get("height", 280))
	w.borderless = true
	w.always_on_top = bool(Game.state.settings.get("always_on_top", true))
	w.size = Vector2i(usable.size.x, h)
	w.position = Vector2i(usable.position.x, usable.end.y - h)
	# メニューは常駐ウィンドウのすぐ上に出す
	var mh := mini(560, usable.size.y - h - 16)
	var mw := mini(1080, usable.size.x - 20)
	menu.size = Vector2i(mw, mh)
	menu.position = Vector2i(usable.position.x + (usable.size.x - mw) / 2, usable.end.y - h - mh - 6)
	menu.always_on_top = w.always_on_top


func _build() -> void:
	var bg := ColorRect.new()
	bg.color = Color("#2b2016")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.add_theme_constant_override("separation", 0)
	add_child(col)
	# 上部バー
	var top := PanelContainer.new()
	var ts := UIKit.sb(Color("#30241a"), Color(0, 0, 0, 0.6), 0, 0)
	ts.border_width_bottom = 2
	ts.content_margin_top = 3
	ts.content_margin_bottom = 3
	top.add_theme_stylebox_override("panel", ts)
	col.add_child(top)
	var th := UIKit.hbox(8)
	top.add_child(th)
	th.add_child(UIKit.label("⛏ Arcana Digforge", 15, UIKit.GOLD, true))
	_stage_btn = UIKit.btn("", "wood", func() -> void: _open("stage"))
	th.add_child(_stage_btn)
	_toast = UIKit.label("", 14, UIKit.GOLD, true)
	_toast.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	th.add_child(_toast)
	var gold_chip := PanelContainer.new()
	var gs := UIKit.sb(Color(0, 0, 0, 0.55), Color.BLACK, 1, 999)
	gs.content_margin_top = 1
	gs.content_margin_bottom = 1
	gold_chip.add_theme_stylebox_override("panel", gs)
	var gh := UIKit.hbox(5)
	gh.add_child(UIKit.art("coin", "", 18, 18, {"animated": false}))
	_gold = UIKit.label("0", 14, UIKit.GOLD)
	gh.add_child(_gold)
	gold_chip.add_child(gh)
	th.add_child(gold_chip)
	th.add_child(UIKit.btn("＿", "wood", func() -> void: get_window().mode = Window.MODE_MINIMIZED))
	th.add_child(UIKit.btn("✕", "red", func() -> void: get_tree().root.propagate_notification(NOTIFICATION_WM_CLOSE_REQUEST); get_tree().quit()))
	# 戦線と採掘
	var split := HBoxContainer.new()
	split.add_theme_constant_override("separation", 0)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(split)
	var arena := ArenaView.new()
	arena.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	arena.size_flags_stretch_ratio = 7.0
	split.add_child(arena)
	_slots = UIKit.hbox(4)
	_slots.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_slots.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_slots.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_slots.offset_bottom = -4
	arena.add_child(_slots)
	var sep := ColorRect.new()
	sep.color = Color("#1b140d")
	sep.custom_minimum_size.x = 3
	split.add_child(sep)
	var mine := MineView.new()
	mine.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mine.size_flags_stretch_ratio = 3.0
	mine.open_mine.connect(func() -> void: _open("mine"))
	mine.open_moles.connect(func() -> void: _open("mole"))
	split.add_child(mine)
	# 下部メニュー
	var nav := PanelContainer.new()
	var ns := UIKit.sb(Color("#1d1610"), Color("#4a3826"), 0, 0)
	ns.border_width_top = 2
	ns.content_margin_top = 3
	ns.content_margin_bottom = 3
	nav.add_theme_stylebox_override("panel", ns)
	col.add_child(nav)
	var nh := UIKit.hbox(6)
	nav.add_child(nh)
	var icons := {"mole": ["mole", ""], "mine": ["ore", "O10"], "team": ["golem", "G04"], "shop": ["coin", ""], "forge": ["pickaxe", "P03"],
		"gacha": ["golem", "G27"], "fuse": ["mat", "C32"], "dex": ["golem", "G11"], "set": ["", ""]}
	for n: Array in NAV:
		var key: String = n[0]
		var b := UIKit.card()
		b.custom_minimum_size = Vector2(92, 40)
		var h := UIKit.hbox(3)
		h.set_anchors_preset(Control.PRESET_FULL_RECT)
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		var ic: Array = icons[key]
		if ic[0] != "":
			h.add_child(UIKit.art(ic[0], ic[1], 26, 26, {"animated": false}))
		else:
			h.add_child(UIKit.label("⚙", 18, UIKit.DIM))
		h.add_child(UIKit.label(n[1], 12))
		b.add_child(h)
		b.pressed.connect(func() -> void: _open(key))
		nh.add_child(b)
		_nav_buttons[key] = b


func _open(k: String) -> void:
	menu.open_screen(k)
	_refresh_nav()


func on_menu_closed() -> void:
	_refresh_nav()


func _refresh_nav() -> void:
	for k: String in _nav_buttons:
		var b: Button = _nav_buttons[k]
		var on := menu.visible and menu.screen == k
		var s := UIKit.sb(Color("#5a4430") if on else Color("#3a2b1d"), UIKit.GOLD if on else Color("#5a4430"), 2, 10)
		s.border_width_bottom = 4
		b.add_theme_stylebox_override("normal", s)


func _refresh() -> void:
	var st: Dictionary = Game.repo.stage_list[Game.state.stage_index]
	_stage_btn.text = "🚩 S%d %s ▾" % [Game.state.stage_index + 1, st["name"]]
	_rebuild_slots()
	_refresh_nav()


func _rebuild_slots() -> void:
	for c in _slots.get_children():
		c.queue_free()
	for i in Game.state.lineup.size():
		var sv := SlotView.new()
		sv.gid = Game.state.lineup[i]
		sv.order = i + 1
		sv.custom_minimum_size = Vector2(60, 50)
		sv.clicked.connect(func() -> void: _open("team"))
		_slots.add_child(sv)


func _on_tick() -> void:
	_gold.text = UIKit.fmt(Game.state.gold)


func _process(delta: float) -> void:
	if _toast_t > 0.0:
		_toast_t -= delta
		if _toast_t <= 0.0:
			_toast.text = ""


## レーン下の生成スロット（CTゲージ・費用・資源不足表示）
class SlotView extends Control:
	signal clicked
	var gid := ""
	var order := 1

	func _process(_d: float) -> void:
		queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed:
			clicked.emit()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var ok := Game.battle.can_pay(Game.state, gid)
		var ct := float(Game.battle.cooldowns.get(gid, 0.0))
		var g: Dictionary = Game.repo.golems[gid]
		var ready := ok and ct <= 0.0
		draw_style_box(UIKit.sb(Color("#3a2b1d"), UIKit.GOLD if ready else Color("#6a5034"), 2, 9, 4), r)
		var v: Dictionary = Game.repo.visuals
		var c := Art.col(v["ore_colors"][v["golem_ore"][gid]])
		if not ok:
			c = c.darkened(0.5)
		Art.golem(self, Vector2(17, size.y - 8), 0.62, c, g["role"], 0.0, false)
		var f := UIKit.font()
		var y := 12.0
		for oid: String in g["cost"]:
			var need := int(g["cost"][oid])
			var txt := "%s%d" % [str(Game.repo.ores[oid]["name"]).left(2), need]
			draw_string(f, Vector2(size.x - 4 - f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x, y), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, UIKit.CREAM if Game.state.ore(oid) >= need else UIKit.NG)
			y += 10
		draw_string(f, Vector2(4, size.y - 7), str(order), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, UIKit.GOLD)
		var ratio := 1.0 - ct / float(g["cooldown"])
		draw_rect(Rect2(2, size.y - 5, (size.x - 4) * ratio, 3), Color("#7fd0ff"))
