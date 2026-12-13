extends MenuScreen
## ガチャ（docs/design/Gacha.dc.html の5コマ、DESIGN 7章「ガチャの表示と取引」）。
## 取引（G消費・抽選・解放・重複）は Game.gacha() で先に確定し、演出は確定済みの結果を再生するだけ。
## 1) 筐体 → 2) 投入・クランク3段・カプセル落下と揺れ（色で最高レアを予告） → 3) 開封（光の筋・閃光、SR以上はジングル）
## → 4) カードめくりと登場（登場リング・枠・星・NEW） → 5) 10連はカード一覧（タップで個別に再生）。スキップ可。

const STARS := {"N": 1, "R": 2, "SR": 3, "SSR": 4, "UR": 5}
const RCOL := {"N": Color("#c8c8c8"), "R": Color("#5aa0f0"), "SR": Color("#c79aff"), "SSR": Color("#ffd45c"), "UR": Color("#ff9ad8")}
const RANK := ["N", "R", "SR", "SSR", "UR"]

var stage: Control          # 演出の舞台（本文いっぱい）
var backdrop: TextureRect
var machine: TextureRect
var side: VBoxContainer
var fx: Control
var skip_btn: GameButton
var _results: Array = []
var _busy := false
var _skip := false


func title() -> String:
	return "ガチャ"


func subtitle() -> String:
	return "ゴーレムを仲間にしよう。UR は合成でのみ手に入ります"


func header_extra(row: HBoxContainer) -> void:
	row.add_child(GoldChip.new())


func build_body(b: Control) -> void:
	stage = Control.new()
	stage.size = b.size
	stage.clip_contents = true
	b.add_child(stage)
	backdrop = image(UIKit.tex("res://assets/images/ui/gacha/backdrop.png"), true)
	backdrop.size = b.size
	stage.add_child(backdrop)
	fx = Control.new()
	fx.size = b.size
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	skip_btn = GameButton.make("スキップ ▶▶", UIKit.BTN_BROWN.merged({"radius": 16.0, "font_size": 13, "weight": 900}))
	skip_btn.size = Vector2(130, 36)
	skip_btn.position = Vector2(b.size.x - 142, 10)
	skip_btn.visible = false
	skip_btn.pressed.connect(func() -> void: _skip = true)
	_show_top()


# ---------------- 1) 筐体 ----------------

func _clear_stage() -> void:
	if skip_btn.get_parent():
		skip_btn.get_parent().remove_child(skip_btn)
	for c in stage.get_children():
		if c != backdrop:
			c.queue_free()
	fx = Control.new()
	fx.size = stage.size
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.add_child(fx)
	stage.add_child(skip_btn)
	skip_btn.visible = false


