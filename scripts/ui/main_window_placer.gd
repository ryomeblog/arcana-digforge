class_name MainWindowPlacer
extends RefCounted
## 常駐ウィンドウの配置：利用可能な画面領域（タスクバーを除く）の下端に、画面幅いっぱいで置く。
## 高さは設定値（px）。中身は設計高さ 340px を基準に拡縮する（keep_height）。

const DESIGN_H := 340.0


static func apply() -> void:
	var w := (Engine.get_main_loop() as SceneTree).root
	var scr := DisplayServer.window_get_current_screen()
	var area := DisplayServer.screen_get_usable_rect(scr)
	var h := clampi(int(Game.state.settings.get("height", 280)), 240, 420)
	w.borderless = true
	w.always_on_top = bool(Game.state.settings.get("always_on_top", true))
	w.size = Vector2i(area.size.x, h)
	w.position = Vector2i(area.position.x, area.position.y + area.size.y - h)
	w.content_scale_size = Vector2i(int(round(area.size.x * DESIGN_H / h)), int(DESIGN_H))
	w.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	w.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP_HEIGHT
	Engine.max_fps = int(Game.state.settings.get("fps", 30))
