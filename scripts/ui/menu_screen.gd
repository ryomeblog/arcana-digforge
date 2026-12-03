class_name MenuScreen
extends Control
## メニュー画面の共通枠（カンプの 1160×640：金の縁、上部 56px のヘッダーに金の札・説明・閉じる）。
## 派生クラスは title() / subtitle() / build_body(body) / header_extra(row) を実装する。

signal closed

const W := 1160.0
const H := 640.0

var body: Control
var header_row: HBoxContainer


func title() -> String:
	return ""


func subtitle() -> String:
	return ""


func build_body(_body: Control) -> void:
	pass


func header_extra(_row: HBoxContainer) -> void:
	pass


func _ready() -> void:
	size = Vector2(W, H)
	var frame := GradBox.new()
	frame.top_color = Color("#33251a")
	frame.bottom_color = Color("#1f160e")
	frame.border_color = UIKit.GOLD_DARK
	frame.border_width = 3.0
	frame.radius = 18.0
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(frame)
	var inner := GradBox.new()  # inset 0 0 0 2px #5a4020
	inner.top_color = Color(0, 0, 0, 0)
	inner.bottom_color = Color(0, 0, 0, 0)
	inner.border_color = Color("#5a4020")
	inner.border_width = 2.0
	inner.radius = 15.0
	inner.position = Vector2(3, 3)
	inner.size = Vector2(W - 6, H - 6)
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(inner)
	_header()
	body = Control.new()
	body.position = Vector2(15, 56 + 12)
	body.size = Vector2(W - 30, H - 56 - 12 - 15)
	add_child(body)
	build_body(body)


func _header() -> void:
	var bar := GradBox.new()
	bar.top_color = Color("#4a3524")
	bar.bottom_color = Color("#2c1f14")
	bar.border_width = 0.0
	bar.radius = 15.0
	bar.position = Vector2(3, 3)
	bar.size = Vector2(W - 6, 53)
	add_child(bar)
	var line := ColorRect.new()
	line.color = UIKit.DARK
	line.position = Vector2(3, 54)
	line.size = Vector2(W - 6, 2)
	add_child(line)
	header_row = HBoxContainer.new()
	header_row.position = Vector2(14, 3)
	header_row.size = Vector2(W - 28, 53)
	header_row.add_theme_constant_override("separation", 12)
	add_child(header_row)
	var plaque := GradBox.new()
	plaque.top_color = Color("#ffe7a3")
	plaque.bottom_color = Color("#d9a843")
	plaque.border_color = Color("#7d5c25")
	plaque.radius = 10.0
	plaque.lip = 3.0
	plaque.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var pl := UIKit.label(title(), 19, Color("#3a2405"), 900)
	pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pl.set_anchors_preset(Control.PRESET_FULL_RECT)
	pl.offset_bottom = -3
	plaque.add_child(pl)
	plaque.custom_minimum_size = Vector2(pl.get_minimum_size().x + 44, 36)
	header_row.add_child(plaque)
	if subtitle() != "":
		var st := UIKit.label(subtitle(), 13, UIKit.MUTED, 700)
		st.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		header_row.add_child(st)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header_row.add_child(sp)
	header_extra(header_row)
	var close := GameButton.make("✕", UIKit.BTN_RED.merged({"radius": 18.0, "font_size": 15, "weight": 900}))
	close.custom_minimum_size = Vector2(38, 36)
	close.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	close.pressed.connect(func() -> void: closed.emit())
	header_row.add_child(close)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		closed.emit()


# ---------------- 共通部品 ----------------

static func well(rect: Rect2) -> GradBox:
	## 凹んだ暗いパネル（rgba(10,7,4,0.75) + inset shadow）
	var p := GradBox.new()
	p.top_color = Color(0.04, 0.027, 0.016, 0.75)
	p.bottom_color = Color(0.04, 0.027, 0.016, 0.75)
	p.border_width = 0.0
	p.radius = 14.0
	p.inner_shadow = true
	p.position = rect.position
	p.size = rect.size
	return p


static func chip(text: String, on: bool) -> GameButton:
	var st := {"top": Color("#ffe08a"), "bottom": Color("#e0a23a"), "border": Color("#6e4a10"), "color": Color("#3a2405")} if on \
		else {"top": Color("#2b2016"), "bottom": Color("#2b2016"), "border": Color("#5a4430"), "color": UIKit.MUTED}
	st.merge({"radius": 15.0, "lip": 0.0, "font_size": 12, "weight": 900})
	var b := GameButton.make(text, st)
	b.custom_minimum_size = Vector2(0, 30)
	return b


static func image(tex: Texture2D, cover := false) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED if cover else TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


static func select_border(card: GradBox, on: bool) -> void:
	card.border_color = UIKit.GOLD if on else Color("#5a4430")
	card.border_width = 3.0 if on else 2.0
	card.glow_color = Color(1.0, 0.83, 0.36, 0.55) if on else Color(0, 0, 0, 0)

