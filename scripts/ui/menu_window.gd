class_name MenuWindow
extends Window
## メニュー画面（常駐ウィンドウの上に開く別ウィンドウ）。WIREFRAME.html の各画面を移植。
## 画面は状態から毎回組み立て直す（スクロール位置は保持）。

const TITLES := {"mole": "モグラ", "mine": "採掘所", "team": "編成", "shop": "ショップ", "forge": "製作所",
	"gacha": "ガチャ", "fuse": "合成", "dex": "図鑑", "set": "設定", "stage": "ステージ選択"}
const TABS := {"shop": [["mole", "モグラ"], ["pick", "ツルハシ"]], "forge": [["craft", "製作"], ["up", "強化"]],
	"dex": [["all", "すべて"], ["own", "入手済み"], ["none", "未入手"], ["fuse", "合成限定"]]}
const ROLES := ["タンク", "戦士", "メイジ", "ヒーラー", "アサシン", "支援", "万能"]

var screen := ""
var tab := ""
var sel: Dictionary = {}
var drawer := false
var _title: Label
var _wallet: HBoxContainer
var _tabs: HBoxContainer
var _body: HBoxContainer
var _toast: Label
var _toast_t := 0.0
var _refresh_t := 0.0
var _reset_armed := false

var S: GameState:
	get: return Game.state
var R: MasterRepository:
	get: return Game.repo


func _ready() -> void:
	borderless = true
	unresizable = true
	theme = UIKit.theme()
	close_requested.connect(close_menu)
	var root := PanelContainer.new()
	var rs := UIKit.sb(Color("#2b2016"), UIKit.TRIM_D, 3, 16)
	rs.set_content_margin_all(0)
	root.add_theme_stylebox_override("panel", rs)
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var col := UIKit.vbox(0)
	root.add_child(col)
	# ヘッダー
	var head := PanelContainer.new()
	var hs := UIKit.sb(Color("#3d2e1f"), Color(0, 0, 0, 0.6), 0, 14)
	hs.border_width_bottom = 2
	hs.corner_radius_bottom_left = 0
	hs.corner_radius_bottom_right = 0
	hs.content_margin_left = 12
	hs.content_margin_right = 10
	head.add_theme_stylebox_override("panel", hs)
	col.add_child(head)
	var hh := UIKit.hbox(10)
	head.add_child(hh)
	var plaque := PanelContainer.new()
	var ps := UIKit.sb(Color("#ecc46a"), UIKit.TRIM_D, 2, 9, 4)
	ps.content_margin_left = 20
	ps.content_margin_right = 20
	plaque.add_theme_stylebox_override("panel", ps)
	_title = UIKit.label("", 18, Color("#3a2405"))
	plaque.add_child(_title)
	hh.add_child(plaque)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hh.add_child(sp)
	_toast = UIKit.label("", 14, UIKit.GOLD, true)
	hh.add_child(_toast)
	_wallet = UIKit.hbox(6)
	hh.add_child(_wallet)
	var x := UIKit.btn("✕", "red", close_menu)
	x.custom_minimum_size = Vector2(38, 34)
	hh.add_child(x)
	# タブ
	_tabs = UIKit.hbox(4)
	var tm := MarginContainer.new()
	tm.add_theme_constant_override("margin_left", 12)
	tm.add_theme_constant_override("margin_top", 6)
	tm.add_child(_tabs)
	col.add_child(tm)
	# 本文
	var bm := MarginContainer.new()
	for k in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		bm.add_theme_constant_override(k, 12)
	bm.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(bm)
	_body = UIKit.hbox(12)
	bm.add_child(_body)
	Game.state_changed.connect(func() -> void:
		if visible:
			rebuild())
	Game.toast.connect(show_toast)


func _process(delta: float) -> void:
	if _toast_t > 0.0:
		_toast_t -= delta
		if _toast_t <= 0.0:
			_toast.text = ""
	if visible and screen in ["mole", "mine", "team", "shop"]:
		_refresh_t += delta
		if _refresh_t > 1.5:
			_refresh_t = 0.0
			rebuild()


func show_toast(text: String) -> void:
	_toast.text = text
	_toast_t = 2.2


func open_screen(k: String) -> void:
	if visible and screen == k:
		close_menu()
		return
	screen = k
	tab = TABS[k][0][0] if TABS.has(k) else ""
	drawer = false
	_reset_armed = false
	show()
	rebuild()


func close_menu() -> void:
	hide()
	screen = ""
	(get_parent() as Node).call("on_menu_closed")


func set_tab(t: String) -> void:
	tab = t
	drawer = false
	rebuild()


# ---------------- 組み立て ----------------
func rebuild() -> void:
	if screen == "":
		return
	var scrolls := _scroll_positions()
	_title.text = TITLES[screen]
	for c in _wallet.get_children():
		c.queue_free()
	_wallet.add_child(UIKit.item_chip("coin", "", UIKit.fmt(S.gold), UIKit.GOLD))
	if screen == "forge":
		for m in ["F01", "F02", "F03"]:
			_wallet.add_child(UIKit.item_chip("mat", m, str(S.mat(m))))
	for c in _tabs.get_children():
		c.queue_free()
	_tabs.get_parent().visible = TABS.has(screen)
	if TABS.has(screen):
		for t: Array in TABS[screen]:
			var tid: String = t[0]
			var b := UIKit.btn(t[1], "gold" if tid == tab else "wood", func() -> void: set_tab(tid))
			_tabs.add_child(b)
	for c in _body.get_children():
		_body.remove_child(c)
		c.queue_free()
	call("_screen_" + screen)
	_restore_scrolls.call_deferred(scrolls)


func _scroll_positions() -> Array:
	var out: Array = []
	for n in _body.find_children("*", "ScrollContainer", true, false):
		out.append((n as ScrollContainer).scroll_vertical)
	return out


func _restore_scrolls(pos: Array) -> void:
	var list := _body.find_children("*", "ScrollContainer", true, false)
	for i in mini(list.size(), pos.size()):
		(list[i] as ScrollContainer).scroll_vertical = pos[i]


func _add(c: Control, expand := true, min_w := 0.0) -> Control:
	if expand:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.custom_minimum_size.x = maxf(c.custom_minimum_size.x, min_w)
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body.add_child(c)
	return c


func _act(err: String, ok := "") -> void:
	Game.run(err, ok)


