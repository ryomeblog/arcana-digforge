class_name MiningView
extends Control
## 採掘断面（右 30%）。採掘所ごとの背景、4つの穴で採掘中のモグラ、鉱石の獲得演出。
## モグラは 30 フレームのカットアウト採掘アニメ（assets/images/moles/moleN_dig_sheet.png）を再生する。
## ゴンタは _work/rig/mole1_v2、ほかは tools/assets/mole_parts.py がゴンタの骨組みで焼き出したもの。
## シートがまだ無いモグラは、立ち絵にツルハシを振る仮の動き（GolemRig.setup_digger）を付ける。

const MOLE_SHEET := "res://assets/images/moles/mole%d_sheet"
const DIG_SHEET := "res://assets/images/moles/mole%d_dig_sheet.png"
const DIG_META := "res://assets/images/moles/mole%d_dig.json"
const DIG_FRAMES := 30
const HOLE_X := [0.135, 0.382, 0.629, 0.877]  ## 背景画像（1152×720）の坑道の中心
const FLOOR_Y := 0.885                         ## 坑道の床の高さ（画像の上からの割合）

var bg: TextureRect
var mine_btn: GameButton
var ore_row: HBoxContainer
var holes: Array = []       # [{root, sprite, name, bar, mole_index}]
var fx: Control
var _mine_id := ""
var _sheets: Dictionary = {}  # look -> {tex, ground}（無ければ空の辞書）


## モグラの見た目（look 0〜7）ごとの採掘シートと足元の位置。無ければ {}
func _dig_sheet(look: int) -> Dictionary:
	if not _sheets.has(look):
		var d := {}
		var n := look + 1
		var unified := MOLE_SHEET % n
		if ResourceLoader.exists(unified + ".png") and FileAccess.file_exists(unified + ".json"):
			var um: Variant = JSON.parse_string(FileAccess.get_file_as_string(unified + ".json"))
			if um is Dictionary and (um as Dictionary).has("ground"):
				var anims: Dictionary = (um as Dictionary).get("animations", {})
				if anims.has("dig"):
					var clip: Dictionary = anims["dig"]
					var total := 0
					for a: Dictionary in anims.values():
						total += int(a.get("frames", 1))
					d = {"tex": UIKit.tex(unified + ".png"), "ground": Vector2(um["ground"][0], um["ground"][1]),
						"impact": int(clip.get("impact_frame", 14)), "start": int(clip.get("start", 0)), "frames": int(clip.get("frames", DIG_FRAMES)),
						"hframes": maxi(1, int(um.get("columns", 1))), "vframes": maxi(1, int(ceil(float(total) / maxf(1.0, float(um.get("columns", 1))))))}
		if d.is_empty():
			var path := DIG_SHEET % n
			if ResourceLoader.exists(path):
				var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIG_META % n))
				if meta is Dictionary and (meta as Dictionary).has("ground"):
					d = {"tex": UIKit.tex(path), "ground": Vector2(meta["ground"][0], meta["ground"][1]), "impact": int(meta.get("impact_frame", 14)),
						"start": 0, "frames": DIG_FRAMES, "hframes": DIG_FRAMES, "vframes": 1}
		_sheets[look] = d
	return _sheets[look]


func _ready() -> void:
	clip_contents = true
	bg = TextureRect.new()
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var top := HBoxContainer.new()
	top.position = Vector2(10, 8)
	top.add_theme_constant_override("separation", 6)
	add_child(top)
	mine_btn = GameButton.make("", {"top": Color(0, 0, 0, 0.78), "bottom": Color(0, 0, 0, 0.78), "border": UIKit.GOLD_DARK, "radius": 13.0, "lip": 0.0, "font_size": 12})
	mine_btn.custom_minimum_size = Vector2(0, 26)
	mine_btn.border_width = 1.0
	mine_btn.pressed.connect(func() -> void: MenuHost.open("mine"))
	top.add_child(mine_btn)
	ore_row = HBoxContainer.new()
	ore_row.add_theme_constant_override("separation", 4)
	top.add_child(ore_row)
	var layer := Control.new()
	layer.name = "Holes"
	layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(layer)
	for i in Rules.DIG_SPOTS:
		holes.append(_make_hole(layer))
	fx = Control.new()
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fx)
	resized.connect(_layout)
	Game.ore_gained.connect(_on_ore)
	Game.mole_level_up.connect(_on_level)
	Game.state_changed.connect(_refresh)
	_refresh()
	_layout()


