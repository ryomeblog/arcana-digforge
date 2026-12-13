class_name RebirthDialog
extends Control
## 転生の確認（docs/design/Rebirth.dc.html）。魔法陣の中で光るモグラ、転生回数の宝珠、変化の一覧、必要なもの。
## 「転生する」で Game.rebirth を実行し、光の柱とジングルで祝う。

signal finished

var mole_index := 0


func open_on(parent: Control, index: int) -> void:
	mole_index = index
	size = parent.size
	parent.add_child(self)
	_build()


func _build() -> void:
	var s := Game.state
	var m: Dictionary = s.moles[mole_index]
	var lv := int(m["level"])
	var rb := int(m["rebirth"])
	var nrb := rb + 1
	var bg := GradBox.new()
	bg.top_color = Color("#3a2a5a")
	bg.bottom_color = Color("#0c0814")
	bg.border_color = UIKit.GOLD_DARK
	bg.border_width = 3.0
	bg.radius = 18.0
	bg.size = size
	add_child(bg)
	var circle := MagicCircle.new()
	circle.size = Vector2(560, 560)
	circle.position = Vector2(50, -50)
	add_child(circle)
	var glow := GlowSpot.new()
	glow.color = Color(1.0, 0.95, 0.8, 0.55)
	glow.size = Vector2(380, 380)
	glow.position = Vector2(140, 40)
	add_child(glow)
	var img := MenuScreen.image(Game.mole_texture(int(m["look"])))
	img.size = Vector2(330, 330)
	img.position = Vector2(165, 50)
	add_child(img)
	var orbs := HBoxContainer.new()
	orbs.add_theme_constant_override("separation", 10)
	orbs.position = Vector2(230, 470)
	for k in 5:
		var o := Orb.new(k < mini(nrb, 5))
		orbs.add_child(o)
	add_child(orbs)
	var cnt := UIKit.label("転生 %d回 → %d回" % [rb, nrb], 18, Color("#d8c8ff"), 900)
	cnt.position = Vector2(220, 500)
	add_child(cnt)
	var panel := GradBox.new()
	panel.top_color = Color("#33251a")
	panel.bottom_color = Color("#1f160e")
	panel.border_color = UIKit.GOLD_DARK
	panel.border_width = 3.0
	panel.radius = 18.0
	panel.position = Vector2(size.x - 510, 30)
	panel.size = Vector2(480, size.y - 60)
	add_child(panel)
	var v := VBoxContainer.new()
	v.position = Vector2(20, 18)
	v.size = panel.size - Vector2(40, 36)
	v.add_theme_constant_override("separation", 10)
	panel.add_child(v)
	var plaque := GradBox.new()
	plaque.top_color = Color("#ffe7a3")
	plaque.bottom_color = Color("#d9a843")
	plaque.border_color = Color("#7d5c25")
	plaque.radius = 10.0
	plaque.lip = 3.0
	var pl := UIKit.label("%sを転生させる" % Game.mole_name(int(m["look"])), 19, Color("#3a2405"), 900)
	pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pl.set_anchors_preset(Control.PRESET_FULL_RECT)
	pl.offset_bottom = -3
	plaque.add_child(pl)
	plaque.custom_minimum_size = Vector2(pl.get_minimum_size().x + 44, 38)
	plaque.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(plaque)
	var note := UIKit.label("レベルは 1 に戻りますが、採掘の素質が一段上がります。装備・強化・持ち物はそのまま。体力は新しい最大値で全回復します。", 12, UIKit.MUTED, 700)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.custom_minimum_size = Vector2(440, 0)
	v.add_child(note)
	var rows := [
		["レベル", "Lv.%d" % maxi(lv, Rules.MAX_LEVEL), "Lv.1", false],
		["基礎の採掘速度", "%.2f回/秒" % (Rules.BASE_SPEED + 0.01 * rb), "%.2f回/秒" % (Rules.BASE_SPEED + 0.01 * nrb), true],
		["レベルごとの伸び", "+%d%%" % (2 * rb), "+%d%%" % (2 * nrb), true],
		["最大体力（採掘できる時間）", "×%.2f" % (1.0 + 0.03 * rb), "×%.2f" % (1.0 + 0.03 * nrb), true],
	]
	for r: Array in rows:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var k := UIKit.label(r[0], 13, UIKit.MUTED, 800)
		k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(k)
		row.add_child(UIKit.label(r[1], 13, UIKit.MUTED, 800))
		var col := UIKit.GREEN if r[3] else Color("#ff9a8a")
		row.add_child(UIKit.label("→", 13, col, 900))
		var b := UIKit.label(r[2], 15, col, 900)
		b.custom_minimum_size = Vector2(80, 0)
		b.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(b)
		var st := UIKit.pill(Color(1, 1, 1, 0.06), 10)
		st.content_margin_left = 12
		st.content_margin_right = 12
		st.content_margin_top = 7
		st.content_margin_bottom = 7
		v.add_child(UIKit.panel(row, st))
	v.add_child(UIKit.label("必要なもの", 12, Color("#e2bb62"), 900))
	var need := HBoxContainer.new()
	need.add_theme_constant_override("separation", 8)
	var mats := Rules.rebirth_materials(nrb)
	var ok := s.gold >= Rules.rebirth_gold(nrb)
	for k2: String in mats:
		ok = ok and s.mat(k2) >= int(mats[k2])
		need.add_child(_need(Game.material_texture(k2), Game.item_name(k2), s.mat(k2), int(mats[k2])))
	need.add_child(_need(UIKit.tex("res://assets/images/ui/coin.png"), "ゴールド", s.gold, Rules.rebirth_gold(nrb)))
	v.add_child(need)
	if lv < Rules.MAX_LEVEL:
		v.add_child(UIKit.label("Lv.%d になると転生できます（いま Lv.%d）" % [Rules.MAX_LEVEL, lv], 13, UIKit.RED, 900))
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(sp)
	var btns := HBoxContainer.new()
	btns.add_theme_constant_override("separation", 10)
	var cancel := GameButton.make("やめる", UIKit.BTN_BROWN.merged({"radius": 14.0, "font_size": 17, "weight": 900, "lip": 5.0}))
	cancel.custom_minimum_size = Vector2(150, 56)
	cancel.pressed.connect(func() -> void:
		finished.emit()
		queue_free())
	btns.add_child(cancel)
	var go := GameButton.make("転生する", {"top": Color("#ffe7a3"), "bottom": Color("#b28aff"), "border": Color("#3a1f6e"), "color": Color.WHITE, "radius": 14.0, "font_size": 21, "weight": 900, "lip": 5.0, "shadow": Color("#3a1f6e")})
	go.custom_minimum_size = Vector2(0, 56)
	go.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	go.glow_color = Color(1.0, 0.83, 0.36, 0.55)
	if not ok or lv < Rules.MAX_LEVEL:
		go.modulate = Color(0.6, 0.6, 0.6)
	go.pressed.connect(func() -> void: _do(img))
	btns.add_child(go)
	v.add_child(btns)


