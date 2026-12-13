class_name UIKit
extends RefCounted
## 画面共通の色・フォント・部品（カンプ docs/design の値をそのまま使う）。

const CREAM := Color("#f7ecd2")
const MUTED := Color("#bfae8c")
const GOLD := Color("#ffd45c")
const GOLD_DARK := Color("#c9a24a")
const DARK := Color("#120c07")
const GREEN := Color("#8fe07a")
const RED := Color("#ff8a7a")

## ボタンの配色（カンプの linear-gradient と border）
const BTN_WOOD := {"top": Color("#5a4430"), "bottom": Color("#2f2318"), "border": Color("#6a5034")}
const BTN_GOLD := {"top": Color("#ffe7a3"), "bottom": Color("#d9a843"), "border": Color("#7d5c25"), "color": Color("#3a2405"), "weight": 900}
const BTN_RED := {"top": Color("#ff8a7a"), "bottom": Color("#c8453a"), "border": Color("#5a1a14"), "color": Color.WHITE}
const BTN_GREEN := {"top": Color("#a8f08a"), "bottom": Color("#4f9a3b"), "border": Color("#2f5d1f"), "color": Color.WHITE}
const BTN_BROWN := {"top": Color("#7a5c3c"), "bottom": Color("#4a3826"), "border": Color("#221810"), "color": CREAM}

static var _fonts: Dictionary = {}


static func font(weight: int = 800) -> Font:
	var name := "Medium"
	if weight >= 900:
		name = "Black"
	elif weight >= 800:
		name = "ExtraBold"
	elif weight >= 700:
		name = "Bold"
	if not _fonts.has(name):
		_fonts[name] = load("res://assets/fonts/MPLUSRounded1c-%s.ttf" % name)
	return _fonts[name]


static func label(text: String, size := 13, color := CREAM, weight := 800) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(weight))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func outlined(l: Label, outline := Color.BLACK, px := 4) -> Label:
	l.add_theme_color_override("font_outline_color", outline)
	l.add_theme_constant_override("outline_size", px)
	return l


static func tex(path: String) -> Texture2D:
	return load(path) if ResourceLoader.exists(path) else null


static func gold_texture() -> Texture2D:
	var generated := tex("res://assets/images/ui/icons/gold.png")
	return generated if generated != null else tex("res://assets/images/ui/coin.png")


static func icon(path: String, size := 18.0) -> TextureRect:
	var texture := tex(path)
	if texture == null:
		return null
	var r := TextureRect.new()
	r.texture = texture
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(size, size)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


static func stat_caption(icon_path: String, text: String, size := 13, color := MUTED, weight := 800) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ic := icon(icon_path, float(size) + 5.0)
	if ic:
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(ic)
	var l := label(text, size, color, weight)
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(l)
	return row


static func pill(bg := Color(0, 0, 0, 0.72), radius := 999.0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(int(minf(radius, 999.0)))
	s.content_margin_left = 14
	s.content_margin_right = 14
	s.content_margin_top = 3
	s.content_margin_bottom = 3
	s.anti_aliasing = true
	return s


static func panel(child: Control, style: StyleBox) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", style)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(child)
	return p


static func bar(width: float, height: float, ratio: float, c_top: Color, c_bottom: Color) -> Control:
	## HP などのゲージ（黒い溝＋縦グラデーションの中身）
	var root := Control.new()
	root.custom_minimum_size = Vector2(width, height)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var track := GradBox.new()
	track.top_color = Color.BLACK
	track.bottom_color = Color.BLACK
	track.border_width = 0.0
	track.radius = height * 0.5
	track.set_anchors_preset(Control.PRESET_FULL_RECT)
	track.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(track)
	var fill := GradBox.new()
	fill.name = "Fill"
	fill.top_color = c_top
	fill.bottom_color = c_bottom
	fill.border_width = 0.0
	fill.radius = height * 0.5
	fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fill.size = Vector2(width * clampf(ratio, 0.0, 1.0), height)
	root.add_child(fill)
	return root


static func set_bar(bar_root: Control, ratio: float) -> void:
	var fill: Control = bar_root.get_node("Fill")
	fill.size = Vector2(bar_root.size.x * clampf(ratio, 0.0, 1.0), bar_root.size.y)
	fill.visible = ratio > 0.001


static func fmt(n: int) -> String:
	## 3桁区切り（128,500）
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + out
