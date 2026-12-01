class_name UIKit
extends RefCounted
## ゲームUIの部品工場（木と金のテーマ）。WIREFRAME.html の見た目を移植。

const CREAM := Color("#f7ecd2")
const DIM := Color("#bfae8c")
const GOLD := Color("#ffd45c")
const TRIM := Color("#e2bb62")
const TRIM_D := Color("#7d5c25")
const OK := Color("#8fe07a")
const NG := Color("#ff8f7f")
const RARITY := {"N": Color("#b8b8b8"), "R": Color("#5aa9f0"), "SR": Color("#b07ef0"), "SSR": Color("#f2c23c"), "UR": Color("#ff8ad0")}
const BTN := {
	"green": ["#86d564", "#4f9a3b", "#24451b"], "gold": ["#ffe08a", "#e0a23a", "#6e4a10"],
	"blue": ["#7cc8ff", "#3a7fd0", "#173d6a"], "red": ["#ff8a7a", "#c8453a", "#5a1a14"],
	"wood": ["#7a5c3c", "#4a3826", "#221810"], "off": ["#8a8378", "#5e584f", "#2e2a25"],
}

static var _font: Font
static var _theme: Theme


static func font() -> Font:
	if _font == null:
		var f := SystemFont.new()
		f.font_names = PackedStringArray(["Yu Gothic UI", "Meiryo UI", "Meiryo", "MS Gothic", "Noto Sans CJK JP", "sans-serif"])
		f.font_weight = 700
		_font = f
	return _font


static func theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 14
	t.set_color("font_color", "Label", CREAM)
	t.set_color("font_color", "Button", Color.WHITE)
	t.set_constant("separation", "HBoxContainer", 8)
	t.set_constant("separation", "VBoxContainer", 8)
	t.set_stylebox("panel", "PanelContainer", sb(Color("#17110b"), Color(0, 0, 0, 0.6), 2, 12))
	var grab := sb(Color("#6a5034"), Color("#17110b"), 2, 5)
	t.set_stylebox("grabber", "VScrollBar", grab)
	t.set_stylebox("grabber_highlight", "VScrollBar", grab)
	t.set_stylebox("grabber_pressed", "VScrollBar", grab)
	t.set_stylebox("scroll", "VScrollBar", sb(Color(0, 0, 0, 0.3), Color(0, 0, 0, 0), 0, 5))
	_theme = t
	return t


static func sb(bg: Color, border: Color = Color(0, 0, 0, 0), bw: int = 0, radius: int = 10, bottom: int = -1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw)
	if bottom >= 0:
		s.border_width_bottom = bottom
	s.set_corner_radius_all(radius)
	s.content_margin_left = 8
	s.content_margin_right = 8
	s.content_margin_top = 6
	s.content_margin_bottom = 6
	return s


static func _btn_box(v: String, pressed := false) -> StyleBoxFlat:
	var c: Array = BTN[v]
	var s := sb(Color(c[1]), Color(c[2]), 2, 12, 2 if pressed else 5)
	s.bg_color = Color(c[1])
	s.shadow_color = Color(0, 0, 0, 0.35)
	s.shadow_size = 2
	s.content_margin_left = 14
	s.content_margin_right = 14
	s.content_margin_top = 5 + (3 if pressed else 0)
	s.content_margin_bottom = 5
	# 上部のハイライトは境界色で表現しにくいので、明るい背景にする
	s.bg_color = Color(c[0]).lerp(Color(c[1]), 0.55)
	return s


static func btn(text: String, variant := "green", cb: Callable = Callable(), big := false, enabled := true) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	var v := variant if enabled else "off"
	b.add_theme_stylebox_override("normal", _btn_box(v))
	var hover := _btn_box(v)
	hover.bg_color = hover.bg_color.lightened(0.1)
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", _btn_box(v, true))
	b.add_theme_stylebox_override("disabled", _btn_box("off"))
	b.add_theme_font_size_override("font_size", 17 if big else 14)
	var fc := Color("#3a2405") if v == "gold" else Color.WHITE
	b.add_theme_color_override("font_color", fc)
	b.add_theme_color_override("font_hover_color", fc)
	b.add_theme_color_override("font_pressed_color", fc)
	b.add_theme_color_override("font_disabled_color", Color("#e8e2d6"))
	b.add_theme_constant_override("outline_size", 0 if v == "gold" else 4)
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.45))
	b.disabled = not enabled
	if cb.is_valid():
		b.pressed.connect(cb)
	if big:
		b.custom_minimum_size.y = 44
	return b


