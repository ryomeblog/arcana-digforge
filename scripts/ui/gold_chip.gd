class_name GoldChip
extends PanelContainer
## ヘッダーの所持G（コイン＋数字）。表示中は毎フレーム最新値にする。

var _label: Label


func _init() -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var coin := MenuScreen.image(UIKit.tex("res://assets/images/ui/coin.png"))
	coin.custom_minimum_size = Vector2(26, 26)
	row.add_child(coin)
	_label = UIKit.label("", 16, UIKit.GOLD, 900)
	row.add_child(_label)
	var st := UIKit.pill(Color(0, 0, 0, 0.6))
	st.content_margin_left = 4
	st.border_color = Color("#5a4430")
	st.set_border_width_all(2)
	add_theme_stylebox_override("panel", st)
	add_child(row)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	_label.text = UIKit.fmt(Game.state.gold)
