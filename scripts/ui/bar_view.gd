class_name BarView
extends Control
## ゲージ表示（HP・経験値・CTなど）

const COLORS := {
	"gold": [Color("#ffe08a"), Color("#e0a23a")], "hp": [Color("#c8f09a"), Color("#6fae45")],
	"xp": [Color("#9fe0ff"), Color("#3a8fd0")], "red": [Color("#ff9a8a"), Color("#c8453a")],
	"ct": [Color("#c8f0ff"), Color("#7fd0ff")],
}

var ratio := 0.0
var kind := "gold"


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, Color(0, 0, 0, 0.7))
	var c: Array = COLORS.get(kind, COLORS["gold"])
	if ratio > 0.0:
		var f := Rect2(Vector2(1, 1), Vector2((size.x - 2) * ratio, size.y - 2))
		Art.vgrad(self, f, c[0], c[1])
	draw_rect(r, Color.BLACK, false, 1.0)
