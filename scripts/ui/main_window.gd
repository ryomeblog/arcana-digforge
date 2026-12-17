extends Control
## 常駐メイン画面（docs/design/Main.dc.html）。画面下端に横長で常駐する。
## 上から ヘッダー 40px ／ 戦線（左70%）＋採掘断面（右30%） ／ 下部メニュー 58px。設計上の高さは 340px。

const DESIGN_H := 340.0
const NAV := [
	["モグラ", "mole", "mole"], ["採掘所", "mine", "mine"], ["編成", "team", "team"], ["アイテム", "items", "items"],
	["ショップ", "shop", "shop"], ["製作所", "forge", "forge"], ["ガチャ", "gacha", "gacha"], ["合成", "fuse", "fusion"],
	["図鑑", "dex", "dex"], ["設定", "settings", "settings"],
]

var gold_label: Label
var stage_btn: GameButton
var battle: BattleView
var rest: RestView
var mining: MiningView


func _ready() -> void:
	if Game.state == null:
		return  # 二重起動で終了するところ
	_place_window()
	var bgc := ColorRect.new()
	bgc.color = Color("#21170f")
	bgc.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bgc)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.add_theme_constant_override("separation", 0)
	add_child(col)
	col.add_child(_header())
	var body := HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 0)
	col.add_child(body)
	battle = BattleView.new()
	battle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	battle.size_flags_stretch_ratio = 7.0
	body.add_child(battle)
	rest = RestView.new()
	rest.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rest.size_flags_stretch_ratio = 7.0
	body.add_child(rest)
	Game.mode_changed.connect(_apply_mode)
	var sep := ColorRect.new()
	sep.color = UIKit.DARK
	sep.custom_minimum_size = Vector2(4, 0)
	body.add_child(sep)
	mining = MiningView.new()
	mining.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mining.size_flags_stretch_ratio = 3.0
	body.add_child(mining)
	col.add_child(_nav())
	var top_line := ColorRect.new()
	top_line.color = UIKit.GOLD_DARK
	top_line.set_anchors_preset(Control.PRESET_TOP_WIDE)
	top_line.custom_minimum_size = Vector2(0, 3)
	top_line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top_line)
	Game.state_changed.connect(_refresh)
	_refresh()
	_apply_mode()
	_shot_mode()


func _apply_mode() -> void:
	var r := Game.state.stage_mode == "rest"
	battle.visible = not r
	battle.set_process(not r)
	rest.visible = r


func _place_window() -> void:
	MainWindowPlacer.apply()


func _header() -> Control:
	var bar := GradBox.new()
	bar.top_color = Color("#4a3524")
	bar.bottom_color = Color("#2c1f14")
	bar.border_width = 0.0
	bar.radius = 0.0
	bar.custom_minimum_size = Vector2(0, 40)
	bar.mouse_filter = Control.MOUSE_FILTER_PASS
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 14
	row.offset_right = -14
	row.add_theme_constant_override("separation", 12)
	row.alignment = BoxContainer.ALIGNMENT_BEGIN
	bar.add_child(row)
	var title := UIKit.label("ARCANA DIGFORGE", 17, UIKit.GOLD, 900)
	title.add_theme_color_override("font_shadow_color", Color.BLACK)
	title.add_theme_constant_override("shadow_offset_y", 2)
	title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(title)
	stage_btn = GameButton.make("", {"top": Color("#5a4230"), "bottom": Color("#3a2a1c"), "border": UIKit.GOLD_DARK, "radius": 15.0, "lip": 0.0, "font_size": 13})
	stage_btn.custom_minimum_size = Vector2(0, 30)
	stage_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	stage_btn.pressed.connect(func() -> void: MenuHost.open("stage"))
	row.add_child(stage_btn)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_PASS
	row.add_child(sp)
	var g := HBoxContainer.new()
	g.add_theme_constant_override("separation", 6)
	var coin := TextureRect.new()
	coin.texture = UIKit.gold_texture()
	coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	coin.custom_minimum_size = Vector2(22, 22)
	g.add_child(coin)
	gold_label = UIKit.label("0", 15, UIKit.GOLD, 900)
	g.add_child(gold_label)
	var gs := UIKit.pill(Color(0, 0, 0, 0.55), 14)
	gs.content_margin_left = 4
	gs.border_color = Color.BLACK
	gs.set_border_width_all(1)
	var gp := UIKit.panel(g, gs)
	gp.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(gp)
	var mini := GameButton.make("ー", UIKit.BTN_BROWN.merged({"radius": 8.0, "font_size": 12, "weight": 900}))
	mini.custom_minimum_size = Vector2(32, 28)
	mini.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mini.tooltip_text = "最小化（最小化中もゲームは進みます）"
	mini.pressed.connect(func() -> void: get_window().mode = Window.MODE_MINIMIZED)
	row.add_child(mini)
	var close := GameButton.make("✕", UIKit.BTN_RED.merged({"radius": 8.0, "font_size": 13, "weight": 900}))
	close.custom_minimum_size = Vector2(32, 28)
	close.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	close.tooltip_text = "保存して終了"
	close.pressed.connect(Game.quit_game)
	row.add_child(close)
	# ヘッダーのドラッグでウィンドウを左右に動かせるようにはしない（下端常駐が基本）
	return bar