func _make_hole(parent: Control) -> Dictionary:
	var stage := Control.new()
	stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var hit := Control.new()  # 穴のあたりをクリックすると配置画面を開く
	hit.position = Vector2(-50, -110)
	hit.size = Vector2(100, 140)
	hit.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	hit.tooltip_text = "モグラの配置を変える"
	hit.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			MenuHost.open("assign"))
	stage.add_child(hit)
	parent.add_child(stage)
	var spr := Sprite2D.new()
	stage.add_child(spr)
	var name_l := UIKit.outlined(UIKit.label("", 11), Color(0, 0, 0, 0.9), 4)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_l.size = Vector2(120, 16)
	stage.add_child(name_l)
	var bar := UIKit.bar(84, 6, 1.0, Color("#c8f09a"), Color("#6fae45"))
	stage.add_child(bar)
	return {"stage": stage, "sprite": spr, "name": name_l, "bar": bar, "mole": -1, "t": randf()}


func _layout() -> void:
	## 背景は幅いっぱい・下端合わせ（上側の地層を切る）。穴は背景の4つの坑道の中心に置く
	var bw := size.x
	var bh := bw * 720.0 / 1152.0
	if bh < size.y:
		bh = size.y
		bw = bh * 1152.0 / 720.0
	bg.set_anchors_preset(Control.PRESET_TOP_LEFT)
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.size = Vector2(bw, bh)
	bg.position = Vector2((size.x - bw) * 0.5, size.y - bh)
	var floor_y := bg.position.y + bh * FLOOR_Y
	for k in holes.size():
		var h: Dictionary = holes[k]
		var cx: float = bg.position.x + bw * HOLE_X[k]
		var st: Control = h["stage"]
		st.position = Vector2(cx, floor_y)
		h["sprite"].position = Vector2(0, 4)
		h["name"].position = Vector2(-60, 6)
		h["bar"].position = Vector2(-42, 24)
	fx.size = size


func _refresh() -> void:
	var s := Game.state
	if s.mine_id != _mine_id:
		_mine_id = s.mine_id
		bg.texture = UIKit.tex("res://assets/images/bg/mine/%s.png" % _mine_id)
	var m: Dictionary = Game.repo.mines[s.mine_id]
	mine_btn.label.text = String(m["name"])
	for c in ore_row.get_children():
		c.queue_free()
	for oid: String in m["ore_ids"]:
		ore_row.add_child(_ore_chip(oid))
	var digging: Array = []
	for i in s.moles.size():
		if s.moles[i]["digging"]:
			digging.append(i)
	for k in holes.size():
		var h: Dictionary = holes[k]
		h["mole"] = digging[k] if k < digging.size() else -1
		var spr: Sprite2D = h["sprite"]
		if h["mole"] < 0:
			spr.visible = false
			if h.has("rig"):
				(h["rig"] as GolemRig).queue_free()
				h.erase("rig")
				h["rig_look"] = -1
			h["name"].text = ""
			h["bar"].visible = false
			continue
		var mo: Dictionary = s.moles[h["mole"]]
		spr.visible = true
		h["bar"].visible = true
		var look := int(mo["look"])
		var dig := _dig_sheet(look)
		if not dig.is_empty():
			spr.texture = dig["tex"]
			spr.hframes = int(dig.get("hframes", DIG_FRAMES))
			spr.vframes = int(dig.get("vframes", 1))
			# 足元（moleN_dig.json の ground）を原点に合わせる
			spr.scale = Vector2.ONE * 0.58  # 立ち絵のモグラ（高さ92px）と大きさをそろえる
			spr.offset = Vector2(128.0, 128.0) - (dig["ground"] as Vector2)
			spr.centered = true
			h["impact"] = int(dig["impact"])
			h["start"] = int(dig.get("start", 0))
			h["frames"] = int(dig.get("frames", DIG_FRAMES))
		else:
			spr.visible = false
			if h.get("rig_look", -1) != look:
				if h.has("rig"):
					(h["rig"] as GolemRig).queue_free()
				var rig := GolemRig.new()
				rig.setup_digger(Game.mole_texture(look), 92.0)
				rig.position = Vector2(0, 4)
				rig.fx_request.connect(func(_r: GolemRig, _e: Dictionary) -> void: _dig_hit(h))
				(h["stage"] as Control).add_child(rig)
				h["rig"] = rig
				h["rig_look"] = look
		if not dig.is_empty() and h.has("rig"):
			(h["rig"] as GolemRig).queue_free()
			h.erase("rig")
			h["rig_look"] = -1
		h["is_sheet"] = not dig.is_empty()


