class_name HomeVillage
extends Control
## 自陣（鍛冶の塔）のまわりの村：奥に家2棟・クレーン・道しるべ、手前に旗・トロッコ・鉱石の山。
## 塔の煙突からは煙がのぼり、クレーンのバケツは揺れ、旗ははためく。拠点画像の矩形を基準に並べる。
## 背景と同じ層（ユニットより奥）に置く。

const P := "res://assets/images/bases/props/%s.png"

var _items: Dictionary = {}
var _base := Rect2()
var _t := 0.0
var _smoke_t := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for k in ["house_a", "house_b", "crane", "signpost", "ore_pile", "minecart", "flag_home"]:
		var t := TextureRect.new()
		t.texture = UIKit.tex(P % k)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(t)
		_items[k] = t
	# 奥のものは少し暗く（遠近）
	for k in ["house_a", "signpost"]:
		(_items[k] as TextureRect).modulate = Color(0.85, 0.85, 0.9)


## base：自陣の拠点画像の矩形（このノードの座標）、ground：地面の y
func place(base: Rect2, ground: float) -> void:
	_base = base
	var x := base.position.x
	var spots := {
		# 名前: [左端 x, 高さ, 地面からの持ち上げ]
		"house_a": [x - 196.0, 56.0, 12.0],
		"signpost": [x - 238.0, 46.0, 6.0],
		"house_b": [x - 128.0, 62.0, 8.0],
		"crane": [x - 64.0, 74.0, 6.0],
		"ore_pile": [x - 104.0, 30.0, -2.0],
		"minecart": [x - 62.0, 40.0, -4.0],
		"flag_home": [x + 2.0, 58.0, 0.0],
	}
	for k: String in spots:
		var s: Array = spots[k]
		var t: TextureRect = _items[k]
		t.size = Vector2(s[1], s[1])
		t.position = Vector2(s[0], ground - float(s[1]) - float(s[2]))
		t.pivot_offset = Vector2(float(s[1]) * 0.5, float(s[1]))


func _process(delta: float) -> void:
	_t += delta
	# 旗のはためき・クレーンの揺れ
	(_items["flag_home"] as TextureRect).scale = Vector2(1.0 + sin(_t * 5.0) * 0.03, 1.0)
	(_items["crane"] as TextureRect).rotation = sin(_t * 1.3) * 0.015
	_smoke_t -= delta
	if _smoke_t <= 0.0 and _base.size.x > 0.0:
		_smoke_t = 1.1 + randf() * 0.5
		_puff(Vector2(_base.position.x + _base.size.x * 0.7, _base.position.y + _base.size.y * 0.1))
		if randf() < 0.5:  # 奥の家の煙突からも
			var h: TextureRect = _items["house_a"]
			_puff(h.position + Vector2(h.size.x * 0.72, h.size.y * 0.05), 0.6)


func _puff(at: Vector2, sc := 1.0) -> void:
	var s := TextureRect.new()
	s.texture = UIKit.tex(P % "smoke")
	s.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	s.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.size = Vector2(26, 26) * sc
	s.pivot_offset = s.size * 0.5
	s.position = at - s.size * 0.5
	s.modulate = Color(1, 1, 1, 0.0)
	add_child(s)
	var tw := s.create_tween().set_parallel()
	tw.tween_property(s, "position", s.position + Vector2(randf_range(-14, -4), -46) * sc, 2.6).set_ease(Tween.EASE_OUT)
	tw.tween_property(s, "scale", Vector2(2.2, 2.2), 2.6)
	tw.tween_property(s, "rotation", randf_range(-0.6, 0.6), 2.6)
	tw.tween_property(s, "modulate:a", 0.75, 0.4)
	tw.chain().tween_property(s, "modulate:a", 0.0, 1.4)
	tw.chain().tween_callback(s.queue_free)
