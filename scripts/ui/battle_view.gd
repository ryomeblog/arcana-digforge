class_name BattleView
extends Control
## 戦線の描画（左 70%）。BattleSystem の状態を読むだけで、変更はしない。
## 左端に敵陣、右端に自陣（SPEC 13章）。ゴーレムは右から左へ、敵は左から右へ進む。
## 現在のモーションは立ち絵を使った仮の動き（歩行の上下動・攻撃の踏み込み・被弾の白フラッシュ）。
## カットアウトのスプライトシートが揃ったら UnitSprite 側を差し替える（TASKS 2-x）。

const GROUND := 44.0            ## ユニットの足元（下端からの距離、カンプ値）
const BG_BOTTOM := 14.0         ## 背景画像の下端（下端からの距離、カンプ値）
const ENEMY_BASE_H := 168.0
const HOME_BASE_H := 176.0
const SIZE_H := {"small": 66.0, "medium": 84.0, "large": 104.0, "huge": 124.0}

var far: TextureRect
var near: TextureRect
var enemy_base: TextureRect
var home_base: TextureRect
var village: HomeVillage
var _base_state := {"e": "", "h": ""}
var units_layer: Control
var fx_layer: Control
var fx2d: Node2D        ## 技の演出（ユニット層と同じ座標）
var enemy_bar: Control
var home_bar: Control
var enemy_text: Label
var home_text: Label
var center_pill: Label
var slots_row: HBoxContainer
var banner: Control
var _sprites: Dictionary = {}    # uid -> GolemRig
var _stage_id := ""
var _scroll := 0.0
var _shake := {"e": 0.0, "h": 0.0}


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_PASS
	far = _layer()
	near = _layer()
	village = HomeVillage.new()
	add_child(village)
	enemy_base = _base_rect()
	home_base = _base_rect()
	home_base.texture = UIKit.tex("res://assets/images/bases/home_normal.png")
	units_layer = Control.new()
	units_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(units_layer)
	fx2d = Node2D.new()
	add_child(fx2d)
	fx_layer = Control.new()
	fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fx_layer)
	_build_hud()
	resized.connect(_layout)
	Game.stepped.connect(func(_n: int) -> void: if visible: _sync())
	Game.battle_event.connect(_on_event)
	Game.state_changed.connect(_refresh_slots)
	_apply_stage()
	_refresh_slots()
	_layout()


func _layer() -> TextureRect:
	var t := TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t


func _base_rect() -> TextureRect:
	var t := TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t


func _build_hud() -> void:
	var mk := func(title: String, c_top: Color, c_bottom: Color) -> Array:
		var box := VBoxContainer.new()
		box.add_theme_constant_override("separation", 3)
		var row := HBoxContainer.new()
		row.add_child(UIKit.label(title, 13))
		var sp := Control.new()
		sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(sp)
		var val := UIKit.label("", 13)
		row.add_child(val)
		box.add_child(row)
		var b := UIKit.bar(200, 8, 1.0, c_top, c_bottom)
		box.add_child(b)
		var st := UIKit.pill(Color(0, 0, 0, 0.72), 10)
		st.content_margin_left = 10
		st.content_margin_right = 10
		st.content_margin_top = 6
		st.content_margin_bottom = 6
		var p := UIKit.panel(box, st)
		p.custom_minimum_size = Vector2(220, 0)
		add_child(p)
		return [p, b, val]
	var e: Array = mk.call("敵陣", Color("#ff9a8a"), Color("#c8453a"))
	var h: Array = mk.call("自陣", Color("#c8f09a"), Color("#6fae45"))
	e[0].position = Vector2(10, 8)
	enemy_bar = e[1]
	enemy_text = e[2]
	home_bar = h[1]
	home_text = h[2]
	h[0].name = "HomePanel"
	center_pill = UIKit.label("", 13)
	var cp := UIKit.panel(center_pill, UIKit.pill())
	cp.name = "CenterPill"
	add_child(cp)
	slots_row = HBoxContainer.new()
	slots_row.add_theme_constant_override("separation", 6)
	add_child(slots_row)