func _ore_chip(oid: String) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 2)
	var t: Texture2D = Game.ore_texture(oid)
	if t:
		var tr := TextureRect.new()
		tr.texture = t
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(22, 22)
		row.add_child(tr)
	var l := UIKit.label("", 12)
	l.name = "N"
	l.set_meta("oid", oid)
	l.set_meta("name", "" if t else String(Game.repo.ores[oid]["name"]) + " ")
	row.add_child(l)
	var st := UIKit.pill(Color(0, 0, 0, 0.7), 12)
	st.content_margin_left = 2 if t else 10
	st.content_margin_right = 10
	st.content_margin_top = 1
	st.content_margin_bottom = 1
	var p := UIKit.panel(row, st)
	p.custom_minimum_size = Vector2(0, 24)
	return p


func _process(delta: float) -> void:
	var s := Game.state
	for c in ore_row.get_children():
		var l: Label = c.get_child(0).get_node_or_null("N")
		if l:
			l.text = "%s%s" % [l.get_meta("name"), UIKit.fmt(s.ore(String(l.get_meta("oid"))))]
	for h: Dictionary in holes:
		var i := int(h["mole"])
		if i < 0 or i >= s.moles.size():
			continue
		var mo: Dictionary = s.moles[i]
		var hmax := Rules.stamina_max(int(mo["level"]), int(mo["rebirth"]))
		var ratio := float(mo["stamina"]) / hmax
		UIKit.set_bar(h["bar"], ratio)
		h["name"].text = "%s Lv.%d" % [Game.mole_name(int(mo["look"])), int(mo["level"])]
		# 1回の採掘（30f = 1秒）を実効速度に合わせて回す。疲れると遅くなる
		var speed := Game.mining.effective_speed(s, mo)
		var rate := clampf(speed / (Rules.BASE_SPEED * 1.25), 0.35, 2.0)  # 元気な Lv.1 で 0.8 倍（1回 1.25 秒）
		h["t"] = fmod(float(h["t"]) + delta * rate, 1.0)
		var spr: Sprite2D = h["sprite"]
		if h.get("is_sheet", false):
			var count := int(h.get("frames", DIG_FRAMES))
			var start := int(h.get("start", 0))
			var f := int(float(h["t"]) * count) % count
			var hit := int(h.get("impact", 14))
			if f == hit and spr.frame != start + hit:  # ツルハシが当たるフレーム（impact_frame）
				_dig_hit(h)
			spr.frame = start + f
			spr.rotation = 0.0
		elif h.has("rig"):
			(h["rig"] as GolemRig).set_speed(rate)


func _dig_hit(h: Dictionary) -> void:
	## ツルハシが当たった瞬間：土煙と音
	Sfx.play_throttled("dig_hit_0%d" % randi_range(1, 5), 0.05, randf_range(0.95, 1.05), 0.22)
	var st: Control = h["stage"]
	if SpriteSheetFx.spawn(st, "dig_dust", Vector2(-34, -6), 58.0, 0.45):
		return
	for i in 5:
		var p := Polygon2D.new()
		var pts := PackedVector2Array()
		for k in 8:
			pts.append(Vector2(cos(TAU * k / 8.0), sin(TAU * k / 8.0)) * randf_range(3.0, 6.0))
		p.polygon = pts
		p.color = Color(0.78, 0.62, 0.45, 0.75)
		p.position = Vector2(-34 + randf_range(-6, 6), 0)
		st.add_child(p)
		var d := Vector2(randf_range(-1.0, 0.4), randf_range(-0.9, -0.3)).normalized() * randf_range(14, 26)
		var tw := p.create_tween().set_parallel()
		tw.tween_property(p, "position", p.position + d, 0.4).set_ease(Tween.EASE_OUT)
		tw.tween_property(p, "scale", Vector2(1.8, 1.8), 0.4)
		tw.tween_property(p, "modulate:a", 0.0, 0.4)
		tw.chain().tween_callback(p.queue_free)