func _pick_tags(pm: Dictionary) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 3)
	f.add_theme_constant_override("v_separation", 3)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if pm["kind"] == "special":
		f.add_child(UIKit.tag("特殊", Color(0.88, 0.63, 0.23, 0.45)))
	f.add_child(UIKit.tag("等級%d" % int(pm["tier"])))
	if float(pm["speed_multiplier"]) != 1.0:
		f.add_child(UIKit.tag("速度×%s" % str(pm["speed_multiplier"]), Color(0.31, 0.6, 0.23, 0.5)))
	if float(pm["exp_multiplier"]) != 1.0:
		f.add_child(UIKit.tag("経験値×%s" % str(pm["exp_multiplier"]), Color(0.23, 0.5, 0.82, 0.5)))
	if pm["ore_whitelist"] != null:
		var names: Array = (pm["ore_whitelist"] as Array).map(func(o: String) -> String: return R.ores[o]["name"])
		f.add_child(UIKit.tag("%s専用" % "・".join(names), Color(0.78, 0.27, 0.23, 0.5)))
	if pm["acquisition"] == "ドロップ":
		f.add_child(UIKit.tag("ドロップ品", Color(0.88, 0.63, 0.23, 0.45)))
	return f


func _blade(uid: int) -> Color:
	var p := S.pickaxe(uid)
	return Art.col(R.visuals["pickaxe_colors"][p["id"]]) if not p.is_empty() else Color.GRAY


func _mole_art(i: int, w: float, mode := "idle") -> ArtView:
	var m: Dictionary = S.moles[i]
	return UIKit.art("mole", "", w, w * 0.83, {"index": int(m["look"]), "mode": mode, "blade": _blade(int(m["pick_uid"]))})


func _golem_art(gid: String, w: float, dark := false) -> ArtView:
	return UIKit.art("golem", gid, w, w * 1.08, {"silhouette": dark})


func _cost_flow(cost: Dictionary) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.alignment = FlowContainer.ALIGNMENT_CENTER
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for o: String in cost:
		f.add_child(UIKit.item_chip("ore", o, "%s×%d" % [R.ores[o]["name"], int(cost[o])], UIKit.CREAM if S.ore(o) >= int(cost[o]) else UIKit.NG))
	return f


# ================= モグラ =================
func _screen_mole() -> void:
	var i: int = clampi(sel.get("mole", 0), 0, S.moles.size() - 1)
	var m: Dictionary = S.moles[i]
	# 左：一覧（8枠）
	var list := UIKit.vbox(6)
	for k in Rules.MAX_MOLES:
		var c: Button
		if k < S.moles.size():
			var mm: Dictionary = S.moles[k]
			c = UIKit.card(k == i)
			var kk := k
			c.pressed.connect(func() -> void:
				sel["mole"] = kk
				drawer = false
				rebuild())
			var h := UIKit.hbox(6)
			h.set_anchors_preset(Control.PRESET_FULL_RECT)
			h.offset_left = 6
			h.offset_right = -6
			h.add_child(_mole_art(k, 54))
			var tv := UIKit.vbox(1)
			tv.alignment = BoxContainer.ALIGNMENT_CENTER
			tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			tv.add_child(UIKit.label(Game.mole_name(k), 13))
			tv.add_child(UIKit.label("Lv.%d %s" % [int(mm["level"]), "⛏採掘中" if mm["digging"] else "💤待機"], 11, UIKit.DIM))
			var hm := Rules.stamina_max(int(mm["level"]), int(mm["rebirth"]))
			tv.add_child(UIKit.bar(float(mm["stamina"]) / hm, "hp", 80, 6))
			h.add_child(tv)
			c.add_child(h)
		else:
			c = UIKit.card(false, "", true)
			c.pressed.connect(func() -> void: open_screen("shop"))
			var h2 := UIKit.hbox(6)
			h2.set_anchors_preset(Control.PRESET_FULL_RECT)
			h2.offset_left = 6
			h2.add_child(UIKit.art("mole", "", 54, 45, {"index": k, "silhouette": true}))
			h2.add_child(UIKit.label("空き枠 %d" % (k + 1), 12, UIKit.DIM))
			c.add_child(h2)
		c.custom_minimum_size = Vector2(176, 58)
		list.add_child(c)
	var lp := UIKit.pane(8)
	lp.add_child(UIKit.scroll(list))
	_add(lp, false, 200)
	# 中央：ショーケース
	var show := UIKit.pane(10)
	var sv := UIKit.vbox(4)
	sv.alignment = BoxContainer.ALIGNMENT_CENTER
	show.add_child(sv)
	var stars := "★".repeat(mini(5, int(m["rebirth"]))) + "☆".repeat(maxi(0, 5 - int(m["rebirth"])))
	sv.add_child(UIKit.center(UIKit.label("%s  %s" % [Game.mole_name(i), stars], 18, UIKit.GOLD, true)))
	var big := _mole_art(i, 250, "idle")
	sv.add_child(UIKit.center(big))
	sv.add_child(UIKit.center(UIKit.label("%sで採掘中" % R.mines[S.mine_id]["name"] if m["digging"] else "待機中（体力回復）", 12, UIKit.DIM)))
	_add(show, true, 280)
	# 右：ステータス／装備
	var rp := UIKit.pane(12)
	var rv := UIKit.vbox(6)
	rp.add_child(rv)
	_add(rp, true, 320)
	if drawer:
		rv.add_child(UIKit.section("ツルハシを選ぶ"))
		var g := UIKit.grid(3, 6)
		for p: Dictionary in S.pickaxes:
			var uid := int(p["uid"])
			var owner := S.pick_owner(uid)
			var pm: Dictionary = R.pickaxes[p["id"]]
			var c := UIKit.card(uid == int(m["pick_uid"]))
			var v := UIKit.card_body(c, Vector2(104, 118))
			v.add_child(UIKit.center(UIKit.art("pickaxe", p["id"], 52, 52)))
			v.add_child(UIKit.center(UIKit.label("%s +%d" % [pm["name"], int(p["upgrade"])], 11)))
			v.add_child(UIKit.center(UIKit.label("装備中" if owner == i else (Game.mole_name(owner) + "が使用中" if owner >= 0 else "未装備"), 10, UIKit.OK if owner == i else UIKit.DIM)))
			c.pressed.connect(func() -> void:
				drawer = false
				_act(Game.economy.equip(S, i, uid), "%sを装備しました" % pm["name"]))
			g.add_child(c)
		rv.add_child(UIKit.scroll(g))
		rv.add_child(UIKit.btn("もどる", "wood", func() -> void:
			drawer = false
			rebuild()))
		return
	var hmax := Rules.stamina_max(int(m["level"]), int(m["rebirth"]))
	var ratio := float(m["stamina"]) / hmax
	rv.add_child(UIKit.section("ステータス"))
	var need := Rules.xp_to_next(int(m["level"]))
	rv.add_child(UIKit.stat_row("レベル", float(m["xp"]) / need if int(m["level"]) < 1000 else 1.0, "%d / 1000" % int(m["level"]), "xp"))
	rv.add_child(UIKit.stat_row("転生", int(m["rebirth"]) / 100.0, "%d / 100" % int(m["rebirth"])))
	rv.add_child(UIKit.stat_row("体力", ratio, "%d%% %s" % [int(ratio * 100), Rules.fatigue_label(ratio)], "hp"))
	rv.add_child(UIKit.stat_row("採掘速度", minf(1.0, Game.mining.effective_speed(S, m) / 3.0), "%.3f 回/秒" % Game.mining.effective_speed(S, m)))
	rv.add_child(UIKit.section("装備"))
	var es := UIKit.hbox(10)
	var p0 := S.pickaxe(int(m["pick_uid"]))
	if p0.is_empty():
		es.add_child(UIKit.label("ツルハシ未装備（採掘できません）", 13, UIKit.NG))
	else:
		var pm0: Dictionary = R.pickaxes[p0["id"]]
		es.add_child(UIKit.art("pickaxe", p0["id"], 56, 56))
		var ev := UIKit.vbox(2)
		ev.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ev.add_child(UIKit.label("%s  +%d" % [pm0["name"], int(p0["upgrade"])], 14))
		ev.add_child(_pick_tags(pm0))
		es.add_child(ev)
	es.add_child(UIKit.btn("変更", "blue", func() -> void:
		drawer = true
		rebuild()))
	var ep := UIKit.pane(8)
	ep.add_child(es)
	rv.add_child(ep)
	rv.add_child(UIKit.section("この採掘所で掘れる鉱石"))
	var of := HFlowContainer.new()
	var ores := Game.mining.minable_ores(S, m)
	if ores.is_empty():
		of.add_child(UIKit.label("このツルハシでは掘れる鉱石がありません", 13, UIKit.NG))
	for o: String in ores:
		of.add_child(UIKit.item_chip("ore", o, "%s %d%%" % [R.ores[o]["name"], int(Game.mining.probability(S, m, o) * 100)]))
	rv.add_child(of)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rv.add_child(sp)
	var bh := UIKit.hbox(8)
	bh.alignment = BoxContainer.ALIGNMENT_END
	if m["digging"]:
		bh.add_child(UIKit.btn("💤 待機させる", "wood", func() -> void: _act(Game.economy.set_digging(S, i, false), "%sを待機させました" % Game.mole_name(i))))
	else:
		bh.add_child(UIKit.btn("⛏ 穴に配置", "green", func() -> void: _act(Game.economy.set_digging(S, i, true), "%sを穴に配置しました" % Game.mole_name(i))))
	var r := int(m["rebirth"]) + 1
	var can_rb := int(m["level"]) >= 1000 and r <= 100
	var rb_text := "転生（Lv.1000で解放）" if not can_rb else "転生 %sG" % UIKit.fmt(Rules.rebirth_gold(r))
	bh.add_child(UIKit.btn(rb_text, "gold", func() -> void: _act(Game.economy.rebirth(S, i), "%sが転生しました！" % Game.mole_name(i)), false, can_rb))
	rv.add_child(bh)