func _nav() -> Control:
	var bar := GradBox.new()
	bar.top_color = Color("#2a1d13")
	bar.bottom_color = Color("#150e08")
	bar.border_color = Color("#4a3826")
	bar.border_width = 0.0
	bar.radius = 0.0
	bar.custom_minimum_size = Vector2(0, 58)
	var line := ColorRect.new()
	line.color = Color("#4a3826")
	line.set_anchors_preset(Control.PRESET_TOP_WIDE)
	line.custom_minimum_size = Vector2(0, 2)
	bar.add_child(line)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 12
	row.offset_right = -12
	row.add_theme_constant_override("separation", 8)
	bar.add_child(row)
	for n: Array in NAV:
		var icon: Texture2D = UIKit.tex("res://assets/images/ui/nav/%s.png" % n[1])
		var b := GameButton.make(n[0], {"top": Color("#5a4430"), "bottom": Color("#2f2318"), "border": Color("#6a5034"), "font_size": 13}, icon, 30.0)
		b.custom_minimum_size = Vector2(0, 44)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.name = "Nav_" + n[2]
		var key: String = n[2]
		b.pressed.connect(func() -> void: MenuHost.open(key))
		row.add_child(b)
	return bar


func _refresh() -> void:
	gold_label.text = UIKit.fmt(Game.state.gold)
	var st: Dictionary = Game.battle.stage(Game.state)
	var pending := Game.battle.pending_stage
	var txt := "S%d %s" % [int(st["index"]), String(st["name"])]
	if Game.state.stage_mode == "rest":
		txt = "モグラの休憩所"
	if pending >= 0 and pending != Game.state.stage_index:
		txt += " → S%d（次の周回から）" % (pending + 1)
	stage_btn.label.text = txt


func _process(_delta: float) -> void:
	gold_label.text = UIKit.fmt(Game.state.gold)


func _spawn_test_fx(spec: String) -> void:
	## 撮影確認用：`--fx=E01:slime_splat` で指定した演出を戦線中央へ1回だけ出す。
	var parts := spec.split(":", false, 1)
	if parts.size() != 2:
		push_warning("invalid --fx spec: " + spec)
		return
	var unit_id := parts[0]
	var effect_id := parts[1]
	var golem := unit_id.begins_with("G")
	var tex: Texture2D = Game.golem_texture(unit_id) if golem else Game.enemy_texture(unit_id)
	if tex == null:
		push_warning("texture not found for --fx: " + unit_id)
		return
	var rig := GolemRig.new()
	rig.setup(tex, 100.0, golem, unit_id, "近接", 1.5)
	var ground := battle.size.y - BattleView.GROUND
	rig.position = Vector2(battle.size.x * 0.5, ground)
	rig.target_px = rig.position + Vector2(rig.dir * 120.0, 0.0)
	var effect: Dictionary = {}
	for e: Dictionary in rig.design.get("effects", []):
		if String(e.get("id", "")) == effect_id:
			effect = e
			break
	if effect.is_empty():
		push_warning("effect not found for --fx: " + spec)
		rig.free()
		return
	BattleFx.spawn(battle.fx2d, rig, effect)
	rig.free()


