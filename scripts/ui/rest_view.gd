class_name RestView
extends Control
## 休憩所の描画（docs/design/MainRest.dc.html）。左端に休憩小屋とお茶を飲むモグラ、右端に自陣。
## 編成のゴーレムがお茶の盆を持って小屋まで歩き、到着すると対象のモグラが回復（+5%）して退場する。

const GROUND := 44.0
const BG_BOTTOM := 14.0

var far: TextureRect
var near: TextureRect
var lodge: TextureRect
var home: TextureRect
var village: HomeVillage
var moles_layer: Control
var units_layer: Control
var fx: Control
var info_label: Label
var slots_row: HBoxContainer
var _sprites: Dictionary = {}   # uid -> GolemRig
var _moles: Dictionary = {}     # mole index -> {node, sprite, bar}
var _t := 0.0
var _scroll := 0.0


func _ready() -> void:
	clip_contents = true
	far = _layer("res://assets/images/bg/stage/REST_far.png")
	near = _layer("res://assets/images/bg/stage/REST_near.png")
	village = HomeVillage.new()
	add_child(village)
	lodge = _rect("res://assets/images/bases/lodge.png")
	home = _rect("res://assets/images/bases/home_normal.png")
	moles_layer = Control.new()
	moles_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(moles_layer)
	units_layer = Control.new()
	units_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(units_layer)
	fx = Control.new()
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fx)
	_hud()
	resized.connect(_layout)
	Game.stepped.connect(func(_n: int) -> void: if visible: _sync())
	Game.rest_event.connect(_on_event)
	Game.state_changed.connect(func() -> void: if visible: _refresh())
	_refresh()
	_layout()