func _show_top() -> void:
	_clear_stage()
	backdrop.modulate = Color.WHITE
	var spot := GlowSpot.new()
	spot.color = Color(1.0, 0.85, 0.55, 0.35)
	spot.size = Vector2(520, 520)
	spot.position = Vector2(60, 20)
	stage.add_child(spot)
	machine = image(UIKit.tex("res://assets/images/ui/gacha_machine.png"))
	machine.size = Vector2(340, 510)
	machine.position = Vector2(150, 30)
	machine.pivot_offset = Vector2(170, 400)
	stage.add_child(machine)
	stage.move_child(fx, -1)
	var idle := create_tween().set_loops()
	idle.tween_property(machine, "rotation", deg_to_rad(0.8), 1.4).set_trans(Tween.TRANS_SINE)
	idle.tween_property(machine, "rotation", deg_to_rad(-0.8), 1.4).set_trans(Tween.TRANS_SINE)
	machine.set_meta("idle", idle)
	var panel := GradBox.new()
	panel.top_color = Color(0.04, 0.03, 0.02, 0.82)
	panel.bottom_color = Color(0.04, 0.03, 0.02, 0.9)
	panel.border_color = UIKit.GOLD_DARK
	panel.radius = 16.0
	panel.position = Vector2(stage.size.x - 420, 40)
	panel.size = Vector2(390, stage.size.y - 80)
	stage.add_child(panel)
	side = VBoxContainer.new()
	side.position = Vector2(20, 18)
	side.size = Vector2(350, panel.size.y - 36)
	side.add_theme_constant_override("separation", 10)
	panel.add_child(side)
	side.add_child(UIKit.outlined(UIKit.label("ゴーレムガチャ", 26, UIKit.GOLD, 900), Color("#3a1a06"), 6))
	side.add_child(UIKit.label("ガチャで出るのは30体（N・R・SR・SSR）。", 12, UIKit.MUTED, 700))
	var rates := HBoxContainer.new()
	rates.add_theme_constant_override("separation", 6)
	for r: String in ["N", "R", "SR", "SSR"]:
		var l := UIKit.label("%s %d%%" % [r, int(round(float(Game.repo.gacha["rarity_weights"][r]) * 100))], 12, Color("#1a1206"), 900)
		var st := UIKit.pill(RCOL[r], 8)
		st.content_margin_left = 8
		st.content_margin_right = 8
		rates.add_child(UIKit.panel(l, st))
	side.add_child(rates)
	var owned := 0
	for gid: String in Game.repo.gacha["pool"]:
		if Game.state.golems[gid]["unlocked"]:
			owned += 1
	side.add_child(UIKit.label("入手済み %d / %d" % [owned, (Game.repo.gacha["pool"] as Array).size()], 13, UIKit.CREAM, 800))
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	side.add_child(sp)
	var one := _pull_button("1回", int(Game.repo.gacha["single_cost"]), UIKit.BTN_GREEN)
	one.pressed.connect(func() -> void: _pull(1))
	side.add_child(one)
	var ten := _pull_button("10連", int(Game.repo.gacha["ten_cost"]), {"top": Color("#ffe7a3"), "bottom": Color("#e0a23a"), "border": Color("#6e4a10"), "color": Color("#3a2405")})
	ten.glow_color = Color(1.0, 0.83, 0.36, 0.5)
	ten.pressed.connect(func() -> void: _pull(10))
	side.add_child(ten)
	side.add_child(UIKit.label("演出はスキップできます。結果は先に確定して保存されます。", 11, UIKit.MUTED, 700))


func _pull_button(label: String, cost: int, style: Dictionary) -> GameButton:
	var b := GameButton.make("%s　%s" % [label, UIKit.fmt(cost)], style.merged({"radius": 16.0, "font_size": 22, "weight": 900, "lip": 6.0}), UIKit.tex("res://assets/images/ui/coin.png"), 30.0)
	b.custom_minimum_size = Vector2(0, 64)
	if Game.state.gold < cost:
		b.modulate = Color(0.6, 0.6, 0.6)
	return b


# ---------------- 2) 投入・クランク・カプセル ----------------

