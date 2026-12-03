class_name StarRow
extends HBoxContainer
## レア度の星（ガチャの星画像を n 個、順番にはねながら出す）。


func _init(n := 1, px := 34.0) -> void:
	add_theme_constant_override("separation", 2)
	var tex := UIKit.tex("res://assets/images/ui/gacha/rarity_star.png")
	for i in n:
		var s := TextureRect.new()
		s.texture = tex
		s.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		s.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		s.custom_minimum_size = Vector2(px, px)
		s.pivot_offset = Vector2(px, px) * 0.5
		s.scale = Vector2.ZERO
		add_child(s)
		var tw := s.create_tween()
		tw.tween_interval(0.08 * i)
		tw.tween_property(s, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