func _layout() -> void:
	var w := size.x
	var h := size.y
	var img_h := w * 540.0 / 1920.0
	for l: TextureRect in [far, near]:
		l.size = Vector2(w + 80.0, img_h)
		l.position = Vector2(-_scroll if l == far else 0.0, h - BG_BOTTOM - img_h)
	near.size.x = w
	enemy_base.size = Vector2(ENEMY_BASE_H * 512.0 / 768.0, ENEMY_BASE_H)
	enemy_base.position = Vector2(4, h - 34 - ENEMY_BASE_H)
	home_base.size = Vector2(HOME_BASE_H * 512.0 / 768.0, HOME_BASE_H)
	home_base.position = Vector2(w - 2 - home_base.size.x, h - 30 - HOME_BASE_H)
	village.size = size
	village.place(Rect2(home_base.position, home_base.size), h - 30)
	var hp: Control = get_node("HomePanel")
	hp.position = Vector2(w - 10 - hp.size.x, 8)
	var cp: Control = get_node("CenterPill")
	cp.position = Vector2((w - cp.size.x) * 0.5, 8)
	slots_row.size = slots_row.get_combined_minimum_size()  # コンテナは自分では縮まないので毎回合わせる
	slots_row.position = Vector2((w - slots_row.size.x) * 0.5, h - 6 - 58)


func lane_to_px(x: float) -> float:
	## 拠点の前面（敵 70 / 自陣 930）が拠点画像の縁に来るように写す
	var left := 150.0
	var right := size.x - 160.0
	return left + (x - BattleSystem.ENEMY_FRONT) / (BattleSystem.HOME_FRONT - BattleSystem.ENEMY_FRONT) * (right - left)


func _apply_stage() -> void:
	var st: Dictionary = Game.battle.stage(Game.state)
	if st["id"] == _stage_id:
		return
	_stage_id = st["id"]
	far.texture = UIKit.tex("res://assets/images/bg/stage/%s_far.png" % _stage_id)
	near.texture = UIKit.tex("res://assets/images/bg/stage/%s_near.png" % _stage_id)
	enemy_base.texture = UIKit.tex("res://assets/images/bases/enemy_%s_normal.png" % _stage_id)
	_base_state = {"e": "normal", "h": ""}


func _process(delta: float) -> void:
	_scroll = fmod(_scroll + delta * 4.0, 80.0)  # 遠景をゆっくり流す
	far.position.x = -_scroll
	for k in ["e", "h"]:
		_shake[k] = maxf(0.0, float(_shake[k]) - delta * 3.0)
	enemy_base.position.x = 4 + sin(Time.get_ticks_msec() * 0.06) * 3.0 * float(_shake["e"])
	home_base.position.x = size.x - 2 - home_base.size.x + sin(Time.get_ticks_msec() * 0.06) * 3.0 * float(_shake["h"])
	var b := Game.battle
	_base_texture("e", b.enemy_hp / b.enemy_max)
	_base_texture("h", b.home_hp / b.home_max)
	UIKit.set_bar(enemy_bar, b.enemy_hp / b.enemy_max)
	UIKit.set_bar(home_bar, b.home_hp / b.home_max)
	enemy_text.text = "%s / %s" % [UIKit.fmt(int(ceil(b.enemy_hp))), UIKit.fmt(int(b.enemy_max))]
	home_text.text = "%s / %s" % [UIKit.fmt(int(ceil(b.home_hp))), UIKit.fmt(int(b.home_max))]
	var st: Dictionary = b.stage(Game.state)
	var status := "ボス出現中" if b.boss_spawned else "進軍中"
	if b.result == "win":
		status = "クリア"
	elif b.result == "lose":
		status = "敗北"
	center_pill.text = "周回 %d ｜ %s" % [b.round_id, status]
	_tick_slots()