func _fake_swing(spr: Sprite2D, t: float) -> void:
	## 立ち絵しかないモグラの仮の振り：溜め（後傾）→振り下ろし（前傾＋沈み）→反動
	var rot := 0.0
	var dy := 0.0
	if t < 0.45:
		rot = -0.10 * (t / 0.45)
	elif t < 0.55:
		var q := (t - 0.45) / 0.1
		rot = lerpf(-0.10, 0.14, q)
		dy = q * 4.0
	else:
		var q2 := (t - 0.55) / 0.45
		rot = lerpf(0.14, 0.0, q2)
		dy = (1.0 - q2) * 4.0
	spr.rotation = rot
	spr.position.y = 4.0 + dy


func _on_ore(mole: int, oid: String) -> void:
	var rare := int(Game.repo.ores[oid]["required_tier"]) >= 3
	Sfx.play_throttled("ore_get_rare" if rare else "ore_get_0%d" % randi_range(1, 3), 0.12, randf_range(0.95, 1.1), 0.3)
	for h: Dictionary in holes:
		if int(h["mole"]) != mole:
			continue
		var stage: Control = h["stage"]
		var p := stage.global_position - global_position + Vector2(0, -102)
		SpriteSheetFx.spawn(fx, "ore_pop", stage.global_position - global_position + Vector2(32, -84), 44.0, 0.65)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 2)
		var t: Texture2D = Game.ore_texture(oid)
		if t:
			var tr := TextureRect.new()
			tr.texture = t
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.custom_minimum_size = Vector2(26, 26)
			row.add_child(tr)
		row.add_child(UIKit.outlined(UIKit.label("+1" if t else "+1 " + String(Game.repo.ores[oid]["name"]), 13, UIKit.GOLD, 900), Color.BLACK, 4))
		row.position = p + Vector2(-20 + randf_range(-6, 6), 0)
		fx.add_child(row)
		var tw := row.create_tween().set_parallel()
		tw.tween_property(row, "position:y", p.y - 36, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUART)
		tw.tween_property(row, "modulate:a", 0.0, 0.3).set_delay(0.6)
		tw.chain().tween_callback(row.queue_free)
		return


func _on_level(mole: int, level: int) -> void:
	Sfx.play_throttled("mole_levelup", 0.5, 1.0, 0.5)
	for h: Dictionary in holes:
		if int(h["mole"]) == mole:
			var stage: Control = h["stage"]
			SpriteSheetFx.spawn(fx, "levelup", stage.global_position - global_position + Vector2(0, -108), 58.0, 1.0)
			var l := UIKit.outlined(UIKit.label("Lv.%d!" % level, 15, Color("#9fe0ff"), 900), Color("#0a2a40"), 5)
			l.position = stage.global_position - global_position + Vector2(-28, -140)
			fx.add_child(l)
			var tw := l.create_tween().set_parallel()
			tw.tween_property(l, "position:y", l.position.y - 24, 1.2)
			tw.tween_property(l, "modulate:a", 0.0, 0.4).set_delay(0.8)
			tw.chain().tween_callback(l.queue_free)
			var look := int(Game.state.moles[mole]["look"])
			var cheer := MoleActionSprite.create(look, "cheer", 92.0)
			if cheer != null:
				var visual: CanvasItem = h["sprite"] if h.get("is_sheet", false) else h.get("rig")
				if visual != null:
					visual.visible = false
				cheer.position = Vector2(0, 4)
				stage.add_child(cheer)
				cheer.play("cheer", false)
				cheer.finished.connect(func(_action: String) -> void:
					if visual != null:
						visual.visible = true
					cheer.queue_free()
				)
