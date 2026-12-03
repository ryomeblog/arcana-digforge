extends MenuScreen
## 設定（docs/design/Settings.dc.html）。左に案内役のハナ、右に4つのグループ（ウィンドウ・サウンド・表示・データ）。

var groups: GridContainer
var _reset_step := 0


func title() -> String:
	return "設定"


func build_body(b: Control) -> void:
	var guide := GradBox.new()
	guide.top_color = Color("#3a2b1d")
	guide.bottom_color = UIKit.DARK
	guide.border_width = 0.0
	guide.radius = 14.0
	guide.inner_shadow = true
	guide.size = Vector2(260, b.size.y)
	b.add_child(guide)
	var spot := GlowSpot.new()
	spot.color = Color(1.0, 0.9, 0.64, 0.25)
	spot.size = Vector2(260, 360)
	spot.position = Vector2(0, 60)
	guide.add_child(spot)
	var hana := image(Game.mole_texture(3))
	hana.position = Vector2(15, b.size.y - 60 - 230)
	hana.size = Vector2(230, 230)
	guide.add_child(hana)
	var bub := UIKit.label("音量や表示は、作業のじゃまにならないように調整してね。", 13, Color("#3a2405"), 800)
	bub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	bub.custom_minimum_size = Vector2(208, 0)
	var bs := UIKit.pill(UIKit.CREAM, 12)
	bs.content_margin_left = 12
	bs.content_margin_right = 12
	bs.content_margin_top = 10
	bs.content_margin_bottom = 10
	var bp := UIKit.panel(bub, bs)
	bp.position = Vector2(14, 16)
	guide.add_child(bp)
	var vs := String(ProjectSettings.get_setting("application/config/version", ""))
	var ver := UIKit.label("Ver %s" % (vs if vs != "" else "0.1.0"), 11, UIKit.MUTED, 700)
	ver.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ver.position = Vector2(0, b.size.y - 30)
	ver.size = Vector2(260, 16)
	guide.add_child(ver)
	groups = GridContainer.new()
	groups.columns = 2
	groups.position = Vector2(272, 0)
	groups.size = Vector2(b.size.x - 272, b.size.y)
	groups.add_theme_constant_override("h_separation", 12)
	groups.add_theme_constant_override("v_separation", 12)
	b.add_child(groups)
	_build()


func _build() -> void:
	for c in groups.get_children():
		c.queue_free()
	var st := Game.state.settings
	_group("ウィンドウ", [
		_switch("常に最前面", "他のウィンドウより手前に表示", bool(st.get("always_on_top", true)), func(v: bool) -> void:
			Game.set_setting("always_on_top", v)
			get_tree().root.get_window().always_on_top = v),
		_slider("ウィンドウの高さ", "画面下端に常駐する帯の高さ", float(st.get("height", 280)), 240.0, 420.0, "%dpx", func(v: float) -> void:
			Game.set_setting("height", int(v))
			MainWindowPlacer.apply()),
	])
	_group("サウンド", [
		_slider("BGM", "ステージ・ボス・休憩所の曲", float(st.get("bgm", 30)), 0.0, 100.0, "%d%%", func(v: float) -> void: Game.set_setting("bgm", int(v))),
		_slider("効果音", "採掘・攻撃・ガチャなど", float(st.get("se", 50)), 0.0, 100.0, "%d%%", func(v: float) -> void: Game.set_setting("se", int(v))),
		_switch("最小化中は消音", "バックグラウンドでは鳴らさない", bool(st.get("mute_minimized", true)), func(v: bool) -> void: Game.set_setting("mute_minimized", v)),
	])
	_group("表示・演出", [
		_choice("描画FPS", "低いほど省電力", ["30", "60"], str(st.get("fps", 30)), func(v: String) -> void:
			Game.set_setting("fps", int(v))
			Engine.max_fps = int(v)),
		_switch("ダメージ数字", "戦闘中に数値を表示", bool(st.get("damage_numbers", true)), func(v: bool) -> void: Game.set_setting("damage_numbers", v)),
		_choice("ガチャ演出", "スキップの既定", ["すべて見る", "高レアのみ"], String(st.get("gacha_skip", "すべて見る")), func(v: String) -> void: Game.set_setting("gacha_skip", v)),
	])
	_group("データ", [
		_switch("自動セーブ", "30秒ごと＋購入・報酬・合成の直後", true, func(_v: bool) -> void: Toast.show_text("自動セーブは常にオンです")),
		_action("バックアップ", "直前の正常なセーブから復元", "復元する", func() -> void: Toast.show_text("次回の起動時に、壊れたセーブは自動でバックアップから復元されます")),
		_action("はじめから", "セーブを消して最初から（2回確認）", "リセット", func() -> void:
			_reset_step += 1
			if _reset_step == 1:
				Toast.show_text("本当に消しますか？ もう一度押すとリセットします", UIKit.RED)
			else:
				SaveService.delete_all()
				Toast.show_text("セーブを消しました。再起動すると最初から始まります", UIKit.RED)),
	])