# ================= 採掘所 =================
func _screen_mine() -> void:
	var sid: String = sel.get("mine", S.mine_id)
	var g := UIKit.grid(5, 8)
	for mid: String in R.mines:
		var mm: Dictionary = R.mines[mid]
		var locked := int(mm["unlock_stage"]) > S.cleared
		var c := UIKit.card(mid == sid, "", locked)
		var v := UIKit.card_body(c, Vector2(150, 136))
		v.alignment = BoxContainer.ALIGNMENT_BEGIN
		var a := UIKit.art("mine", mid, 138, 70)
		v.add_child(a)
		v.add_child(UIKit.center(UIKit.label(("🔒 " if locked else "") + str(mm["name"]), 12)))
		var oh := UIKit.hbox(3)
		oh.alignment = BoxContainer.ALIGNMENT_CENTER
		for o: String in mm["ore_ids"]:
			oh.add_child(UIKit.art("ore", o, 14, 14, {"animated": false}))
		v.add_child(oh)
		if mid == S.mine_id:
			v.add_child(UIKit.badge("採掘中", Color("#6fae45"), Color.WHITE))
		var m2 := mid
		c.pressed.connect(func() -> void:
			sel["mine"] = m2
			rebuild())
		g.add_child(c)
	var lp := UIKit.pane(10)
	lp.add_child(UIKit.scroll(g))
	_add(lp)
	var mm2: Dictionary = R.mines[sid]
	var locked2 := int(mm2["unlock_stage"]) > S.cleared
	var dp := UIKit.pane(12)
	var dv := UIKit.vbox(6)
	dp.add_child(dv)
	_add(dp, false, 300)
	var hero := UIKit.art("mine", sid, 276, 130)
	dv.add_child(hero)
	dv.add_child(UIKit.label(mm2["name"], 17))
	dv.add_child(UIKit.label("S%d 初回クリアで解放" % int(mm2["unlock_stage"]) if locked2 else ("初期解放" if int(mm2["unlock_stage"]) == 0 else "解放済み"), 12, UIKit.NG if locked2 else UIKit.DIM))
	dv.add_child(UIKit.section("産出鉱石と採掘中モグラの確率"))
	for o: String in mm2["ore_ids"]:
		var h := UIKit.hbox(6)
		h.add_child(UIKit.item_chip("ore", o, R.ores[o]["name"]))
		var sp := Control.new()
		sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(sp)
		for k in S.moles.size():
			if not S.moles[k]["digging"]:
				continue
			var pm: Dictionary = R.pickaxes[S.pickaxe(int(S.moles[k]["pick_uid"])).get("id", "P01")]
			var ok := Rules.can_mine(pm, R.ores[o])
			var p := Rules.ore_probability(float(R.ores[o]["base_probability"]), int(S.moles[k]["level"]), float(pm["probability_bonus"]))
			h.add_child(UIKit.label("%d%%" % int(p * 100) if ok else "×", 12, UIKit.OK if ok else UIKit.NG))
		dv.add_child(h)
	var sp2 := Control.new()
	sp2.size_flags_vertical = Control.SIZE_EXPAND_FILL
	dv.add_child(sp2)
	var label := "採掘中" if sid == S.mine_id else ("未解放" if locked2 else "ここで掘る")
	dv.add_child(UIKit.btn(label, "green", func() -> void: _act(Game.economy.set_mine(S, sid), "%sで採掘を始めました" % mm2["name"]), true, not locked2 and sid != S.mine_id))