func _base_texture(side: String, ratio: float) -> void:
	## 拠点の見た目：体力 50% 超は通常、0 より上は損傷、0 で破壊（差分画像がなければ通常のまま）
	var st := "normal" if ratio > 0.5 else ("damaged" if ratio > 0.0 else "destroyed")
	if _base_state[side] == st:
		return
	var path := ("res://assets/images/bases/enemy_%s_%s.png" % [_stage_id, st]) if side == "e" else "res://assets/images/bases/home_%s.png" % st
	var t := UIKit.tex(path)
	if t == null:
		return
	var node := enemy_base if side == "e" else home_base
	var changed: bool = _base_state[side] != ""
	_base_state[side] = st
	node.texture = t
	if changed and st != "normal":  # 崩れる瞬間：白く光って揺れる
		_shake[side] = 1.5
		var tw := create_tween()
		tw.tween_property(node, "modulate", Color(2.2, 2.0, 1.8), 0.06)
		tw.tween_property(node, "modulate", Color.WHITE, 0.35)


func _sync() -> void:
	_apply_stage()
	var alive := {}
	var now := Time.get_ticks_msec() / 1000.0
	var units: Array = Game.battle.units
	for u: Dictionary in units:
		var uid := int(u["uid"])
		alive[uid] = true
		var sp: GolemRig = _sprites.get(uid)
		if sp == null:
			sp = _make_sprite(u)
			_sprites[uid] = sp
		sp.target_x = lane_to_px(float(u["x"]))
		sp.target_px = _target_of(u, units)
		sp.update_from(u, now)
	for uid: int in _sprites.keys():
		if not alive.has(uid):
			var sp: GolemRig = _sprites[uid]
			_sprites.erase(uid)
			sp.die()
	for f: Dictionary in Game.battle.floats:
		_float_text(lane_to_px(float(f["x"])), String(f["text"]), String(f["kind"]))
		if f["kind"] == "base":
			_shake["e" if float(f["x"]) < 500.0 else "h"] = 1.0
			Sfx.play_throttled("base_hit", 0.15, randf_range(0.95, 1.05), 0.45)
			SpriteSheetFx.spawn(fx2d, "base_hit", Vector2(lane_to_px(float(f["x"])), size.y - GROUND - 52), 112.0, 0.7)
		elif f["kind"] == "dmg":
			SpriteSheetFx.spawn(fx2d, "hit", Vector2(lane_to_px(float(f["x"])), size.y - GROUND - 48), 56.0, 0.35)
		elif f["kind"] == "heal":
			SpriteSheetFx.spawn(fx2d, "heal", Vector2(lane_to_px(float(f["x"])), size.y - GROUND - 52), 76.0, 0.75)
	Game.battle.floats.clear()


func _target_of(u: Dictionary, units: Array) -> Vector2:
	## 攻撃先：直近に実際に命中した対象を優先する。未命中の初回だけ、前方の最も近い相手を推定する
	if u.has("hit_x"):
		return Vector2(lane_to_px(float(u["hit_x"])), size.y - GROUND)
	var g: bool = u["side"] == "g"
	var dirx := -1.0 if g else 1.0
	var best := -1.0
	var best_d := INF
	for o: Dictionary in units:
		var same: bool = o["side"] == u["side"]
		if u["role"] == "ヒーラー":
			if not same or o["uid"] == u["uid"]:
				continue
			var r := float(o["hp"]) / float(o["max"])
			if r < best_d:
				best_d = r
				best = float(o["x"])
			continue
		if same:
			continue
		var d := (float(o["x"]) - float(u["x"])) * dirx
		if d >= -5.0 and d < best_d:
			best_d = d
			best = float(o["x"])
	if best < 0.0:
		best = BattleSystem.ENEMY_FRONT if g else BattleSystem.HOME_FRONT
	return Vector2(lane_to_px(best), size.y - GROUND)


