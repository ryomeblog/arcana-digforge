class_name ArenaView
extends Control
## 戦闘レーンの描画（左：敵陣、右：自陣）。ロジックは BattleSystem、ここは表示のみ。

var _floats: Array = []      # {x, y, text, color, t}
var _banner := ""
var _banner_sub := ""
var _banner_t := 0.0
var _boss_t := 0.0


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Game.battle_event.connect(_on_event)


func _on_event(e: Dictionary) -> void:
	match e["type"]:
		"result":
			_banner_t = 3.0
			if e["win"]:
				_banner = "VICTORY"
				var drops: Array = e["drops"]
				_banner_sub = "+%s G%s%s ｜ 3秒後に再戦" % [UIKit.fmt(e["gold"]), "  ドロップ %d個" % drops.size() if drops.size() > 0 else "", "  初回クリア！" if e.get("first", false) else ""]
			else:
				_banner = "DEFEAT"
				_banner_sub = "報酬なし ｜ 3秒後に再戦"
		"boss":
			_boss_t = 2.0


func _process(delta: float) -> void:
	for f: Dictionary in Game.battle.floats:
		_floats.append({"x": f["x"], "text": f["text"], "kind": f["kind"], "t": 0.0})
	Game.battle.floats.clear()
	for f: Dictionary in _floats:
		f["t"] = float(f["t"]) + delta
	_floats = _floats.filter(func(f: Dictionary) -> bool: return float(f["t"]) < 0.8)
	_banner_t = maxf(0.0, _banner_t - delta)
	_boss_t = maxf(0.0, _boss_t - delta)
	queue_redraw()


func lane_x(x: float) -> float:
	return x / BattleSystem.LANE * size.x


func _draw() -> void:
	var s := Game.state
	var b := Game.battle
	var t := Time.get_ticks_msec() / 1000.0
	var v: Dictionary = Game.repo.visuals
	var ground := size.y - 44.0
	Art.battle_bg(self, Rect2(Vector2.ZERO, size), v["stage_themes"][s.stage_index])
	var bs := size.y / 250.0
	Art.base_enemy(self, Vector2(lane_x(BattleSystem.ENEMY_FRONT) - 18, ground + 6), bs, s.stage_index, t)
	Art.base_home(self, Vector2(lane_x(BattleSystem.HOME_FRONT) + 18, ground + 6), bs, t)
	var us := size.y / 260.0
	var units: Array = b.units.duplicate()
	units.sort_custom(func(a: Dictionary, c: Dictionary) -> bool: return int(a["uid"]) < int(c["uid"]))
	for u: Dictionary in units:
		var x := lane_x(float(u["x"]))
		var lunge := 0.0
		var since := t - float(u["hit_t"])
		if since >= 0.0 and since < 0.3:
			lunge = sin(since / 0.3 * PI) * 6.0 * (-1.0 if u["side"] == "g" else 1.0)
		var sc := us * (1.6 if u["boss"] else 1.0)
		var p := Vector2(x + lunge, ground + 2)
		if u["side"] == "g":
			var c := Art.col(v["ore_colors"][v["golem_ore"][u["id"]]])
			Art.golem(self, p, sc, c, u["role"], t + int(u["uid"]) * 0.13)
		else:
			Art.enemy(self, p, sc, u["id"], u["role"], t + int(u["uid"]) * 0.13, s.stage_index)
		var hb := Rect2(x - 16, ground - 58 * sc, 32, 4)
		draw_rect(hb, Color(0, 0, 0, 0.6))
		draw_rect(Rect2(hb.position, Vector2(32 * float(u["hp"]) / float(u["max"]), 4)), Art.col("#9ed06a") if u["side"] == "g" else Art.col("#e0675a"))
	var f := UIKit.font()
	for fl: Dictionary in _floats:
		var k := float(fl["t"]) / 0.8
		var c2 := Color.WHITE
		if fl["kind"] == "heal":
			c2 = Art.col("#b7f08a")
		draw_string_outline(f, Vector2(lane_x(float(fl["x"])) - 12, ground - 64 - 26 * k), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 5, Color(0, 0, 0, 1 - k))
		draw_string(f, Vector2(lane_x(float(fl["x"])) - 12, ground - 64 - 26 * k), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(c2, 1 - k))
	# 拠点HP
	_hp_box(Rect2(8, 6, 190, 34), "敵陣  %s / %s" % [UIKit.fmt(b.enemy_hp), UIKit.fmt(b.enemy_max)], b.enemy_hp / b.enemy_max, "red", false)
	_hp_box(Rect2(size.x - 198, 6, 190, 34), "自陣  %s / %s" % [UIKit.fmt(b.home_hp), UIKit.fmt(b.home_max)], b.home_hp / b.home_max, "hp", true)
	var st: Dictionary = Game.repo.stage_list[s.stage_index]
	var status := "S%d %s ｜ 周回 %d ｜ %s" % [s.stage_index + 1, st["name"], int(s.stats["rounds"]) + 1, "ボス出現中！" if b.boss_spawned else "敵陣HP %d%%でボス" % int(float(st["boss_threshold"]) * 100)]
	var sw := f.get_string_size(status, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 24
	draw_style_box(UIKit.sb(Color(0, 0, 0, 0.7), Color(0, 0, 0, 0), 0, 999), Rect2(size.x / 2 - sw / 2, 6, sw, 22))
	draw_string(f, Vector2(size.x / 2 - sw / 2 + 12, 22), status, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.CREAM)
	if _boss_t > 0.0:
		var a := minf(1.0, _boss_t)
		draw_string_outline(f, Vector2(size.x * 0.22, size.y * 0.45), "BOSS 出現！", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 8, Color(0, 0, 0, a))
		draw_string(f, Vector2(size.x * 0.22, size.y * 0.45), "BOSS 出現！", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color(1, 0.4, 0.3, a))
	if _banner_t > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.25))
		var col := Art.col("#ffe27a") if _banner == "VICTORY" else Art.col("#ff8f7f")
		var bw := f.get_string_size(_banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 44).x
		draw_string_outline(f, Vector2(size.x / 2 - bw / 2, size.y / 2), _banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, 10, Color.BLACK)
		draw_string(f, Vector2(size.x / 2 - bw / 2, size.y / 2), _banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, col)
		var sw2 := f.get_string_size(_banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
		draw_string_outline(f, Vector2(size.x / 2 - sw2 / 2, size.y / 2 + 24), _banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 5, Color.BLACK)
		draw_string(f, Vector2(size.x / 2 - sw2 / 2, size.y / 2 + 24), _banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color.WHITE)


func _hp_box(r: Rect2, text: String, ratio: float, kind: String, right: bool) -> void:
	draw_style_box(UIKit.sb(Color(0, 0, 0, 0.72), Color.BLACK, 1, 8), r)
	var f := UIKit.font()
	var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	var tx := r.end.x - tw - 10 if right else r.position.x + 10
	draw_string(f, Vector2(tx, r.position.y + 16), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.CREAM)
	var br := Rect2(r.position.x + 10, r.position.y + 22, r.size.x - 20, 7)
	draw_rect(br, Color(0, 0, 0, 0.7))
	var c: Array = BarView.COLORS[kind]
	if ratio > 0:
		Art.vgrad(self, Rect2(br.position, Vector2(br.size.x * clampf(ratio, 0, 1), br.size.y)), c[0], c[1])