func _group(title_text: String, rows: Array) -> void:
	var w := GradBox.new()
	w.top_color = Color(0.04, 0.027, 0.016, 0.75)
	w.bottom_color = Color(0.04, 0.027, 0.016, 0.75)
	w.border_width = 0.0
	w.radius = 14.0
	w.inner_shadow = true
	w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	w.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.position = Vector2(14, 12)
	w.resized.connect(func() -> void: v.size = w.size - Vector2(28, 24))
	w.add_child(v)
	v.add_child(UIKit.label(title_text, 14, Color("#e2bb62"), 900))
	for r: Control in rows:
		v.add_child(r)
	groups.add_child(w)


func _row(label: String, desc: String, ctrl: Control) -> Control:
	var bg := GradBox.new()
	bg.top_color = Color(1, 1, 1, 0.05)
	bg.bottom_color = Color(1, 1, 1, 0.05)
	bg.border_width = 0.0
	bg.radius = 12.0
	bg.custom_minimum_size = Vector2(0, 52)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	h.position = Vector2(12, 0)
	bg.resized.connect(func() -> void: h.size = Vector2(bg.size.x - 24, bg.size.y))
	bg.add_child(h)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 0)
	v.add_child(UIKit.label(label, 14, UIKit.CREAM, 900))
	v.add_child(UIKit.label(desc, 11, UIKit.MUTED, 700))
	h.add_child(v)
	ctrl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(ctrl)
	return bg


func _switch(label: String, desc: String, on: bool, cb: Callable) -> Control:
	var sw := ToggleSwitch.new()
	sw.on = on
	sw.toggled.connect(cb)
	return _row(label, desc, sw)


func _slider(label: String, desc: String, value: float, lo: float, hi: float, fmt_s: String, cb: Callable) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	var s := GoldSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.value = value
	s.custom_minimum_size = Vector2(150, 24)
	var l := UIKit.label(fmt_s % int(value), 13, UIKit.CREAM, 900)
	l.custom_minimum_size = Vector2(48, 0)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	s.changed_value.connect(func(v: float) -> void: l.text = fmt_s % int(v))
	s.committed.connect(cb)
	h.add_child(s)
	h.add_child(l)
	return _row(label, desc, h)


func _choice(label: String, desc: String, options: Array, cur: String, cb: Callable) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	for o: String in options:
		var b := chip(o, o == cur)
		b.custom_minimum_size = Vector2(0, 32)
		b.pressed.connect(func() -> void:
			cb.call(o)
			_build())
		h.add_child(b)
	return _row(label, desc, h)


func _action(label: String, desc: String, button: String, cb: Callable) -> Control:
	var b := chip(button, false)
	b.custom_minimum_size = Vector2(0, 32)
	b.pressed.connect(cb)
	return _row(label, desc, b)
