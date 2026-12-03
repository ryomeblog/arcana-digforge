class_name SlotCard
extends GradBox
## 生成スロット（戦線下部）。立ち絵・必要鉱石・再生成ゲージ。出せる状態なら金の縁。

var gid := ""
var icon: TextureRect
var cost: Label
var ct_bar: ColorRect


static func make(golem_id: String) -> SlotCard:
	var c := SlotCard.new()
	c.gid = golem_id
	c.custom_minimum_size = Vector2(66, 58)
	c.top_color = Color("#4a3826")
	c.bottom_color = Color("#241a12")
	c.border_color = Color("#6a5034")
	c.radius = 10.0
	c.lip = 2.0
	c.clip_contents = true
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.tooltip_text = String(Game.repo.golems[golem_id]["name"])
	c.icon = TextureRect.new()
	c.icon.texture = Game.golem_texture(golem_id)
	c.icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	c.icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	c.icon.position = Vector2(0, 2)
	c.icon.size = Vector2(62, 40)
	c.icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(c.icon)
	c.cost = UIKit.label(_cost_text(golem_id), 10, UIKit.CREAM, 800)
	c.cost.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	c.cost.position = Vector2(2, 34)
	c.cost.size = Vector2(60, 14)
	UIKit.outlined(c.cost, Color.BLACK, 3)
	c.add_child(c.cost)
	c.ct_bar = ColorRect.new()
	c.ct_bar.color = Color("#a8e4ff")
	c.ct_bar.position = Vector2(2, 50)
	c.ct_bar.size = Vector2(62, 4)
	c.ct_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(c.ct_bar)
	return c


static func _cost_text(golem_id: String) -> String:
	var cost: Dictionary = Game.repo.golems[golem_id]["cost"]
	var parts: Array[String] = []
	for oid: String in cost:
		var n := String(Game.repo.ores[oid]["name"])
		parts.append((n if cost.size() == 1 else n.substr(0, 1)) + str(int(cost[oid])))
	return " ".join(parts)


func tick() -> void:
	var b := Game.battle
	var cds: Dictionary = Game.rest.cooldowns if Game.state.stage_mode == "rest" else b.cooldowns
	var cd := float(cds.get(gid, 0.0))
	var full := float(Game.repo.golems[gid]["cooldown"])
	var ratio := 1.0 - (cd / full if full > 0.0 else 0.0)
	ct_bar.size.x = 62.0 * ratio
	var pay := b.can_pay(Game.state, gid)
	cost.add_theme_color_override("font_color", UIKit.CREAM if pay else Color("#ff8f7f"))
	var ready := pay and cd <= 0.0
	border_color = UIKit.GOLD if ready else Color("#6a5034")
	glow_color = Color(1.0, 0.83, 0.36, 0.5) if ready else Color(0, 0, 0, 0)
	icon.modulate = Color.WHITE if pay else Color(0.6, 0.6, 0.6)
