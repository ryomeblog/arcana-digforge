class_name GameButton
extends GradBox
## 押せるボタン。押下で段差（lip）が沈み、中身が下がる。ホバーで少し明るくなる。

signal pressed

var label: Label
var icon_rect: TextureRect
var _base_lip := 4.0
var _hover := false
var _down := false
var _row: HBoxContainer


static func make(text: String, style: Dictionary = {}, icon: Texture2D = null, icon_size := 22.0) -> GameButton:
	var b := GameButton.new()
	b.top_color = style.get("top", Color("#5a4430"))
	b.bottom_color = style.get("bottom", Color("#2f2318"))
	b.border_color = style.get("border", Color("#6a5034"))
	b.radius = style.get("radius", 12.0)
	b._base_lip = style.get("lip", 4.0)
	b.lip = b._base_lip
	b._row = HBoxContainer.new()
	b._row.alignment = BoxContainer.ALIGNMENT_CENTER
	b._row.add_theme_constant_override("separation", 6)
	b._row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(b._row)
	if icon:
		b.icon_rect = TextureRect.new()
		b.icon_rect.texture = icon
		b.icon_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		b.icon_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		b.icon_rect.custom_minimum_size = Vector2(icon_size, icon_size)
		b.icon_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b._row.add_child(b.icon_rect)
	if true:  # 文字なしで作って後から text を入れる使い方もある
		b.label = UIKit.label(text, style.get("font_size", 13), style.get("color", UIKit.CREAM), style.get("weight", 800))
		if style.has("shadow"):
			b.label.add_theme_color_override("font_shadow_color", style["shadow"])
			b.label.add_theme_constant_override("shadow_offset_y", 2)
		b._row.add_child(b.label)
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.mouse_entered.connect(func() -> void: b._hover = true; b._refresh())
	b.mouse_exited.connect(func() -> void: b._hover = false; b._down = false; b._refresh())
	b.resized.connect(b._layout)
	b._row.minimum_size_changed.connect(b.update_minimum_size)
	return b


func _get_minimum_size() -> Vector2:
	## 中身（アイコン＋文字）の幅＋左右の余白。custom_minimum_size が大きければそちらが優先される
	if _row == null:
		return Vector2.ZERO
	var m := _row.get_combined_minimum_size()
	return Vector2(m.x + 28.0, m.y + _base_lip + 6.0)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_down = true
			_refresh()
		elif _down:
			_down = false
			_refresh()
			pressed.emit()
		accept_event()


func _refresh() -> void:
	lip = 1.0 if _down else _base_lip
	modulate = Color(1.12, 1.12, 1.12) if _hover and not _down else Color.WHITE
	_layout()


func _layout() -> void:
	if _row == null:
		return
	var off := (_base_lip - lip)
	_row.position = Vector2(0, off)
	_row.size = Vector2(size.x, size.y - _base_lip)