func _need(icon: Texture2D, name: String, have: int, need_n: int) -> Control:
	var ok := have >= need_n
	var box := GradBox.new()
	box.top_color = Color(0.04, 0.03, 0.02, 0.8)
	box.bottom_color = Color(0.04, 0.03, 0.02, 0.8)
	box.border_color = Color("#4f9a3b") if ok else Color("#a8453a")
	box.radius = 12.0
	box.custom_minimum_size = Vector2(212, 58)
	var row := HBoxContainer.new()
	row.position = Vector2(8, 6)
	row.add_theme_constant_override("separation", 8)
	var ic := MenuScreen.image(icon)
	ic.custom_minimum_size = Vector2(44, 44)
	row.add_child(ic)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.add_child(UIKit.label(name, 11, UIKit.MUTED, 800))
	var h := HBoxContainer.new()
	h.add_child(UIKit.label(UIKit.fmt(have), 15, UIKit.GREEN if ok else UIKit.RED, 900))
	h.add_child(UIKit.label(" / %s" % UIKit.fmt(need_n), 15, UIKit.CREAM, 900))
	v.add_child(h)
	row.add_child(v)
	box.add_child(row)
	return box


func _do(img: Control) -> void:
	var err := Game.rebirth(mole_index)
	if err != "":
		Toast.show_text(err, UIKit.RED)
		return
	Sfx.play("rebirth")
	Sfx.play("jingle_rebirth", 1.0, 0.8)
	SpriteSheetFx.spawn(self, "rebirth", img.position + img.size * 0.5, 430.0, 1.2)
	var pillar := ColorRect.new()
	pillar.color = Color(1.0, 0.95, 0.75, 0.0)
	pillar.position = Vector2(img.position.x + 95, 0)
	pillar.size = Vector2(140, size.y)
	add_child(pillar)
	var tw := create_tween()
	tw.tween_property(pillar, "color:a", 0.85, 0.25)
	tw.parallel().tween_property(img, "modulate", Color(3, 3, 3, 1), 0.25)
	tw.tween_property(pillar, "color:a", 0.0, 0.6)
	tw.parallel().tween_property(img, "modulate", Color.WHITE, 0.6)
	tw.tween_interval(0.6)
	tw.tween_callback(func() -> void:
		Toast.show_text("転生しました！ 採掘の素質が上がりました", UIKit.GOLD)
		finished.emit()
		queue_free())


class Orb:
	extends Control
	var lit := false

	func _init(on: bool) -> void:
		lit = on
		custom_minimum_size = Vector2(18, 18)

	func _draw() -> void:
		var c := size * 0.5
		if lit:
			draw_circle(c, 9.0, Color(1.0, 0.83, 0.36, 0.35))
			draw_circle(c, 7.0, Color("#ffd45c"))
			draw_circle(c - Vector2(2, 2), 3.0, Color("#fff6d0"))
		else:
			draw_circle(c, 8.0, Color("#2a2036"))
			draw_arc(c, 8.0, 0, TAU, 24, Color("#5a4a70"), 2.0, true)