# ================= 編成 =================
func _screen_team() -> void:
	var role: String = sel.get("role", "すべて")
	var gsel: String = sel.get("golem", S.lineup[0] if not S.lineup.is_empty() else "G01")
	var col := UIKit.vbox(10)
	_add(col)
	# 出撃枠
	var lp := UIKit.pane(10)
	var lv := UIKit.vbox(6)
	lp.add_child(lv)
	lv.add_child(UIKit.section("出撃編成（左ほど優先して生成）  %d / %d" % [S.lineup.size(), Rules.LINEUP_MAX]))
	var row := UIKit.hbox(6)
	for k in Rules.LINEUP_MAX:
		var c: Button
		if k < S.lineup.size():
			var gid: String = S.lineup[k]
			c = UIKit.card(gid == gsel, R.golems[gid]["rarity"])
			var v := UIKit.card_body(c, Vector2(66, 84))
			v.add_child(UIKit.center(UIKit.badge(str(k + 1), UIKit.GOLD)))
			v.add_child(UIKit.center(_golem_art(gid, 40)))
			v.add_child(UIKit.center(UIKit.label(R.golems[gid]["name"], 10)))
			c.pressed.connect(func() -> void:
				sel["golem"] = gid
				rebuild())
		else:
			c = UIKit.card(false, "", true)
			UIKit.card_body(c, Vector2(66, 84)).add_child(UIKit.center(UIKit.label("＋", 22, UIKit.DIM)))
		row.add_child(c)
	lv.add_child(row)
	col.add_child(lp)
	# 所持ゴーレム
	var rp := UIKit.pane(10)
	rp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var rv := UIKit.vbox(6)
	rp.add_child(rv)
	rv.add_child(_role_chips(role, "role"))
	var g := UIKit.grid(6, 6)
	for gid: String in R.golems:
		if not S.golems[gid]["unlocked"] or (role != "すべて" and R.golems[gid]["role"] != role):
			continue
		var c2 := UIKit.card(gid == gsel, R.golems[gid]["rarity"])
		var v2 := UIKit.card_body(c2, Vector2(92, 104))
		var idx := S.lineup.find(gid)
		v2.add_child(UIKit.center(UIKit.badge("編成 %d" % (idx + 1), UIKit.GOLD) if idx >= 0 else UIKit.label(" ", 10)))
		v2.add_child(UIKit.center(_golem_art(gid, 44)))
		v2.add_child(UIKit.center(UIKit.label(R.golems[gid]["name"], 11)))
		v2.add_child(UIKit.center(UIKit.label("%s Lv.%d" % [R.golems[gid]["rarity"], int(S.golems[gid]["level"])], 10, UIKit.DIM)))
		var g2 := gid
		c2.pressed.connect(func() -> void:
			if sel.get("golem", "") == g2:
				_act(Game.economy.lineup_toggle(S, g2))
			else:
				sel["golem"] = g2
				rebuild())
		g.add_child(c2)
	rv.add_child(UIKit.scroll(g))
	col.add_child(rp)
	_golem_detail(gsel, true)


func _role_chips(current: String, key: String) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 4)
	for r: String in ["すべて"] + ROLES:
		var rr := r
		f.add_child(UIKit.btn(r, "gold" if r == current else "wood", func() -> void:
			sel[key] = rr
			rebuild()))
	return f


func _golem_detail(gid: String, team: bool) -> void:
	var g: Dictionary = R.golems[gid]
	var st: Dictionary = S.golems[gid]
	var known: bool = st["unlocked"]
	var dp := UIKit.pane(12)
	var dv := UIKit.vbox(5)
	dp.add_child(dv)
	_add(dp, false, 270)
	dv.add_child(UIKit.center(_golem_art(gid, 120, not known)))
	var nh := UIKit.hbox(6)
	nh.alignment = BoxContainer.ALIGNMENT_CENTER
	nh.add_child(UIKit.label(g["name"] if known else "？？？", 17))
	nh.add_child(UIKit.rarity(g["rarity"]))
	dv.add_child(nh)
	dv.add_child(UIKit.center(UIKit.label("No.%s ｜ %s ｜ %s" % [gid.substr(1), g["role"], "ガチャ排出" if g["acquisition"] == "gacha" else "合成限定"], 11, UIKit.DIM)))
	if not known:
		dv.add_child(UIKit.center(UIKit.label("まだ出会っていないゴーレム", 12, UIKit.DIM)))
	else:
		var lvl := int(st["level"])
		var hp := Rules.golem_stat(int(g["hp"]), lvl)
		var atk := Rules.golem_stat(int(g["atk"]), lvl)
		dv.add_child(UIKit.stat_row("HP", sqrt(hp / 9000.0), UIKit.fmt(hp), "hp"))
		dv.add_child(UIKit.stat_row("攻撃", sqrt(atk / 1500.0), UIKit.fmt(atk), "red"))
		dv.add_child(UIKit.stat_row("射程", float(R.roles[g["role"]]["range"]) / 140.0, str(int(R.roles[g["role"]]["range"]))))
		dv.add_child(UIKit.stat_row("再生成", 0.0, "%d秒" % int(g["cooldown"])))
		dv.add_child(_cost_flow(g["cost"]))
		dv.add_child(UIKit.center(UIKit.tag(g["ability_text"])))
		var cid := Game.economy.core_id(gid)
		var need := Rules.golem_level_cost(lvl)
		var lh := UIKit.hbox(6)
		lh.alignment = BoxContainer.ALIGNMENT_CENTER
		lh.add_child(UIKit.label("Lv.%d ｜ 所持%d" % [lvl, int(st["copies"])], 12, UIKit.DIM))
		lh.add_child(UIKit.item_chip("mat", cid, "%d/%d" % [S.mat(cid), need], UIKit.OK if S.mat(cid) >= need else UIKit.NG))
		lh.add_child(UIKit.btn("育成", "blue", func() -> void: _act(Game.economy.level_up_golem(S, gid), "%s が Lv.%d になりました" % [g["name"], lvl + 1]), false, S.mat(cid) >= need and lvl < 100))
		dv.add_child(lh)
	var rc := _recipe_for(gid)
	if not rc.is_empty():
		dv.add_child(UIKit.section("合成レシピ"))
		var fh := UIKit.hbox(4)
		fh.alignment = BoxContainer.ALIGNMENT_CENTER
		fh.add_child(_golem_art(rc["input_a"], 36))
		fh.add_child(UIKit.label("＋", 16, UIKit.TRIM))
		fh.add_child(_golem_art(rc["input_b"], 36))
		dv.add_child(fh)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	dv.add_child(sp)
	if team and known:
		var idx := S.lineup.find(gid)
		if idx >= 0:
			var oh := UIKit.hbox(6)
			oh.alignment = BoxContainer.ALIGNMENT_CENTER
			oh.add_child(UIKit.btn("◀ 前へ", "wood", func() -> void:
				Game.economy.lineup_move(S, idx, idx - 1)
				_act("")))
			oh.add_child(UIKit.btn("後ろへ ▶", "wood", func() -> void:
				Game.economy.lineup_move(S, idx, idx + 1)
				_act("")))
			dv.add_child(oh)
		dv.add_child(UIKit.btn("編成から外す" if idx >= 0 else "編成に入れる", "red" if idx >= 0 else "green", func() -> void: _act(Game.economy.lineup_toggle(S, gid)), true))


