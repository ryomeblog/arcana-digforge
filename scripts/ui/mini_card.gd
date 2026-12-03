class_name MiniCard
extends Control
## 10連の結果カード。裏面からめくれて、レア度色の枠・立ち絵・星・NEW を見せる。タップで登場演出を再生。

signal tapped

var _back: TextureRect
var _face: Control
var _col := Color.WHITE
var _rank := 0


func setup(gid: String, rar: String, is_new: bool, col: Color, stars: int) -> void:
	_col = col
	_rank = stars - 1
	custom_minimum_size = Vector2(150, 205)
	size = custom_minimum_size
	pivot_offset = size * 0.5
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	if _rank >= 2:  # SR 以上はめくれたら背後が光る
		var glow := GlowSpot.new()
		glow.name = "Glow"
		glow.color = Color(col, 0.0)
		glow.size = size + Vector2(80, 80)
		glow.position = Vector2(-40, -40)
		add_child(glow)
	_back = MenuScreen.image(UIKit.tex("res://assets/images/ui/gacha/card_back.png"))
	_back.size = size
	add_child(_back)
	_face = Control.new()
	_face.size = size
	_face.visible = false
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_face)
	var bg := GradBox.new()
	bg.top_color = Color("#2b2016").lerp(col, 0.4)
	bg.bottom_color = Color("#120c07")
	bg.border_width = 0.0
	bg.radius = 10.0
	bg.position = Vector2(12, 12)
	bg.size = size - Vector2(24, 24)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.add_child(bg)
	var por := MenuScreen.image(Game.golem_texture(gid))
	por.position = Vector2(10, 18)
	por.size = Vector2(130, 130)
	_face.add_child(por)
	var fr := MenuScreen.image(UIKit.tex("res://assets/images/ui/frame_card_%s.png" % rar))
	fr.size = size
	_face.add_child(fr)
	var nm := UIKit.outlined(UIKit.label(String(Game.repo.golems[gid]["name"]), 13, Color.WHITE, 900), Color.BLACK, 4)
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nm.position = Vector2(0, 150)
	nm.size = Vector2(150, 18)
	_face.add_child(nm)
	var st := StarRow.new(stars, 16.0)
	st.alignment = BoxContainer.ALIGNMENT_CENTER
	st.position = Vector2(0, 168)
	st.size = Vector2(150, 18)
	_face.add_child(st)
	if is_new:
		var n := UIKit.label("NEW", 11, Color.WHITE, 900)
		var ns := UIKit.pill(Color("#e0453a"), 6)
		ns.content_margin_left = 6
		ns.content_margin_right = 6
		ns.content_margin_top = 0
		ns.content_margin_bottom = 0
		var np := UIKit.panel(n, ns)
		np.position = Vector2(104, 6)
		_face.add_child(np)


func _light() -> void:
	var g: GlowSpot = get_node_or_null("Glow")
	if g:
		g.create_tween().tween_property(g, "color:a", 0.9 if _rank >= 3 else 0.6, 0.3)


func flip(instant: bool) -> void:
	if instant:
		_back.visible = false
		_face.visible = true
		_light()
		return
	Sfx.play("gacha_card_flip", 1.0 + _rank * 0.05)
	var tw := create_tween()
	tw.tween_property(self, "scale:x", 0.0, 0.1).set_ease(Tween.EASE_IN)
	tw.tween_callback(func() -> void:
		_back.visible = false
		_face.visible = true
		_light())
	tw.tween_property(self, "scale:x", 1.0, 0.12).set_ease(Tween.EASE_OUT)
	if _rank >= 2:
		tw.tween_property(self, "modulate", Color(1.8, 1.6, 1.2), 0.08)
		tw.tween_property(self, "modulate", Color.WHITE, 0.3)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and _face.visible:
		tapped.emit()