func _pull(n: int) -> void:
	if _busy:
		return
	var res := Game.gacha(n)
	if res.is_empty():
		Toast.show_text("ゴールドが足りません", UIKit.RED)
		return
	_results = res
	_busy = true
	_skip = false
	_side_out()
	skip_btn.visible = true
	var top := _top_rarity()
	var idle: Tween = machine.get_meta("idle")
	idle.kill()
	Sfx.play("gacha_insert")
	var tw := create_tween()
	tw.tween_property(machine, "position", Vector2((stage.size.x - 340) * 0.5, 30), 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(machine, "scale", Vector2(1.08, 1.08), 0.45)
	await _wait(tw)
	for i in 3:  # クランク3段：段ごとに筐体が沈んで戻る
		if _skip:
			break
		Sfx.play("gacha_crank_0%d" % (i + 1))
		var c := create_tween()
		c.tween_property(machine, "rotation", deg_to_rad(-2.5 if i % 2 == 0 else 2.5), 0.08)
		c.parallel().tween_property(machine, "scale", Vector2(1.1, 1.05), 0.08)
		c.tween_property(machine, "rotation", 0.0, 0.14).set_trans(Tween.TRANS_BACK)
		c.parallel().tween_property(machine, "scale", Vector2(1.08, 1.08), 0.14)
		await _wait(c)
		await _sleep(0.12)
	if not _skip:
		await _capsule(top)
	if not _skip:
		await _open(top)
	skip_btn.visible = _results.size() > 1 and not _skip
	if _results.size() == 1:
		await _reveal(_results[0], true)
	else:
		await _grid()
	_busy = false


func _top_rarity() -> String:
	var best := 0
	for r: Dictionary in _results:
		best = maxi(best, RANK.find(String(Game.repo.golems[r["id"]]["rarity"])))
	return RANK[best]


func _side_out() -> void:
	var panel := side.get_parent() as Control
	var tw := create_tween()
	tw.tween_property(panel, "position:x", stage.size.x + 20, 0.3).set_ease(Tween.EASE_IN)


func _capsule(top: String) -> void:
	## 予告：SR 以上は最高レアの色、それ以下は N/R の色。SSR 以上は揺れが増えて光る
	var tease := top if RANK.find(top) >= 2 else ("R" if top == "R" else "N")
	var cap := image(UIKit.tex("res://assets/images/ui/gacha/capsule_%s.png" % tease))
	cap.size = Vector2(150, 150)
	cap.pivot_offset = Vector2(75, 75)
	var land := Vector2((stage.size.x - 150) * 0.5, stage.size.y - 200)
	cap.position = Vector2(land.x + 30, 330)
	cap.scale = Vector2(0.4, 0.4)
	stage.add_child(cap)
	stage.move_child(fx, -1)
	stage.move_child(skip_btn, -1)
	Sfx.play("gacha_roll")
	var tw := create_tween()
	tw.tween_property(cap, "position", land + Vector2(0, -40), 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(cap, "scale", Vector2(1.0, 1.0), 0.35)
	tw.parallel().tween_property(machine, "modulate", Color(0.6, 0.55, 0.5), 0.35)
	tw.tween_property(cap, "position", land, 0.18).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	await _wait(tw)
	Sfx.play("gacha_capsule_drop")
	_dust(land + Vector2(75, 140))
	var shakes := 2 + (2 if RANK.find(top) >= 3 else 0)
	for i in shakes:
		if _skip:
			break
		await _sleep(0.35 if i > 0 else 0.25)
		Sfx.play("gacha_capsule_shake", 1.0 + i * 0.06)
		var s := create_tween()
		for k in 3:
			s.tween_property(cap, "rotation", deg_to_rad(12 - k * 3), 0.05)
			s.tween_property(cap, "rotation", deg_to_rad(-12 + k * 3), 0.05)
		s.tween_property(cap, "rotation", 0.0, 0.05)
		if RANK.find(top) >= 3:
			s.parallel().tween_property(cap, "modulate", Color(1.6, 1.4, 1.0), 0.15)
		await _wait(s)
	cap.set_meta("capsule", true)


# ---------------- 3) 開封 ----------------

func _open(top: String) -> void:
	var col: Color = RCOL[top]
	var center := Vector2(stage.size.x * 0.5, stage.size.y - 125)
	var rays := Rays.new()
	rays.color = Color(col.r, col.g, col.b, 0.0)
	rays.count = 16
	rays.size = Vector2(1400, 1400)
	rays.position = center - rays.size * 0.5
	fx.add_child(rays)
	var lines := SpeedLines.new()
	lines.size = stage.size
	lines.center = center
	fx.add_child(lines)
	var radial := SpriteSheetFx.spawn(fx, "gacha_radial", center, maxf(stage.size.x, stage.size.y) * 1.25, 1.4, true)
	if radial:
		radial.modulate.a = 0.45
	SpriteSheetFx.spawn(fx, "gacha_rays", center, 480.0, 0.8)
	SpriteSheetFx.spawn(fx, "gacha_sparkle", center, 420.0, 0.8)
	Sfx.play("gacha_open_%s" % top)
	if RANK.find(top) >= 2:
		Sfx.play("jingle_gacha_rare", 1.0, 0.8)
	var tw := create_tween().set_parallel()
	tw.tween_property(rays, "color:a", 0.35 if RANK.find(top) >= 3 else 0.2, 0.25)
	tw.tween_property(backdrop, "modulate", Color(0.45, 0.4, 0.38), 0.25)
	await _wait(tw)
	for c in stage.get_children():
		if c is TextureRect and c.has_meta("capsule"):
			var p := create_tween().set_parallel()
			p.tween_property(c, "scale", Vector2(1.6, 1.6), 0.18)
			p.tween_property(c, "modulate:a", 0.0, 0.18)
			p.chain().tween_callback(c.queue_free)
	if top == "UR":
		Sfx.play("gacha_rainbow")
		SpriteSheetFx.spawn(fx, "gacha_rainbow", center, 620.0, 1.1)
	_flash(col)
	_confetti(center, RANK.find(top) >= 3)
	await _sleep(0.55)
	var out := create_tween().set_parallel()
	out.tween_property(machine, "modulate:a", 0.0, 0.25)
	out.tween_property(lines, "modulate:a", 0.0, 0.4)
	await _wait(out)


func _flash(col: Color) -> void:
	var f := ColorRect.new()
	f.color = Color(1, 1, 1, 0.0).lerp(col, 0.25)
	f.size = stage.size
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fx.add_child(f)
	var tw := create_tween()
	tw.tween_property(f, "color:a", 0.95, 0.06)
	tw.tween_property(f, "color:a", 0.0, 0.5)
	tw.tween_callback(f.queue_free)


func _confetti(center: Vector2, rich: bool) -> void:
	for i in (3 if rich else 1):
		var sheet := SpriteSheetFx.spawn(fx, "gacha_confetti", center + Vector2(randf_range(-40, 40), randf_range(-24, 24)), 430.0 if rich else 320.0, 1.2)
		if sheet:
			sheet.rotation = randf_range(-0.35, 0.35)
	var cols := [Color("#ffd45c"), Color("#ff8ad0"), Color("#7af0ff"), Color("#a8f08a"), Color("#c79aff"), Color.WHITE]
	for i in (60 if rich else 24):
		var p := Polygon2D.new()
		var w := randf_range(4, 8)
		p.polygon = PackedVector2Array([Vector2(-w, -w * 0.5), Vector2(w, -w * 0.5), Vector2(w, w * 0.5), Vector2(-w, w * 0.5)])
		p.color = cols[i % cols.size()]
		p.position = center
		fx.add_child(p)
		var a := randf_range(-PI, 0.0)
		var d := randf_range(180, 520)
		var tw := p.create_tween().set_parallel()
		tw.tween_property(p, "position", center + Vector2(cos(a), sin(a)) * d + Vector2(0, 120), randf_range(0.9, 1.5)).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		tw.tween_property(p, "rotation", randf_range(-8, 8), 1.4)
		tw.tween_property(p, "modulate:a", 0.0, 0.5).set_delay(0.9)
		tw.chain().tween_callback(p.queue_free)


func _dust(at: Vector2) -> void:
	for i in 8:
		var p := Polygon2D.new()
		var pts := PackedVector2Array()
		for k in 10:
			pts.append(Vector2(cos(TAU * k / 10.0), sin(TAU * k / 10.0)) * randf_range(8, 14))
		p.polygon = pts
		p.color = Color(0.9, 0.82, 0.68, 0.6)
		p.position = at
		fx.add_child(p)
		var dir := Vector2(randf_range(-1, 1), randf_range(-0.4, 0)).normalized()
		var tw := p.create_tween().set_parallel()
		tw.tween_property(p, "position", at + dir * randf_range(40, 90), 0.5).set_ease(Tween.EASE_OUT)
		tw.tween_property(p, "scale", Vector2(2, 2), 0.5)
		tw.tween_property(p, "modulate:a", 0.0, 0.5)
		tw.chain().tween_callback(p.queue_free)


# ---------------- 4) カードめくりと登場 ----------------

func _reveal(r: Dictionary, final: bool) -> void:
	_clear_stage()
	var gid := String(r["id"])
	var g: Dictionary = Game.repo.golems[gid]
	var rar := String(g["rarity"])
	var col: Color = RCOL[rar]
	backdrop.modulate = Color(0.35, 0.3, 0.3)
	var center := Vector2(stage.size.x * 0.42, stage.size.y * 0.5)
	var rays := Rays.new()
	rays.color = Color(col.r, col.g, col.b, 0.22 if RANK.find(rar) >= 2 else 0.1)
	rays.size = Vector2(1400, 1400)
	rays.position = center - rays.size * 0.5
	stage.add_child(rays)
	var ring := image(UIKit.tex("res://assets/images/ui/gacha/reveal_%s.png" % rar))
	ring.size = Vector2(560, 360)
	ring.position = center + Vector2(-280, 60)
	ring.pivot_offset = Vector2(280, 180)
	ring.scale = Vector2(0.2, 0.2)
	stage.add_child(ring)
	# カード：裏面→めくり→表（立ち絵＋レア度別の枠）
	var card := Control.new()
	card.size = Vector2(300, 450)
	card.position = center - Vector2(150, 225)
	card.pivot_offset = Vector2(150, 225)
	stage.add_child(card)
	var back := image(UIKit.tex("res://assets/images/ui/gacha/card_back.png"))
	back.size = card.size
	card.add_child(back)
	var face := Control.new()
	face.size = card.size
	face.visible = false
	card.add_child(face)
	var fbg := GradBox.new()
	fbg.top_color = Color("#2b2016").lerp(col, 0.35)
	fbg.bottom_color = Color("#120c07")
	fbg.border_width = 0.0
	fbg.radius = 18.0
	fbg.position = Vector2(26, 26)
	fbg.size = card.size - Vector2(52, 52)
	face.add_child(fbg)
	var por := image(Game.golem_texture(gid))
	por.size = Vector2(270, 360)
	por.position = Vector2(15, 45)
	por.pivot_offset = Vector2(135, 200)
	face.add_child(por)
	var frame := image(UIKit.tex("res://assets/images/ui/frame_card_%s.png" % rar))
	frame.size = card.size
	face.add_child(frame)
	stage.move_child(fx, -1)
	stage.move_child(skip_btn, -1)
	card.scale = Vector2(0.3, 0.3)
	card.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(card, "scale", Vector2(1, 1), 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(card, "modulate:a", 1.0, 0.2)
	if not _skip:
		tw.tween_interval(0.25)
	tw.tween_callback(func() -> void: Sfx.play("gacha_card_flip"))
	tw.tween_property(card, "scale:x", 0.0, 0.14).set_ease(Tween.EASE_IN)
	tw.tween_callback(func() -> void:
		back.visible = false
		face.visible = true)
	tw.tween_property(card, "scale:x", 1.0, 0.16).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func() -> void:
		Sfx.play("gacha_reveal")
		_flash(col))
	tw.parallel().tween_property(ring, "scale", Vector2(1, 1), 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(por, "scale", Vector2(1.06, 1.06), 0.35).from(Vector2(0.7, 0.7))
	await _wait(tw)
	# 情報欄：名前・星・レア度・役割・能力・NEW／重複
	var info := VBoxContainer.new()
	info.position = Vector2(stage.size.x * 0.66, 120)
	info.size = Vector2(stage.size.x * 0.3, 300)
	info.add_theme_constant_override("separation", 10)
	stage.add_child(info)
	if r["new"]:
		var nw := UIKit.label("NEW!", 22, Color.WHITE, 900)
		var ns := UIKit.pill(Color("#e0453a"), 10)
		ns.content_margin_left = 14
		ns.content_margin_right = 14
		var np := UIKit.panel(nw, ns)
		np.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		info.add_child(np)
	var stars := StarRow.new(STARS[rar])
	info.add_child(stars)
	info.add_child(UIKit.outlined(UIKit.label(String(g["name"]), 34, Color.WHITE, 900), Color("#1a1206"), 8))
	var d: Dictionary = Game.designs.get(gid, {})
	var sub := "%s ｜ %s" % [rar, g["role"]]
	info.add_child(UIKit.label(sub, 15, col, 900))
	var concept := UIKit.label(String(d.get("concept_ja", g["ability_text"])).split("。")[0] + "。", 13, UIKit.CREAM, 700)
	concept.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	concept.custom_minimum_size = Vector2(stage.size.x * 0.3, 0)
	info.add_child(concept)
	info.add_child(UIKit.label("能力：%s" % g["ability_text"], 13, UIKit.MUTED, 800))
	if not r["new"]:
		info.add_child(UIKit.label("重複 +1（合成の素材に使えます）", 13, UIKit.GOLD, 800))
	info.modulate.a = 0.0
	var it := create_tween()
	it.tween_property(info, "modulate:a", 1.0, 0.25)
	await _wait(it)
	skip_btn.visible = false
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.position = Vector2(stage.size.x * 0.66, stage.size.y - 90)
	stage.add_child(row)
	if final:
		var again := GameButton.make("もう一度", UIKit.BTN_GREEN.merged({"radius": 14.0, "font_size": 16, "weight": 900}))
		again.custom_minimum_size = Vector2(150, 50)
		again.pressed.connect(func() -> void:
			_show_top()
			_pull(1))
		row.add_child(again)
		var done := GameButton.make("閉じる", UIKit.BTN_BROWN.merged({"radius": 14.0, "font_size": 16, "weight": 900}))
		done.custom_minimum_size = Vector2(120, 50)
		done.pressed.connect(_show_top)
		row.add_child(done)
	else:
		var back_b := GameButton.make("一覧に戻る", UIKit.BTN_BROWN.merged({"radius": 14.0, "font_size": 16, "weight": 900}))
		back_b.custom_minimum_size = Vector2(160, 50)
		back_b.pressed.connect(func() -> void: _grid(true))
		row.add_child(back_b)


# ---------------- 5) 10連の結果 ----------------

func _grid(instant := false) -> void:
	_clear_stage()
	backdrop.modulate = Color(0.45, 0.4, 0.38)
	var g := GridContainer.new()
	g.columns = 5
	g.add_theme_constant_override("h_separation", 14)
	g.add_theme_constant_override("v_separation", 14)
	stage.add_child(g)
	var cards: Array = []
	for r: Dictionary in _results:
		var c := _mini_card(r)
		g.add_child(c)
		cards.append(c)
	await get_tree().process_frame
	g.position = Vector2((stage.size.x - g.size.x) * 0.5, 30)
	skip_btn.visible = not instant
	stage.move_child(skip_btn, -1)
	for c: Control in cards:
		if instant or _skip:
			c.call("flip", true)
			continue
		c.call("flip", false)
		await _sleep(0.16 + (0.25 if c.get_meta("rank") >= 3 else 0.0))
	skip_btn.visible = false
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var again := GameButton.make("もう一度10連　%s" % UIKit.fmt(int(Game.repo.gacha["ten_cost"])), {"top": Color("#ffe7a3"), "bottom": Color("#e0a23a"), "border": Color("#6e4a10"), "color": Color("#3a2405"), "radius": 14.0, "font_size": 16, "weight": 900}, UIKit.tex("res://assets/images/ui/coin.png"), 22.0)
	again.custom_minimum_size = Vector2(0, 50)
	again.pressed.connect(func() -> void:
		_show_top()
		_pull(10))
	row.add_child(again)
	var done := GameButton.make("閉じる", UIKit.BTN_BROWN.merged({"radius": 14.0, "font_size": 16, "weight": 900}))
	done.custom_minimum_size = Vector2(120, 50)
	done.pressed.connect(_show_top)
	row.add_child(done)
	stage.add_child(row)
	await get_tree().process_frame
	row.position = Vector2((stage.size.x - row.size.x) * 0.5, stage.size.y - 66)
	var hint := UIKit.label("カードをタップすると登場演出をもう一度見られます", 12, UIKit.MUTED, 700)
	hint.position = Vector2(20, stage.size.y - 52)
	stage.add_child(hint)


func _mini_card(r: Dictionary) -> Control:
	var gid := String(r["id"])
	var rar := String(Game.repo.golems[gid]["rarity"])
	var c := MiniCard.new()
	c.setup(gid, rar, bool(r["new"]), RCOL[rar], STARS[rar])
	c.set_meta("rank", RANK.find(rar))
	c.tapped.connect(func() -> void:
		_skip = false
		_reveal(r, false))
	return c


# ---------------- 補助 ----------------

func _sleep(sec: float) -> void:
	if _skip:
		return
	await get_tree().create_timer(sec).timeout


func _wait(tw: Tween) -> void:
	if _skip:
		tw.custom_step(10.0)
		return
	while tw.is_valid() and tw.is_running():
		if _skip:
			tw.custom_step(10.0)
			return
		await get_tree().process_frame