func _recipe_for(gid: String) -> Dictionary:
	for r: Dictionary in R.fusion:
		if r["output"] == gid:
			return r
	return {}


# ================= ショップ =================
func _screen_shop() -> void:
	if tab == "mole":
		var col := UIKit.vbox(10)
		_add(col)
		var tp := UIKit.pane(10)
		var tv := UIKit.vbox(6)
		tp.add_child(tv)
		var b := S.best_mole()
		tv.add_child(UIKit.section("仲間の道のり（最も育ったモグラ：転生%d Lv.%d）" % [int(b["rebirth"]), int(b["level"])]))
		var row := UIKit.hbox(6)
		for k in Rules.MAX_MOLES:
			var slot: Dictionary = R.mole_slots[k]
			var own := k < S.moles.size()
			var nxt := k == S.moles.size()
			var c := UIKit.card(nxt, "", not own and not nxt)
			var v := UIKit.card_body(c, Vector2(108, 112))
			v.add_child(UIKit.center(UIKit.art("mole", "", 58, 48, {"index": k, "silhouette": not own and not nxt})))
			v.add_child(UIKit.center(UIKit.label(R.visuals["moles"][k]["name"], 12)))
			var req := "はじめから" if k == 0 else _req_text(slot)
			v.add_child(UIKit.center(UIKit.label(("仲間 ✔" if own else req), 10, UIKit.OK if own else UIKit.DIM)))
			if k > 0 and not own:
				v.add_child(UIKit.center(UIKit.label(UIKit.fmt(slot["price"]) + "G", 10, UIKit.GOLD)))
			c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(c)
		tv.add_child(row)
		col.add_child(tp)
		var dp := UIKit.pane(14)
		dp.size_flags_vertical = Control.SIZE_EXPAND_FILL
		col.add_child(dp)
		var slot2 := Game.economy.next_mole_slot(S)
		if slot2.is_empty():
			dp.add_child(UIKit.center(UIKit.label("すべてのモグラが仲間になりました", 18)))
			return
		var k2 := S.moles.size()
		var h := UIKit.hbox(16)
		dp.add_child(h)
		h.add_child(UIKit.art("mole", "", 200, 166, {"index": k2}))
		var dv := UIKit.vbox(6)
		dv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dv.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_child(dv)
		dv.add_child(UIKit.label("%s  （%d体目）" % [R.visuals["moles"][k2]["name"], k2 + 1], 20))
		var ok_req := Game.economy.mole_requirement_met(S, slot2)
		dv.add_child(UIKit.label("解放条件：いずれかのモグラが %s　%s" % [_req_text(slot2), "✔ 達成" if ok_req else "✘ 未達成"], 14, UIKit.OK if ok_req else UIKit.NG))
		dv.add_child(UIKit.item_chip("coin", "", UIKit.fmt(slot2["price"]), UIKit.OK if S.gold >= int(slot2["price"]) else UIKit.NG))
		dv.add_child(UIKit.wrap("穴は4箇所。5体目以降は交代要員になり、待機中は体力を回復します。迎えたモグラには空いているツルハシを自動で装備します（なければ未装備）。", 12, UIKit.DIM))
		var bb := UIKit.btn("%sG で迎える" % UIKit.fmt(slot2["price"]), "gold", func() -> void: _act(Game.economy.buy_mole(S), "新しいモグラが仲間になりました！"), true, ok_req and S.gold >= int(slot2["price"]))
		bb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		dv.add_child(bb)
		return
	var g := UIKit.grid(4, 10)
	for id in ["P01", "P02", "P03", "P04"]:
		var pm: Dictionary = R.pickaxes[id]
		var own := S.pickaxes.filter(func(p: Dictionary) -> bool: return p["id"] == id).size()
		var c := UIKit.card()
		var v := UIKit.card_body(c, Vector2(210, 230))
		if own > 0:
			v.add_child(UIKit.center(UIKit.badge("所持 %d" % own, Color("#3a8fd0"), Color.WHITE)))
		v.add_child(UIKit.center(UIKit.art("pickaxe", id, 96, 96)))
		v.add_child(UIKit.center(UIKit.label(pm["name"], 15)))
		v.add_child(UIKit.center(_pick_tags(pm)))
		var price := int(pm["shop_price"])
		var bid: String = id
		v.add_child(UIKit.center(UIKit.btn("%sG" % UIKit.fmt(price), "gold", func() -> void: _act(Game.economy.buy_pickaxe(S, bid), "%sを購入しました" % pm["name"]), false, S.gold >= price)))
		c.mouse_filter = Control.MOUSE_FILTER_PASS
		g.add_child(c)
	var p := UIKit.pane(12)
	var pv := UIKit.vbox(8)
	pv.add_child(g)
	pv.add_child(UIKit.label("等級5以上と特殊ツルハシは、製作所での製作やステージのドロップで入手できます。", 12, UIKit.DIM))
	p.add_child(UIKit.scroll(pv))
	_add(p)


func _req_text(slot: Dictionary) -> String:
	if int(slot["req_rebirth"]) > 0:
		return "転生%d回でLv.%d" % [int(slot["req_rebirth"]), int(slot["req_level"])]
	return "Lv.%d" % int(slot["req_level"])


