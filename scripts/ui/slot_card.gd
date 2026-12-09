class_name SlotCard
extends GradBox
## 生成スロット（戦線下部）。立ち絵・必要鉱石・再生成ゲージ。出せる状態なら金の縁。

var gid := ""
var icon: TextureRect
var costs: Array[Label] = []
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
	# 費用は鉱石のアイコン＋個数（鉱石名の文字だとカードからはみ出す）
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_END
	row.add_theme_constant_override("separation", 1)
	row.position = Vector2(1, 34)
	row.size = Vector2(62, 15)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cost_d: Dictionary = Game.repo.golems[golem_id]["cost"]
	for oid: String in cost_d:
		var ic := TextureRect.new()
		ic.texture = Game.ore_texture(oid)
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.custom_minimum_size = Vector2(14, 14)
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(ic)
		var n := UIKit.label(str(int(cost_d[oid])), 10, UIKit.CREAM, 800)
		UIKit.outlined(n, Color.BLACK, 3)
		row.add_child(n)
		c.costs.append(n)
	c.add_child(row)
	c.tooltip_text += "（" + _cost_text(golem_id) + "）"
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
		parts.append("%s×%d" % [String(Game.repo.ores[oid]["name"]), int(cost[oid])])
	return "・".join(parts)


func tick() -> void:
	var b := Game.battle
	var cds: Dictionary = Game.rest.cooldowns if Game.state.stage_mode == "rest" else b.cooldowns
	var cd := float(cds.get(gid, 0.0))
	var full := float(Game.repo.golems[gid]["cooldown"])
	var ratio := 1.0 - (cd / full if full > 0.0 else 0.0)
	ct_bar.size.x = 62.0 * ratio
	var pay := b.can_pay(Game.state, gid)
	for n in costs:
		n.add_theme_color_override("font_color", UIKit.CREAM if pay else Color("#ff8f7f"))
	var ready := pay and cd <= 0.0
	border_color = UIKit.GOLD if ready else Color("#6a5034")
	glow_color = Color(1.0, 0.83, 0.36, 0.5) if ready else Color(0, 0, 0, 0)
	icon.modulate = Color.WHITE if pay else Color(0.6, 0.6, 0.6)