func _layer(path: String) -> TextureRect:
	var t := TextureRect.new()
	t.texture = UIKit.tex(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t


func _rect(path: String) -> TextureRect:
	var t := _layer(path)
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	return t


func _hud() -> void:
	info_label = UIKit.label("", 13, Color("#9fe0ff"), 900)
	var st := UIKit.pill(Color(0, 0, 0, 0.72), 10)
	var ip := UIKit.panel(info_label, st)
	ip.name = "Info"
	add_child(ip)
	var center := UIKit.label("モグラの休憩所 ｜ 敵は出ません", 13, UIKit.CREAM, 800)
	var cp := UIKit.panel(center, UIKit.pill())
	cp.name = "Center"
	add_child(cp)
	var btns := HBoxContainer.new()
	btns.name = "Btns"
	btns.add_theme_constant_override("separation", 6)
	var pick := GameButton.make("休憩させるモグラ", {"top": Color("#9fe0ff"), "bottom": Color("#3a8fd0"), "border": Color("#2f5d8a"), "color": Color.WHITE, "radius": 15.0, "font_size": 12, "weight": 900})
	pick.custom_minimum_size = Vector2(0, 30)
	pick.pressed.connect(func() -> void: MenuHost.open("assign"))
	btns.add_child(pick)
	var back := GameButton.make("戦闘に戻る", UIKit.BTN_RED.merged({"radius": 15.0, "font_size": 12, "weight": 900}))
	back.custom_minimum_size = Vector2(0, 30)
	back.pressed.connect(Game.leave_rest)
	btns.add_child(back)
	add_child(btns)
	slots_row = HBoxContainer.new()
	slots_row.add_theme_constant_override("separation", 6)
	add_child(slots_row)


func _layout() -> void:
	var w := size.x
	var h := size.y
	var img_h := w * 540.0 / 1920.0
	far.size = Vector2(w + 80.0, img_h)
	far.position = Vector2(-_scroll, h - BG_BOTTOM - img_h)
	near.size = Vector2(w, img_h)
	near.position = Vector2(0, h - BG_BOTTOM - img_h)
	lodge.size = Vector2(176 * 512.0 / 768.0, 176)
	lodge.position = Vector2(8, h - 30 - 176)
	home.size = Vector2(176 * 512.0 / 768.0, 176)
	home.position = Vector2(w - 2 - home.size.x, h - 30 - 176)
	village.size = size
	village.place(Rect2(home.position, home.size), h - 30)
	(get_node("Info") as Control).position = Vector2(10, 8)
	var cp: Control = get_node("Center")
	cp.position = Vector2((w - cp.size.x) * 0.5, 8)
	var bt: Control = get_node("Btns")
	bt.position = Vector2(w - 10 - bt.size.x, 8)
	slots_row.position = Vector2((w - slots_row.size.x) * 0.5, h - 6 - 58)
	_place_moles()


func lane_to_px(x: float) -> float:
	## 到着地点は休んでいるモグラの列の右隣（お茶を手渡す位置）
	var left := 150.0 + maxf(1.0, float(_moles.size())) * 84.0 + 10.0
	var right := size.x - 160.0
	return left + (x - RestSystem.LODGE_X) / (RestSystem.HOME_X - RestSystem.LODGE_X) * (right - left)


# ---------------- 休憩中のモグラ ----------------

func _refresh() -> void:
	var resting := RestSystem.resting(Game.state)
	for i: int in _moles.keys():
		if not resting.has(i):
			_moles[i]["node"].queue_free()
			_moles.erase(i)
	for i: int in resting:
		if _moles.has(i):
			continue
		var node := Node2D.new()
		moles_layer.add_child(node)
		var look := int(Game.state.moles[i]["look"])
		var visual: Node2D = MoleActionSprite.create(look, "rest", 84.0, true)
		var procedural := visual == null
		if visual == null:
			var spr := Sprite2D.new()
			spr.texture = Game.mole_texture(look)
			var th := float(spr.texture.get_height()) if spr.texture else 512.0
			spr.scale = Vector2(-1, 1) * (84.0 / th)  # 自陣（右）からのお茶を待って右を向く
			spr.offset = Vector2(0, -th * 0.5)
			visual = spr
		node.add_child(visual)
		if procedural:
			var cup := TeaCup.new()
			cup.position = Vector2(26, -36)
			node.add_child(cup)
		var bar := UIKit.bar(64, 6, 1.0, Color("#7fd0ff"), Color("#c8f0ff"))
		bar.position = Vector2(-32, -100)
		node.add_child(bar)
		_moles[i] = {"node": node, "sprite": visual, "bar": bar, "ph": randf() * 6.0, "procedural": procedural}
	for c in slots_row.get_children():
		c.queue_free()
	for gid: String in Game.state.lineup:
		slots_row.add_child(SlotCard.make(gid))
	_place_moles()
	await get_tree().process_frame
	_layout()


func _place_moles() -> void:
	var k := 0
	var keys := _moles.keys()
	keys.sort()
	for i: int in keys:
		var n: Node2D = _moles[i]["node"]
		n.position = Vector2(150 + k * 84, size.y - GROUND)
		k += 1


func _process(delta: float) -> void:
	if not visible:
		return
	_t += delta
	_scroll = fmod(_scroll + delta * 3.0, 80.0)
	far.position.x = -_scroll
	var s := Game.state
	var resting := RestSystem.resting(s)
	var need_min := 0.0
	for i: int in _moles:
		if i >= s.moles.size():
			continue
		var d: Dictionary = _moles[i]
		var r := RestSystem.ratio(s, i)
		UIKit.set_bar(d["bar"], r)
		# 飲茶モーション：シートが無い場合はゆっくり揺れて、ときどきカップを口元へ
		var ph := _t * 1.6 + float(d["ph"])
		var spr: Node2D = d["sprite"]
		if bool(d.get("procedural", false)):
			spr.rotation = sin(ph) * 0.04 - (0.08 if fmod(ph, 6.0) < 1.0 else 0.0)
			spr.position.y = -absf(sin(ph * 0.5)) * 2.0
		need_min = maxf(need_min, (1.0 - r) * 600.0 / 60.0)  # 自然回復は最大体力の 1/600 毎秒
	info_label.text = ("休憩中 %d体 ｜ 自然回復 満タンまで約%d分" % [resting.size(), ceili(need_min)]) if not resting.is_empty() else "休憩中のモグラがいません（「休憩させるモグラ」から選ぶ）"
	for c in slots_row.get_children():
		if c is SlotCard:
			c.tick()


# ---------------- お茶を運ぶゴーレム ----------------

func _sync() -> void:
	var alive := {}
	for u: Dictionary in Game.rest.units:
		var uid := int(u["uid"])
		alive[uid] = true
		var sp: GolemRig = _sprites.get(uid)
		if sp == null:
			sp = GolemRig.new()
			var h := float(BattleView.SIZE_H.get(Game.golem_size(u["id"]), 84.0))
			sp.setup(Game.golem_texture(u["id"]), h, true, String(u["id"]), "", 1.5)
			sp.position = Vector2(lane_to_px(float(u["x"])), size.y - GROUND)
			var tray := TeaCup.new()
			tray.tray = true
			tray.position = Vector2(-h * 0.25, -h - 6)
			sp.add_child(tray)
			units_layer.add_child(sp)
			_sprites[uid] = sp
		sp.target_x = lane_to_px(float(u["x"]))
	for uid: int in _sprites.keys():
		if not alive.has(uid):
			var sp: GolemRig = _sprites[uid]
			_sprites.erase(uid)
			var tw := sp.create_tween()
			tw.tween_property(sp, "modulate:a", 0.0, 0.4)
			tw.tween_callback(sp.queue_free)


func _on_event(e: Dictionary) -> void:
	if e["type"] == "spawn":
		# 自陣からお茶役のゴーレムが出る瞬間の鍛造火フラッシュ
		SpriteSheetFx.spawn(fx, "spawn", Vector2(lane_to_px(RestSystem.HOME_X - 10.0), size.y - GROUND - 52), 96.0, 0.65)
		return
	if e["type"] != "tea":
		return
	var sp: GolemRig = _sprites.get(int(e["uid"]))
	if sp:  # 盆を差し出す（お辞儀）
		var tw := sp.create_tween()
		tw.tween_property(sp, "rotation", -0.15, 0.15)
		tw.tween_property(sp, "rotation", 0.0, 0.25)
	var i := int(e["mole"])
	if i < 0 or not _moles.has(i):
		return
	var n: Node2D = _moles[i]["node"]
	SpriteSheetFx.spawn(fx, "tea_heal", n.position + Vector2(0, -62), 96.0, 1.0)
	var hmax := Rules.stamina_max(int(Game.state.moles[i]["level"]), int(Game.state.moles[i]["rebirth"]))
	var pct := int(round(float(e["amount"]) / hmax * 100.0))
	var l := UIKit.outlined(UIKit.label("+%d%%" % pct, 18, UIKit.GREEN, 900), Color.BLACK, 5)
	l.position = n.position + Vector2(-20, -130)
	fx.add_child(l)
	var tw2 := l.create_tween().set_parallel()
	tw2.tween_property(l, "position:y", l.position.y - 24, 1.0).set_ease(Tween.EASE_OUT)
	tw2.tween_property(l, "modulate:a", 0.0, 0.4).set_delay(0.7)
	tw2.chain().tween_callback(l.queue_free)
	var spr: Node2D = _moles[i]["sprite"]
	var cheer := MoleActionSprite.create(int(Game.state.moles[i]["look"]), "cheer", 84.0, true)
	if cheer != null:
		spr.visible = false
		n.add_child(cheer)
		cheer.play("cheer", false)
		cheer.finished.connect(func(_action: String) -> void:
			spr.visible = true
			cheer.queue_free()
		)
	else:
		var b := spr.create_tween()
		b.tween_property(spr, "modulate", Color(1.4, 1.5, 1.2), 0.15)
		b.tween_property(spr, "modulate", Color.WHITE, 0.4)