# ================= 製作所 =================
func _screen_forge() -> void:
	if tab == "craft":
		var ids := ["P05", "P06", "P07", "P08", "P09", "P10", "SP01"]
		var cur: String = sel.get("craft", "P05")
		var list := UIKit.vbox(6)
		for id: String in ids:
			list.add_child(_row_card(UIKit.art("pickaxe", id, 40, 40), R.pickaxes[id]["name"], "特殊" if id.begins_with("SP") else "等級%d" % int(R.pickaxes[id]["tier"]), id == cur, func() -> void:
				sel["craft"] = id
				rebuild()))
		var lp := UIKit.pane(8)
		lp.add_child(UIKit.scroll(list))
		_add(lp, false, 250)
		var pm: Dictionary = R.pickaxes[cur]
		var rc := Game.economy.recipe(cur)
		var dp := UIKit.pane(14)
		var dv := UIKit.vbox(8)
		dp.add_child(dv)
		_add(dp)
		dv.add_child(UIKit.center(UIKit.art("pickaxe", cur, 150, 150)))
		dv.add_child(UIKit.center(UIKit.label(pm["name"], 19)))
		dv.add_child(UIKit.center(_pick_tags(pm)))
		dv.add_child(UIKit.section("必要素材"))
		var ok := S.gold >= int(rc.get("gold", 0))
		for k: String in rc.get("materials", {}):
			var need := int(rc["materials"][k])
			ok = ok and S.mat(k) >= need
			dv.add_child(_req_row("mat", k, "鍛造片 " + k, "%d / %d" % [S.mat(k), need], S.mat(k) >= need))
		dv.add_child(_req_row("coin", "", "ゴールド", UIKit.fmt(rc.get("gold", 0)), S.gold >= int(rc.get("gold", 0))))
		if cur.begins_with("SP"):
			dv.add_child(UIKit.label("※ 特殊ツルハシのレシピは暫定（仕様未定）", 11, UIKit.DIM))
		var bb := UIKit.btn("🔨 製作する", "green", func() -> void: _act(Game.economy.craft(S, cur), "%sが完成しました！" % pm["name"]), true, ok and not rc.is_empty())
		bb.size_flags_horizontal = Control.SIZE_SHRINK_END
		dv.add_child(bb)
		return
	var uid: int = sel.get("up", int(S.pickaxes[0]["uid"]))
	var list2 := UIKit.vbox(6)
	for p: Dictionary in S.pickaxes:
		var owner := S.pick_owner(int(p["uid"]))
		var u2 := int(p["uid"])
		list2.add_child(_row_card(UIKit.art("pickaxe", p["id"], 40, 40), "%s +%d" % [R.pickaxes[p["id"]]["name"], int(p["upgrade"])], (Game.mole_name(owner) + "が装備中") if owner >= 0 else "未装備", u2 == uid, func() -> void:
			sel["up"] = u2
			rebuild()))
	var lp2 := UIKit.pane(8)
	lp2.add_child(UIKit.scroll(list2))
	_add(lp2, false, 260)
	var q := S.pickaxe(uid)
	if q.is_empty():
		return
	var c := Game.economy.upgrade_cost(S, uid)
	var dp2 := UIKit.pane(14)
	var dv2 := UIKit.vbox(8)
	dp2.add_child(dv2)
	_add(dp2)
	var ah := UIKit.hbox(24)
	ah.alignment = BoxContainer.ALIGNMENT_CENTER
	var a1 := UIKit.vbox(2)
	a1.add_child(UIKit.art("pickaxe", q["id"], 100, 100))
	a1.add_child(UIKit.center(UIKit.label("+%d" % int(q["upgrade"]), 16)))
	ah.add_child(a1)
	ah.add_child(UIKit.label("➜", 34, UIKit.GOLD))
	var a2 := UIKit.vbox(2)
	a2.add_child(UIKit.art("pickaxe", q["id"], 124, 124))
	a2.add_child(UIKit.center(UIKit.label("+%d" % int(c["next"]), 19, UIKit.GOLD)))
	ah.add_child(a2)
	dv2.add_child(ah)
	dv2.add_child(UIKit.section("強化の効果"))
	dv2.add_child(UIKit.stat_row("速度補正", (1 + 0.05 * int(c["next"])) / 6.0, "×%.2f → ×%.2f" % [1 + 0.05 * int(q["upgrade"]), 1 + 0.05 * int(c["next"])]))
	dv2.add_child(UIKit.section("必要素材"))
	var okm := S.mat(c["shard"]) >= int(c["count"])
	dv2.add_child(_req_row("mat", c["shard"], "鍛造片 " + str(c["shard"]), "%d / %d" % [S.mat(c["shard"]), int(c["count"])], okm))
	dv2.add_child(_req_row("coin", "", "ゴールド", UIKit.fmt(c["gold"]), S.gold >= int(c["gold"])))
	var bb2 := UIKit.btn("⚒ 強化する（成功率100%）", "green", func() -> void: _act(Game.economy.upgrade(S, uid), "+%d になりました！" % int(c["next"])), true, okm and S.gold >= int(c["gold"]) and int(q["upgrade"]) < 100)
	bb2.size_flags_horizontal = Control.SIZE_SHRINK_END
	dv2.add_child(bb2)