func _shot_mode() -> void:
	## `-- --shot=<dir>` で数秒進めて画面を保存して終了（確認用、CLAUDE.md）
	var shot := ""
	var menu := ""
	var pull := 0
	var seed := -1
	var burst := 0
	var wait := 6.0
	var fx_spec := ""
	var sheet_fx := ""
	var enemy_spec := ""
	var spawn_interval := 2.0
	var clash_distance := 0.0
	var clash_center := 500.0
	var clash_big := false
	var clash_fatal := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot = a.substr(7)
		elif a.begins_with("--wait="):
			wait = float(a.substr(7))
		elif a.begins_with("--gold="):
			Game.state.gold = int(a.substr(7))
		elif a.begins_with("--pull="):
			pull = int(a.substr(7))
		elif a.begins_with("--seed="):
			seed = int(a.substr(7))
		elif a.begins_with("--lineup="):
			# 確認用：指定ゴーレムを解放して編成し、鉱石を十分に持たせる
			Game.state.lineup.clear()
			for g in a.substr(9).split(","):
				Game.state.golems[g]["unlocked"] = true
				Game.state.lineup.append(g)
			for oid: String in Game.repo.ores:
				Game.state.ores[oid] = 99999
			Game.state_changed.emit()
		elif a.begins_with("--moles="):
			for k in int(a.substr(8)) - Game.state.moles.size():
				Game.state.add_mole(Game.repo, Game.state.add_pickaxe("P02"))
			Game.state_changed.emit()
		elif a.begins_with("--diglook="):
			# 確認用：指定した見た目のモグラだけを採掘させる（look は 0 始まり）
			var look := int(a.substr(10))
			for mo: Dictionary in Game.state.moles:
				mo["digging"] = int(mo["look"]) == look
			Game.state_changed.emit()
		elif a.begins_with("--stage="):
			Game.state.stage_index = clampi(int(a.substr(8)) - 1, 0, 9)
			Game.state.cleared = maxi(Game.state.cleared, Game.state.stage_index)
			if Game.state.stage_mode == "rest":
				Game.leave_rest()
			Game.battle.start_round(Game.state)
			Game.state_changed.emit()
		elif a.begins_with("--burst="):
			burst = int(a.substr(8))
		elif a == "--rest":
			Game.state.moles[0]["digging"] = false
			Game.state.moles[0]["stamina"] = Rules.stamina_max(1, 0) * 0.4
			Game.state.ores["O01"] = 200
			Game.enter_rest()
		elif a.begins_with("--menu="):
			menu = a.substr(7)
		elif a.begins_with("--speed="):
			Game.state.settings["speed"] = int(a.substr(8))
		elif a.begins_with("--fx="):
			fx_spec = a.substr(5)
		elif a.begins_with("--sheetfx="):
			# assets/images/fx/<key>_sheet.png の見た目確認用（戦線中央へ出す）
			sheet_fx = a.substr(10)
		elif a.begins_with("--enemy="):
			# 確認用：通常敵の湧きを指定敵だけにする
			enemy_spec = a.substr(8)
		elif a.begins_with("--spawn-interval="):
			# 確認用：--enemy 指定時の湧き間隔を長くし、単体モーションを撮りやすくする
			spawn_interval = float(a.substr(17))
		elif a.begins_with("--clash="):
			# 確認用：最初のゴーレムと敵を指定距離へ近接させ、実戦闘の攻撃演出を即座に撮る
			clash_distance = float(a.substr(8))
		elif a.begins_with("--clash-center="):
			# 確認用：近接位置をずらし、編成カードの下でモーションが隠れるのを避ける
			clash_center = float(a.substr(15))
		elif a == "--fatal":
			# 確認用：近接後の初撃でゴーレムが倒れる体力にする
			clash_fatal = true
		elif a == "--clashbig":
			# 確認用：近接後の初撃を大技側（3回目扱い）にする
			clash_big = true
	if enemy_spec != "":
		var enemies: Array = []
		for eid: String in enemy_spec.split(","):
			if Game.repo.enemies.has(eid):
				enemies.append(eid)
		if not enemies.is_empty():
			var st: Dictionary = Game.battle.stage(Game.state)
			st["normal_enemies"] = enemies
			st["spawn_interval"] = spawn_interval
			st["boss_threshold"] = -1.0
			Game.battle.start_round(Game.state)
			Game.battle.spawn_timer = 0.1
	if shot == "":
		return
	if fx_spec == "":
		await get_tree().create_timer(wait).timeout
	else:
		await get_tree().create_timer(maxf(wait - 0.05, 0.0)).timeout
		_spawn_test_fx(fx_spec)
		await get_tree().create_timer(0.05).timeout
	if clash_distance > 0.0:
		var first_g: Dictionary = {}
		var first_e: Dictionary = {}
		for u: Dictionary in Game.battle.units:
			if first_g.is_empty() and String(u.get("side", "")) == "g":
				first_g = u
			if first_e.is_empty() and String(u.get("side", "")) == "e":
				first_e = u
		if not first_g.is_empty() and not first_e.is_empty():
			first_g["x"] = clash_center + clash_distance * 0.5
			first_e["x"] = clash_center - clash_distance * 0.5
			if clash_fatal:
				first_g["hp"] = minf(float(first_g["hp"]), 1.0)
			for u: Dictionary in Game.battle.units:
				u["timer"] = 0.0
			if clash_big:
				for rig: GolemRig in battle._sprites.values():
					rig._attack_count = 2
			# 画面側へ位置が反映され、初撃モーションが始まる直前〜直後を連続撮影できる幅を残す
			await get_tree().create_timer(0.18).timeout
	if sheet_fx != "":
		SpriteSheetFx.spawn(battle.fx2d, sheet_fx, Vector2(battle.size.x * 0.5, battle.size.y - BattleView.GROUND - 70.0), 140.0, 1.0)
	DirAccess.make_dir_recursive_absolute(shot)
	get_viewport().get_texture().get_image().save_png(shot.path_join("main.png"))
	for k in burst:  # 連続撮影（モーション・演出の確認）
		await get_tree().create_timer(0.12).timeout
		get_viewport().get_texture().get_image().save_png(shot.path_join("burst_%02d.png" % k))
	if menu != "":
		for key in menu.split(","):
			MenuHost.open(key)
			await get_tree().create_timer(1.0).timeout
			if MenuHost._win:
				MenuHost._win.get_texture().get_image().save_png(shot.path_join("menu_%s.png" % key))
				if key == "gacha" and pull > 0:
					# ガチャ演出の確認：引いてから段階ごとに保存
					if seed >= 0:
						Game.rng.seed = seed
					var scr: Node = MenuHost._win.get_child(0)
					scr.call("_pull", pull)
					var t0 := 0.0
					for t: float in [0.5, 1.4, 2.4, 3.2, 3.9, 4.6, 6.0, 8.0, 11.0]:
						await get_tree().create_timer(t - t0).timeout
						t0 = t
						MenuHost._win.get_texture().get_image().save_png(shot.path_join("gacha_%04.1f.png" % t))
			MenuHost.close()
			await get_tree().process_frame
	get_tree().quit()
