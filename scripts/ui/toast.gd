class_name Toast
extends RefCounted
## 画面上部中央に短いお知らせを出す（失敗理由・お知らせ）。


static func show_text(text: String, color := UIKit.CREAM) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var root := tree.current_scene
	if root == null:
		return
	var l := UIKit.label(text, 14, color, 900)
	var st := UIKit.pill(Color(0.04, 0.03, 0.02, 0.9), 14)
	st.border_color = UIKit.GOLD_DARK
	st.set_border_width_all(2)
	st.content_margin_left = 18
	st.content_margin_right = 18
	st.content_margin_top = 6
	st.content_margin_bottom = 6
	var p := UIKit.panel(l, st)
	root.add_child(p)
	await tree.process_frame
	p.position = Vector2((root.size.x - p.size.x) * 0.5, 48)
	p.modulate.a = 0.0
	var tw := p.create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.15)
	tw.tween_interval(1.8)
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)