func _row_card(icon: Control, title: String, sub: String, selected: bool, cb: Callable) -> Button:
	var c := UIKit.card(selected)
	c.custom_minimum_size = Vector2(220, 54)
	var h := UIKit.hbox(8)
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 8
	h.offset_right = -8
	h.add_child(icon)
	var v := UIKit.vbox(0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(UIKit.label(title, 13))
	v.add_child(UIKit.label(sub, 11, UIKit.DIM))
	h.add_child(v)
	c.add_child(h)
	c.pressed.connect(cb)
	return c


func _req_row(kind: String, id: String, name: String, value: String, ok: bool) -> PanelContainer:
	var p := UIKit.pane(6)
	var h := UIKit.hbox(8)
	h.add_child(UIKit.art(kind, id, 22, 22, {"animated": false}))
	var n := UIKit.label(name, 13)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(n)
	h.add_child(UIKit.label(value, 13, UIKit.OK if ok else UIKit.NG))
	p.add_child(h)
	return p


# ================= ガチャ =================
func _screen_gacha() -> void:
	var lp := UIKit.pane(12)
	var lv := UIKit.vbox(8)
	lp.add_child(lv)
	_add(lp, false, 250)
	var machine := GachaMachine.new()
	machine.custom_minimum_size = Vector2(220, 210)
	machine.spin_until = float(sel.get("spin", 0.0))
	lv.add_child(UIKit.center(machine))
	var rates := UIKit.hbox(4)
	rates.alignment = BoxContainer.ALIGNMENT_CENTER
	for r: String in R.gacha["rarity_weights"]:
		rates.add_child(UIKit.rarity(r))
		rates.add_child(UIKit.label("%d%%" % int(float(R.gacha["rarity_weights"][r]) * 100), 11))
	lv.add_child(rates)
	lv.add_child(UIKit.btn("1回  1,000G", "gold", func() -> void: _draw_gacha(1), true, S.gold >= 1000))
	lv.add_child(UIKit.btn("10連  10,000G", "red", func() -> void: _draw_gacha(10), true, S.gold >= 10000))
	var rp := UIKit.pane(12)
	var rv := UIKit.vbox(8)
	rp.add_child(rv)
	_add(rp)
	var res: Array = sel.get("gacha", [])
	if not res.is_empty():
		rv.add_child(UIKit.section("結果"))
		var g := UIKit.grid(5, 8)
		for r: Dictionary in res:
			var gid: String = r["id"]
			var c := UIKit.card(false, R.golems[gid]["rarity"])
			var v := UIKit.card_body(c, Vector2(120, 130))
			v.add_child(UIKit.center(UIKit.badge("NEW", Color("#e0453a"), Color.WHITE) if r["new"] else UIKit.label(" ", 10)))
			v.add_child(UIKit.center(_golem_art(gid, 56)))
			v.add_child(UIKit.center(UIKit.label(R.golems[gid]["name"], 12)))
			v.add_child(UIKit.center(UIKit.rarity(R.golems[gid]["rarity"])))
			g.add_child(c)
		rv.add_child(UIKit.scroll(g))
		return
	rv.add_child(UIKit.section("排出ラインナップ（30種）"))
	var list := UIKit.vbox(8)
	for rr in ["SSR", "SR", "R", "N"]:
		var h := UIKit.hbox(6)
		h.add_child(UIKit.rarity(rr))
		h.add_child(UIKit.label("%d%%を同レア内で均等" % int(float(R.gacha["rarity_weights"][rr]) * 100), 11, UIKit.DIM))
		list.add_child(h)
		var f := HFlowContainer.new()
		f.add_theme_constant_override("h_separation", 6)
		f.add_theme_constant_override("v_separation", 6)
		for gid: String in R.gacha["pool"]:
			if R.golems[gid]["rarity"] != rr:
				continue
			var c2 := UIKit.card(false, rr, not S.golems[gid]["unlocked"])
			var v2 := UIKit.card_body(c2, Vector2(78, 80))
			v2.add_child(UIKit.center(_golem_art(gid, 38, not S.golems[gid]["unlocked"])))
			v2.add_child(UIKit.center(UIKit.label(R.golems[gid]["name"] if S.golems[gid]["unlocked"] else "？？？", 10)))
			f.add_child(c2)
		list.add_child(f)
	rv.add_child(UIKit.scroll(list))


func _draw_gacha(n: int) -> void:
	var res := Game.economy.gacha(S, n)
	if res.is_empty():
		show_toast("ゴールドが足りません")
		return
	sel["gacha"] = res
	sel["spin"] = Time.get_ticks_msec() / 1000.0 + 0.8
	Game.run("")


# ================= 合成 =================
func _screen_fuse() -> void:
	var idx: int = sel.get("fuse", 0)
	var list := UIKit.vbox(6)
	for i in R.fusion.size():
		var r: Dictionary = R.fusion[i]
		var ii := i
		var can := Game.economy.can_fuse(S, r)
		list.add_child(_row_card(_golem_art(r["output"], 34), R.golems[r["output"]]["name"], "%s %s" % [R.golems[r["output"]]["rarity"], "素材OK" if can else ""], i == idx, func() -> void:
			sel["fuse"] = ii
			rebuild()))
	var lp := UIKit.pane(8)
	lp.add_child(UIKit.scroll(list))
	_add(lp, false, 250)
	var rc: Dictionary = R.fusion[idx]
	var dp := UIKit.pane(14)
	var dv := UIKit.vbox(10)
	dv.alignment = BoxContainer.ALIGNMENT_CENTER
	dp.add_child(dv)
	_add(dp)
	var altar := UIKit.hbox(14)
	altar.alignment = BoxContainer.ALIGNMENT_CENTER
	for key in ["input_a", "input_b"]:
		var gid: String = rc[key]
		var v := UIKit.vbox(2)
		v.add_child(UIKit.center(_golem_art(gid, 90, not S.golems[gid]["unlocked"])))
		v.add_child(UIKit.center(UIKit.label(R.golems[gid]["name"], 13)))
		var have := int(S.golems[gid]["copies"])
		v.add_child(UIKit.center(UIKit.label("所持 %d" % have, 12, UIKit.OK if have > 0 else UIKit.NG)))
		altar.add_child(v)
		altar.add_child(UIKit.label("＋" if key == "input_a" else "➜", 30, UIKit.TRIM))
	var ov := UIKit.vbox(2)
	var out: String = rc["output"]
	ov.add_child(UIKit.center(_golem_art(out, 130)))
	var oh := UIKit.hbox(6)
	oh.alignment = BoxContainer.ALIGNMENT_CENTER
	oh.add_child(UIKit.label(R.golems[out]["name"], 17))
	oh.add_child(UIKit.rarity(R.golems[out]["rarity"]))
	ov.add_child(oh)
	altar.add_child(ov)
	dv.add_child(altar)
	dv.add_child(UIKit.center(UIKit.tag(R.golems[out]["ability_text"])))
	var bh := UIKit.hbox(12)
	bh.alignment = BoxContainer.ALIGNMENT_CENTER
	bh.add_child(UIKit.item_chip("coin", "", UIKit.fmt(rc["gold"]), UIKit.OK if S.gold >= int(rc["gold"]) else UIKit.NG))
	bh.add_child(UIKit.btn("✨ 合成する", "green", func() -> void: _act(Game.economy.fuse(S, rc), "%sが誕生しました！" % R.golems[out]["name"]), true, Game.economy.can_fuse(S, rc)))
	dv.add_child(bh)
	dv.add_child(UIKit.center(UIKit.label("素材2体とゴールドで新しいゴーレムを1体生み出します（成功率100%）", 11, UIKit.DIM)))


# ================= 図鑑 =================
func _screen_dex() -> void:
	var role: String = sel.get("drole", "すべて")
	var gsel: String = sel.get("dex", "G01")
	var col := UIKit.vbox(8)
	_add(col)
	var cnt := 0
	for gid: String in S.golems:
		if S.golems[gid]["unlocked"]:
			cnt += 1
	var pp := UIKit.pane(10)
	var ph := UIKit.hbox(10)
	ph.add_child(UIKit.label("収集率", 13))
	var b := UIKit.bar(cnt / 50.0, "gold", 300, 14)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ph.add_child(b)
	ph.add_child(UIKit.label("%d / 50" % cnt, 14))
	pp.add_child(ph)
	col.add_child(pp)
	var gp := UIKit.pane(10)
	gp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var gv := UIKit.vbox(6)
	gp.add_child(gv)
	gv.add_child(_role_chips(role, "drole"))
	var g := UIKit.grid(7, 6)
	for gid: String in R.golems:
		var gm: Dictionary = R.golems[gid]
		var known: bool = S.golems[gid]["unlocked"]
		if tab == "own" and not known or tab == "none" and known or tab == "fuse" and gm["acquisition"] != "fusion":
			continue
		if role != "すべて" and gm["role"] != role:
			continue
		var c := UIKit.card(gid == gsel, gm["rarity"], not known)
		var v := UIKit.card_body(c, Vector2(84, 92))
		v.add_child(UIKit.label("No.%s" % gid.substr(1), 10, UIKit.DIM))
		v.add_child(UIKit.center(_golem_art(gid, 42, not known)))
		v.add_child(UIKit.center(UIKit.label(gm["name"] if known else "？？？", 10)))
		var g2 := gid
		c.pressed.connect(func() -> void:
			sel["dex"] = g2
			rebuild())
		g.add_child(c)
	gv.add_child(UIKit.scroll(g))
	col.add_child(gp)
	_golem_detail(gsel, false)


# ================= 設定 =================
func _screen_set() -> void:
	var st := S.settings
	var lp := UIKit.pane(14)
	var lv := UIKit.vbox(8)
	lp.add_child(lv)
	_add(lp)
	lv.add_child(UIKit.section("ウィンドウ"))
	lv.add_child(_toggle_row("常に最前面", "他のウィンドウより手前に表示", "always_on_top"))
	lv.add_child(_slider_row("ウィンドウの高さ", "height", 240, 420, "px"))
	lv.add_child(UIKit.section("テスト用"))
	var sh := UIKit.hbox(6)
	sh.add_child(UIKit.label("ゲーム速度", 14))
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sh.add_child(sp)
	for x in [1, 5, 20, 60]:
		var xx: int = x
		sh.add_child(UIKit.btn("×%d" % x, "gold" if int(st["speed"]) == x else "wood", func() -> void:
			st["speed"] = xx
			_act("", "ゲーム速度 ×%d" % xx)))
	lv.add_child(sh)
	lv.add_child(UIKit.wrap("※ 試遊で進行を早めるための設定です。本番では外します。", 11, UIKit.DIM))
	var rp := UIKit.pane(14)
	var rv := UIKit.vbox(8)
	rp.add_child(rv)
	_add(rp)
	rv.add_child(UIKit.section("サウンド"))
	rv.add_child(_slider_row("BGM 音量", "bgm", 0, 100, "%"))
	rv.add_child(_slider_row("効果音 音量", "se", 0, 100, "%"))
	rv.add_child(UIKit.wrap("※ BGM・効果音は未実装です（素材作成後に追加）。", 11, UIKit.DIM))
	rv.add_child(UIKit.section("記録"))
	rv.add_child(UIKit.label("勝利 %d ／ 敗北 %d ／ 周回 %d" % [int(S.stats["wins"]), int(S.stats["losses"]), int(S.stats["rounds"])], 13))
	var sp2 := Control.new()
	sp2.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rv.add_child(sp2)
	var rb := UIKit.btn("もう一度押すとセーブを消して最初から" if _reset_armed else "セーブを消して最初から", "red", func() -> void:
		if _reset_armed:
			_reset_armed = false
			Game.reset_save()
		else:
			_reset_armed = true
			rebuild())
	rv.add_child(rb)


func _toggle_row(title: String, desc: String, key: String) -> PanelContainer:
	var p := UIKit.pane(8)
	var h := UIKit.hbox(10)
	var v := UIKit.vbox(0)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(UIKit.label(title, 14))
	v.add_child(UIKit.label(desc, 11, UIKit.DIM))
	h.add_child(v)
	var on := bool(S.settings[key])
	h.add_child(UIKit.btn("ON" if on else "OFF", "green" if on else "wood", func() -> void:
		S.settings[key] = not on
		_act("")
		(get_parent() as Node).call("apply_window_settings")))
	p.add_child(h)
	return p


func _slider_row(title: String, key: String, lo: int, hi: int, unit: String) -> PanelContainer:
	var p := UIKit.pane(8)
	var h := UIKit.hbox(10)
	var l := UIKit.label(title, 14)
	l.custom_minimum_size.x = 140
	h.add_child(l)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.value = float(S.settings[key])
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(s)
	var v := UIKit.label("%d%s" % [int(s.value), unit], 13)
	v.custom_minimum_size.x = 60
	h.add_child(v)
	s.value_changed.connect(func(x: float) -> void:
		v.text = "%d%s" % [int(x), unit])
	s.drag_ended.connect(func(_c: bool) -> void:
		S.settings[key] = int(s.value)
		Game.run("")
		if key == "height":
			(get_parent() as Node).call("apply_window_settings"))
	p.add_child(h)
	return p


# ================= ステージ選択 =================
func _screen_stage() -> void:
	var g := UIKit.grid(5, 10)
	for i in R.stage_list.size():
		var st: Dictionary = R.stage_list[i]
		var locked := i > S.cleared
		var c := UIKit.card(i == S.stage_index, "", locked)
		var v := UIKit.card_body(c, Vector2(186, 140))
		v.alignment = BoxContainer.ALIGNMENT_BEGIN
		v.add_child(UIKit.art("stage", "", 174, 74, {"index": i}))
		var h := UIKit.hbox(6)
		h.add_child(UIKit.label("S%d" % (i + 1), 15, UIKit.GOLD))
		h.add_child(UIKit.label(("🔒 " if locked else "") + str(st["name"]), 13))
		v.add_child(h)
		var sub := "S%d クリアで解放" % i if locked else ("報酬 %sG%s" % [UIKit.fmt(st["gold"]), "  ✔CLEAR" if i < S.cleared else ""])
		v.add_child(UIKit.label(sub, 11, UIKit.OK if i < S.cleared else UIKit.DIM))
		var ii := i
		c.pressed.connect(func() -> void:
			Game.select_stage(ii)
			if ii <= S.cleared:
				close_menu())
		g.add_child(c)
	var p := UIKit.pane(12)
	var pv := UIKit.vbox(8)
	pv.add_child(g)
	pv.add_child(UIKit.label("戦闘中に選ぶと、次の周回から切り替わります。休憩所ステージは未実装（待機中のモグラは自動で回復します）。", 12, UIKit.DIM))
	p.add_child(UIKit.scroll(pv))
	_add(p)


## ガチャ筐体（仮絵）
class GachaMachine extends Control:
	var spin_until := 0.0

	func _process(_d: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var t := Time.get_ticks_msec() / 1000.0
		var c := Vector2(size.x / 2, 74)
		draw_circle(c, 64, Color(0.75, 0.91, 1, 0.3))
		draw_arc(c, 64, 0, TAU, 40, Color(0.9, 0.97, 1, 0.9), 3)
		var cols := [Color("#ff8ad0"), Color("#ffd45c"), Color("#7cc8ff"), Color("#a8f08a"), Color("#c79bff")]
		var spinning := t < spin_until
		for k in 12:
			var a := k * 2.4 + (t * 6.0 if spinning else 0.0)
			var r := 16.0 + (k % 3) * 14.0
			var p := c + Vector2(cos(a) * r, sin(a) * r * 0.6 + 12)
			draw_circle(p, 11, cols[k % 5])
			draw_arc(p, 11, 0, TAU, 16, Color(0, 0, 0, 0.3), 1)
		var body := PackedVector2Array([Vector2(size.x / 2 - 50, 132), Vector2(size.x / 2 + 50, 132), Vector2(size.x / 2 + 60, 206), Vector2(size.x / 2 - 60, 206)])
		draw_colored_polygon(body, Color("#c0504d"))
		draw_polyline(body + PackedVector2Array([body[0]]), Color("#5a1a14"), 3)
		draw_rect(Rect2(size.x / 2 - 18, 176, 36, 22), Color("#2a1a14"))
		var ang := t * 12.0 if spinning else 0.0
		var k2 := Vector2(size.x / 2, 154)
		draw_circle(k2, 13, Color("#ffd45c"))
		draw_line(k2 - Vector2(cos(ang), sin(ang)) * 11, k2 + Vector2(cos(ang), sin(ang)) * 11, Color("#6e4a10"), 5)