func _make_sprite(u: Dictionary) -> GolemRig:
	var g: bool = u["side"] == "g"
	var tex: Texture2D = Game.golem_texture(u["id"]) if g else Game.enemy_texture(u["id"])
	var h := 72.0
	if g:
		h = float(SIZE_H.get(Game.golem_size(u["id"]), 84.0))
	elif u["boss"]:
		h = 118.0
	var sp := GolemRig.new()
	sp.setup(tex, h, g, String(u["id"]), String(u["role"]), float(u["interval"]))
	sp.fx_request.connect(func(rig: GolemRig, e: Dictionary) -> void: BattleFx.spawn(fx2d, rig, e))
	sp.position = Vector2(lane_to_px(float(u["x"])), size.y - GROUND)
	sp.target_x = sp.position.x
	units_layer.add_child(sp)
	if g:
		_gate_flash()
		if not _has_spawn_sheet(sp):
			SpriteSheetFx.spawn(fx2d, "spawn", sp.position + Vector2(0, -h * 0.45), h * 1.35, 0.65)
		Sfx.play_throttled("gate_open", 0.3, 1.0, 0.35)
	else:
		Sfx.play_throttled("enemy_spawn", 0.3, 1.0, 0.3)
	if bool(u.get("boss", false)):
		var aura_pos := Vector2(0, -h * 0.52)
		var aura_size := h * 1.8
		var flying := sp.is_flying()
		if flying:
			aura_pos = Vector2(0, -h * 0.5 - sp.hover_height())
			aura_size = h * 1.15
		var aura := SpriteSheetFx.spawn(sp, "boss_aura", aura_pos, aura_size, -1.0, true)
		if aura:
			if flying:
				aura.set_alpha_multiplier(0.42)  # 飛行ボスの高度感を地面リングで壊さない
			sp.move_child(aura, 0)
	return sp


func _has_spawn_sheet(sp: GolemRig) -> bool:
	var folder := "golems" if sp.is_golem else "enemies"
	for e: Dictionary in sp.design.get("effects", []):
		var effect_id := String(e.get("id", ""))
		if not effect_id.begins_with("spawn"):
			continue
		var base := "res://assets/images/fx/%s/%s_%s_sheet" % [folder, sp.gid, effect_id]
		if ResourceLoader.exists(base + ".png") and FileAccess.file_exists(base + ".json"):
			return true
	return false


func _gate_flash() -> void:
	## 出撃ゲート：生成済みなら開閉シート、なければ従来の光だけ
	var gate_pos := home_base.position + Vector2(home_base.size.x * 0.47, home_base.size.y * 0.78)
	var gate := SpriteSheetFx.spawn_sheet(fx2d, "res://assets/images/bases/home_gate_sheet", gate_pos, 40.0, 0.9)
	if gate != null:
		return
	var glow := GlowSpot.new()
	glow.color = Color(1.0, 0.7, 0.3, 0.0)
	glow.size = Vector2(110, 130)
	glow.position = Vector2(home_base.position.x - 20, size.y - GROUND - 110)
	fx_layer.add_child(glow)
	var tw := create_tween()
	tw.tween_property(glow, "color:a", 0.7, 0.12)
	tw.tween_property(glow, "color:a", 0.0, 0.45)
	tw.tween_callback(glow.queue_free)


func _float_text(px: float, text: String, kind: String) -> void:
	if not bool(Game.state.settings.get("damage_numbers", true)) and kind != "base":
		return
	var col := Color.WHITE
	var fs := 22
	if kind == "heal":
		col = UIKit.GREEN
	elif kind == "base":
		col = UIKit.GOLD
		fs = 26
	var l := UIKit.outlined(UIKit.label(text, fs, col, 900), Color.BLACK, 6)
	l.position = Vector2(px - 20 + randf_range(-8, 8), size.y - GROUND - 120 + randf_range(-10, 10))
	fx_layer.add_child(l)
	l.pivot_offset = Vector2(20, 14)
	l.scale = Vector2(1.4, 1.4)
	var tw := create_tween().set_parallel()
	tw.tween_property(l, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "position:y", l.position.y - 26, 0.8).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "modulate:a", 0.0, 0.3).set_delay(0.55)
	tw.chain().tween_callback(l.queue_free)


