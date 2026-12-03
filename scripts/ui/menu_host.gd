class_name MenuHost
extends RefCounted
## メニュー画面（1160×640）を常駐ウィンドウの上に別ウィンドウで開く。同時に開くのは1枚だけ。

const SCREENS := {
	"mine": "res://scripts/ui/screens/mine_screen.gd",
	"team": "res://scripts/ui/screens/team_screen.gd",
	"stage": "res://scripts/ui/screens/stage_screen.gd",
	"mole": "res://scripts/ui/screens/mole_screen.gd",
	"items": "res://scripts/ui/screens/items_screen.gd",
	"shop": "res://scripts/ui/screens/shop_screen.gd",
	"settings": "res://scripts/ui/screens/settings_screen.gd",
	"forge": "res://scripts/ui/screens/forge_screen.gd",
	"fusion": "res://scripts/ui/screens/forge_screen.gd",
	"gacha": "res://scripts/ui/screens/gacha_screen.gd",
	"dex": "res://scripts/ui/screens/dex_screen.gd",
	"assign": "res://scripts/ui/screens/mole_assign_screen.gd",
	"rebirth": "res://scripts/ui/screens/mole_screen.gd",
}
const SIZE := Vector2i(1160, 640)

static var _win: Window
static var _key := ""


static func open(key: String) -> void:
	if _win and is_instance_valid(_win):
		var same := _key == key
		close()
		if same:
			return  # 同じボタンでもう一度押したら閉じる
	if not SCREENS.has(key):
		Toast.show_text("「%s」の画面は実装中です" % key)
		return
	var tree := Engine.get_main_loop() as SceneTree
	var main := tree.root
	var w := Window.new()
	w.title = "Arcana Digforge"
	w.borderless = true
	w.always_on_top = true
	w.unresizable = true
	w.size = SIZE
	var screen: MenuScreen = load(SCREENS[key]).new()
	if key == "rebirth":
		screen.set("open_rebirth", true)
	if key == "fusion":
		screen.set("tab", 2)  # 合成は製作所の「合成」タブで開く
	screen.closed.connect(close)
	w.add_child(screen)
	w.close_requested.connect(close)
	main.add_child(w)
	var area := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	var bar := main.get_window()
	var x := area.position.x + (area.size.x - SIZE.x) / 2
	var y := maxi(area.position.y, bar.position.y - SIZE.y - 8)
	w.position = Vector2i(x, y)
	_win = w
	_key = key
	w.grab_focus()
	Sfx.play("ui_open")


static func close() -> void:
	if _win and is_instance_valid(_win):
		_win.queue_free()
	_win = null
	_key = ""