static func label(text: String, size := 14, color := CREAM, outline := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if outline:
		l.add_theme_constant_override("outline_size", 5)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	return l


static func wrap(text: String, size := 13, color := CREAM) -> Label:
	var l := label(text, size, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 80
	return l


static func pane(pad := 10) -> PanelContainer:
	var p := PanelContainer.new()
	var s := sb(Color(0.09, 0.066, 0.043, 0.85), Color(0, 0, 0, 0.6), 2, 12)
	s.set_content_margin_all(pad)
	p.add_theme_stylebox_override("panel", s)
	return p


## カード（クリック可能）。rarity を渡すとレアリティ色を帯びる。
static func card(selected := false, rarity := "", locked := false) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.clip_contents = true
	var base := Color("#3a2b1d")
	if rarity != "":
		base = base.lerp(RARITY[rarity], 0.22)
	var s := sb(base, GOLD if selected else Color("#5a4430"), 3 if selected else 2, 12)
	if selected:
		s.shadow_color = Color(1, 0.83, 0.36, 0.4)
		s.shadow_size = 8
	var h := s.duplicate() as StyleBoxFlat
	h.border_color = TRIM
	b.add_theme_stylebox_override("normal", s)
	b.add_theme_stylebox_override("hover", h)
	b.add_theme_stylebox_override("pressed", h)
	b.add_theme_stylebox_override("disabled", s)
	if locked:
		b.modulate = Color(0.6, 0.58, 0.55)
	return b


## カード内容を縦に積んで中央寄せする（Button はコンテナではないため）。
static func card_body(c: Button, min_size: Vector2) -> VBoxContainer:
	c.custom_minimum_size = min_size
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 6
	v.offset_right = -6
	v.offset_top = 6
	v.offset_bottom = -6
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(v)
	return v


static func center(c: Control) -> CenterContainer:
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.add_child(c)
	return cc


static func art(kind: String, id: String, w: float, h: float, opts: Dictionary = {}) -> ArtView:
	return ArtView.new().setup(kind, id, Vector2(w, h), opts)


static func hbox(sep := 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h


static func vbox(sep := 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return v


static func grid(cols: int, sep := 8) -> GridContainer:
	var g := GridContainer.new()
	g.columns = cols
	g.add_theme_constant_override("h_separation", sep)
	g.add_theme_constant_override("v_separation", sep)
	return g


static func scroll(child: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(child)
	return s


static func badge(text: String, bg: Color, fg := Color("#1a1206")) -> PanelContainer:
	var p := PanelContainer.new()
	var s := sb(bg, Color(0, 0, 0, 0), 0, 6)
	s.content_margin_left = 6
	s.content_margin_right = 6
	s.content_margin_top = 0
	s.content_margin_bottom = 0
	p.add_theme_stylebox_override("panel", s)
	p.add_child(label(text, 11, fg))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	return p


static func rarity(r: String) -> PanelContainer:
	return badge(r, RARITY[r])


static func tag(text: String, color := Color(1, 1, 1, 0.15)) -> PanelContainer:
	var b := badge(text, color, CREAM)
	return b


static func section(text: String) -> HBoxContainer:
	var h := hbox(6)
	h.add_child(label(text, 13, TRIM))
	var line := ColorRect.new()
	line.color = Color(TRIM_D, 0.8)
	line.custom_minimum_size = Vector2(0, 1)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(line)
	return h


static func bar(ratio: float, kind := "gold", w := 120.0, h := 10.0) -> Control:
	var b := BarView.new()
	b.ratio = clampf(ratio, 0.0, 1.0)
	b.kind = kind
	b.custom_minimum_size = Vector2(w, h)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return b


## 鉱石・素材・コインのアイコン＋数値
static func item_chip(kind: String, id: String, text: String, color := CREAM) -> PanelContainer:
	var p := PanelContainer.new()
	var s := sb(Color(0, 0, 0, 0.5), Color(0, 0, 0, 0), 0, 999)
	s.content_margin_left = 4
	s.content_margin_right = 10
	s.content_margin_top = 1
	s.content_margin_bottom = 1
	p.add_theme_stylebox_override("panel", s)
	var h := hbox(4)
	h.add_child(art(kind, id, 18, 18, {"animated": false}))
	h.add_child(label(text, 12, color))
	p.add_child(h)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


static func stat_row(name: String, ratio: float, value: String, kind := "gold") -> HBoxContainer:
	var h := hbox(8)
	var n := label(name, 13, DIM)
	n.custom_minimum_size.x = 70
	h.add_child(n)
	var b := bar(ratio, kind, 100)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(b)
	var v := label(value, 13)
	v.custom_minimum_size.x = 74
	v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	h.add_child(v)
	return h


static func fmt(n: float) -> String:
	var s := str(int(n))
	var out := ""
	var neg := s.begins_with("-")
	if neg:
		s = s.substr(1)
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return ("-" if neg else "") + s + out