func _on_event(e: Dictionary) -> void:
	match String(e["type"]):
		"round_start":
			for uid: int in _sprites.keys():
				_sprites[uid].queue_free()
			_sprites.clear()
			for c in fx2d.get_children():  # 前の周回の技の演出を残さない
				c.queue_free()
			if banner:
				banner.queue_free()
				banner = null
			_base_state = {"e": "", "h": ""}
			_apply_stage()
		"boss":
			_show_banner("WARNING", "ボス出現！", Color("#ff6a5a"))
		"aoe":
			SpriteSheetFx.spawn(fx2d, "aoe", Vector2(lane_to_px(float(e["x"])), size.y - GROUND - 44), 128.0, 0.65)
		"result":
			if e["win"]:
				var sub := "+%sG" % UIKit.fmt(int(e["gold"]))
				for d: String in e["drops"]:
					sub += "　" + Game.item_name(d)
				_show_banner("勝利！", sub, UIKit.GOLD)
			else:
				_show_banner("敗北…", "3秒後に再挑戦", Color("#b8b8b8"))
			if e["win"]:
				Sfx.play("base_destroy", 1.0, 0.6)


func _show_banner(title: String, sub: String, col: Color) -> void:
	if banner:
		banner.queue_free()
	banner = Control.new()
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(banner)
	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.03, 0.02, 0.45)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner.add_child(dim)
	var box := VBoxContainer.new()
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner.add_child(box)
	var art: Texture2D = null
	if title == "勝利！":
		art = UIKit.tex("res://assets/images/ui/banner_victory.png")
	elif title == "WARNING":
		art = UIKit.tex("res://assets/images/ui/banner_boss.png")
	elif title.begins_with("敗北"):
		art = UIKit.tex("res://assets/images/ui/banner_defeat.png")
	if art:
		var ar := TextureRect.new()
		ar.texture = art
		ar.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ar.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ar.size = Vector2(520, 200)
		ar.position = Vector2((size.x - 520) * 0.5, (size.y - 200) * 0.5 - 18)
		ar.pivot_offset = ar.size * 0.5
		ar.scale = Vector2(0.6, 0.6)
		banner.add_child(ar)
		banner.move_child(ar, 1)
		ar.create_tween().tween_property(ar, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var t := UIKit.outlined(UIKit.label(title, 44, col, 900), Color("#3a1a06"), 10)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(t)
	var s := UIKit.outlined(UIKit.label(sub, 16, UIKit.CREAM, 900), Color.BLACK, 6)
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(s)
	t.pivot_offset = Vector2(size.x * 0.5, 30)
	t.scale = Vector2(1.8, 1.8)
	t.modulate.a = 0.0
	var tw := create_tween().set_parallel()
	tw.tween_property(t, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(t, "modulate:a", 1.0, 0.15)
	if title == "WARNING":
		tw.chain().tween_interval(1.4)
		tw.chain().tween_property(banner, "modulate:a", 0.0, 0.4)
		tw.chain().tween_callback(func() -> void:
			if banner:
				banner.queue_free()
				banner = null)


# ---------------- 生成スロット（選択中のゴーレムのみ） ----------------

func _refresh_slots() -> void:
	for c in slots_row.get_children():
		slots_row.remove_child(c)  # すぐ外す（queue_free だけだと1フレーム残り、並びの幅が広く計算される）
		c.queue_free()
	for gid: String in Game.state.lineup:
		slots_row.add_child(SlotCard.make(gid))
	await get_tree().process_frame
	_layout()


func _tick_slots() -> void:
	for c in slots_row.get_children():
		if c is SlotCard:
			c.tick()
