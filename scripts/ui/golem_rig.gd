class_name GolemRig
extends Node2D
## 戦場の1体（ゴーレム・敵）。立ち絵に格子メッシュを張り、足元・腰・胸・頭の4関節でソフトウェア変形する。
## モーションは data/golem_designs.json の motions（フレーム数・hit_frame）を 30fps で再生する。
## 攻撃は「当たるフレーム」がロジックの命中（unit.hit_t）にそろうよう、前回の命中＋攻撃間隔から逆算して始める。
## 演出は effects の sync（例 "attack_claw@20"）のフレームで BattleFx に依頼する。
## カットアウトの部位分けスプライトが揃ったら、このクラスのメッシュ部分だけを差し替える。

signal fx_request(rig: GolemRig, effect: Dictionary)

const FPS := 30.0
const COLS := 6
const ROWS := 10
## 関節の高さ（足元からの割合）
const JOINTS := [0.0, 0.34, 0.6, 0.82]

var target_x := 0.0
var target_px := Vector2.ZERO   ## 攻撃先（BattleView が毎回渡す）
var role := ""
var gid := ""
var is_golem := true
var dir := -1.0                 ## 向き（-1 = 左向き。ゴーレム）
var palette: Array = []
var design: Dictionary = {}

var _mesh: Polygon2D
var _sheet: UnitSheetSprite
var _shadow: Polygon2D
var _hp_root: Node2D
var _hp_fill: Polygon2D
var _rest: PackedVector2Array    ## メッシュの元の頂点（足元原点）
var _weights: Array = []         ## 頂点ごとの [w0..w3]
var _h := 84.0
var _motions: Dictionary = {}    ## id -> {frames, hit, loop}
var _attacks: Array = []         ## 攻撃系モーションID（複数なら 2:1 で切替）
var _effects: Array = []
var _cur := "idle"
var _f := 0.0                    ## 現在フレーム
var _speed := 1.0
var _hp := -1.0
var _hp_ratio := 1.0
var _hp_show := 0.0
var _hit_t := -9.0
var _last_hit_clock := -99.0
var _interval := 1.5
var _attack_count := 0
var _hurt := 0.0
var _flash := 0.0
var _fired: Dictionary = {}      ## このモーション再生中に発火済みの演出
var _sfx_m: Dictionary = {}      ## モーションID -> [固有の効果音]（開始時に1つ鳴らす）
var _sfx_e: Dictionary = {}      ## 演出ID -> [固有の効果音]（演出が出た瞬間に鳴らす）
var _dead := false
var _t := 0.0
var _fall := 0.0                 ## 撃破時の落下（0→1）
var _flyer := false              ## 飛ぶ・浮く（ドラゴン・不死鳥・浮遊系）。地面から浮いて進む
var _hover := 0.0                ## 浮いている高さ（px）
var _hn := PackedFloat32Array()  ## 頂点ごとの高さ（0 足元〜1 頭頂）。歩行の足さばき用


## モグラの採掘：30f のツルハシ振り（14f で当たり）をループ再生する。当たりは fx_request（id="dig_hit"）で知らせる
func setup_digger(tex: Texture2D, height: float) -> void:
	is_golem = true
	dir = -1.0
	_h = height
	design = {"attack": {"type": "melee"}, "motions": [{"id": "attack_dig", "frames": 30, "hit_frame": 14, "loop": true}],
		"effects": [{"id": "dig_hit", "frames": 12, "anchor": "ground_target", "phase": "impact", "sync": "attack_dig@14"}]}
	palette = ["#c89a6a", "#8a5a2a", "#f0dcc0", "#ffffff"]
	_load_motions()
	_build_shadow()
	_build_mesh(tex)
	_build_hp()
	play("attack_dig", randf() * 30.0)


func set_speed(sp: float) -> void:
	_speed = sp


func is_flying() -> bool:
	return _flyer


func hover_height() -> float:
	return _hover


func setup(tex: Texture2D, height: float, golem: bool, unit_id: String, unit_role: String, interval: float) -> void:
	is_golem = golem
	gid = unit_id
	role = unit_role
	dir = -1.0 if golem else 1.0
	_h = height
	_interval = interval
	_t = randf() * 10.0
	design = Game.designs.get(unit_id, {})  # ゴーレムも敵もバイブルから
	palette = design.get("palette", ["#ffd45c", "#c8453a", "#fff2dc", "#ffffff"] if golem else ["#a8e06a", "#ff6a5a", "#fff2dc", "#ffffff"])
	_load_motions()
	if golem:
		_load_sfx()
	_build_shadow()
	_build_mesh(tex)
	_try_sheet(unit_id)
	_build_hp()
	if _motions.has("roar"):
		play("roar")  # ボスの登場
	else:
		play("spawn" if _motions.has("spawn") else "idle")


# ---------------- 準備 ----------------

func _load_motions() -> void:
	var ms: Array = design.get("motions", [])
	if ms.is_empty():  # 敵や未設計：共通の動作
		ms = [{"id": "idle", "frames": 30, "loop": true}, {"id": "walk", "frames": 24, "loop": true},
			{"id": "attack", "frames": 36, "hit_frame": 22}, {"id": "hurt", "frames": 14}, {"id": "death", "frames": 30}]
	for m: Dictionary in ms:
		var id := String(m["id"])
		var frames := int(m.get("frames", 30))
		_motions[id] = {"frames": frames, "hit": int(m.get("hit_frame", int(frames * 0.55))), "loop": bool(m.get("loop", false))}
		if _kind(id) == "attack":
			_attacks.append(id)
	var arche := String(design.get("archetype", ""))
	for id: String in _motions:
		if id.begins_with("fly") or id.begins_with("float") or id.begins_with("hover"):
			_flyer = true
	if arche in ["dragon", "phoenix"]:
		_flyer = true
	if _flyer:
		# 浮いて進む：移動・待機は飛行／浮遊の動作を優先（地上の walk より）
		for id in ["fly", "fly_hover", "hover_move", "float_move", "float_walk"]:
			if _motions.has(id):
				_motions["walk"] = _motions[id]
				break
		for id in ["fly_idle", "hover_idle", "float_idle"]:
			if _motions.has(id):
				_motions["idle"] = _motions[id]
				break
		var floaty := not (arche in ["dragon", "phoenix"] or _motions.has("fly"))
		_hover = _h * (0.18 if floaty else 0.56)  # 浮遊はすこし、飛行は地面影と分かる高さに
	if not _motions.has("walk"):
		for id: String in _motions:
			if id.begins_with("dash"):
				_motions["walk"] = _motions[id]
				break
	if not _motions.has("idle"):
		for id: String in _motions:
			if id.ends_with("idle"):
				_motions["idle"] = _motions[id]
				break
	if not _motions.has("idle"):
		_motions["idle"] = {"frames": 30, "hit": 0, "loop": true}
	_effects = design.get("effects", [])


static func _kind(id: String) -> String:
	for k in ["attack", "heal", "buff", "counter", "barrier", "fortify", "guard", "absorb", "anchor"]:
		if id.begins_with(k):
			return "attack" if k in ["attack", "heal", "buff"] else "skill"
	for k in ["walk", "fly", "float", "hover", "dash"]:
		if id.begins_with(k):
			return "walk"
	for k in ["idle", "hurt", "death", "spawn", "takeoff", "land", "roar"]:
		if id.begins_with(k):
			return k
	return "idle"


func _build_shadow() -> void:
	_shadow = Polygon2D.new()
	var pts := PackedVector2Array()
	for i in 20:
		var a := TAU * i / 20.0
		pts.append(Vector2(cos(a) * _h * 0.36, sin(a) * _h * 0.07))
	_shadow.polygon = pts
	_shadow.color = Color(0, 0, 0, 0.35)
	add_child(_shadow)


func _build_mesh(tex: Texture2D) -> void:
	_mesh = Polygon2D.new()
	_mesh.texture = tex
	add_child(_mesh)
	if tex == null:
		return
	var bb := _used_rect(tex)
	var sc := _h / float(bb.size.y)
	var feet := Vector2(bb.position.x + bb.size.x * 0.5, bb.position.y + bb.size.y)
	var uv := PackedVector2Array()
	_rest = PackedVector2Array()
	_hn = PackedFloat32Array()
	_weights.clear()
	for r in ROWS + 1:
		for c in COLS + 1:
			var p := Vector2(bb.position.x + bb.size.x * c / float(COLS), bb.position.y + bb.size.y * r / float(ROWS))
			uv.append(p)
			var local := (p - feet) * sc
			_rest.append(local)
			var hn := 1.0 - float(r) / ROWS  # 0 足元 → 1 頭頂
			_hn.append(hn)
			_weights.append(_weights_for(hn))
	var polys: Array = []
	for r in ROWS:
		for c in COLS:
			var i := r * (COLS + 1) + c
			polys.append(PackedInt32Array([i, i + 1, i + COLS + 2]))
			polys.append(PackedInt32Array([i, i + COLS + 2, i + COLS + 1]))
	_mesh.uv = uv
	_mesh.polygon = _rest
	_mesh.polygons = polys


static var _rects: Dictionary = {}


static func _used_rect(tex: Texture2D) -> Rect2i:
	## 透明でない範囲（テクスチャごとに1回だけ調べる）
	var key := tex.resource_path
	if _rects.has(key):
		return _rects[key]
	var bb := Rect2i(0, 0, tex.get_width(), tex.get_height())
	var img := tex.get_image()
	if img:
		var used := img.get_used_rect()
		if used.size.x > 0:
			bb = used
	_rects[key] = bb
	return bb


static func _weights_for(hn: float) -> Array:
	## 高さに応じて隣り合う関節へ滑らかに配分
	var w := [0.0, 0.0, 0.0, 0.0]
	for i in 4:
		var c: float = JOINTS[i]
		var lo: float = JOINTS[i - 1] if i > 0 else -1.0
		var hi: float = JOINTS[i + 1] if i < 3 else 2.0
		if hn >= c:
			w[i] = clampf(1.0 - (hn - c) / maxf(hi - c, 0.001), 0.0, 1.0)
		else:
			w[i] = clampf(1.0 - (c - hn) / maxf(c - lo, 0.001), 0.0, 1.0)
	var s := 0.0
	for v: float in w:
		s += v
	for i in 4:
		w[i] = w[i] / maxf(s, 0.0001)
	return w


func _build_hp() -> void:
	_hp_root = Node2D.new()
	_hp_root.position = Vector2(-_h * 0.3, -_h - 12 - _hover)
	var track := Polygon2D.new()
	track.polygon = PackedVector2Array([Vector2(0, 0), Vector2(_h * 0.6, 0), Vector2(_h * 0.6, 5), Vector2(0, 5)])
	track.color = Color(0, 0, 0, 0.8)
	_hp_root.add_child(track)
	_hp_fill = Polygon2D.new()
	_hp_fill.color = Color("#8fe07a") if is_golem else Color("#ff8a7a")
	_hp_root.add_child(_hp_fill)
	_hp_root.modulate.a = 0.0
	add_child(_hp_root)


# ---------------- モーション ----------------

func _try_sheet(unit_id: String) -> void:
	## ComfyUI/Qwen の統合シートがあれば、メッシュ変形の代わりに使う
	_sheet = UnitSheetSprite.create(unit_id, _h)
	if _sheet == null:
		return
	_mesh.visible = false
	add_child(_sheet)


func _visual() -> CanvasItem:
	return _sheet if _sheet != null else _mesh


func _update_visual() -> void:
	if _sheet != null:
		_sheet.set_motion_frame(_cur, _f)
		_apply_sheet_pose(_pose(), _hover * (1.0 - _fall))
	else:
		_apply_pose(_pose())
	var fl := 1.0 + _flash * 2.2
	var visual := _visual()
	visual.modulate = Color(fl, fl, fl, visual.modulate.a)


func _apply_sheet_pose(po: Dictionary, hover: float) -> void:
	## 焼き出しシートは関節を曲げられないため、接地位置を軸に全身へ姿勢を重ねる
	var dx := float(po["dx"])
	var dy := float(po["dy"])
	_sheet.position = Vector2(dx, dy - hover)
	_sheet.rotation = float(po["lean"]) + float(po["chest"]) * 0.55 + float(po["head"]) * 0.15
	_sheet.scale = Vector2(float(po["sx"]), float(po["sy"]))
	var lift := clampf((hover - dy) / maxf(_h, 1.0), 0.0, 1.0)
	_shadow.scale = Vector2(1.0 + dy / _h * 0.8 - lift * 0.5, 1.0 - lift * 0.4)
	_shadow.modulate.a = 1.0 - lift * 0.55
	_shadow.position.x = dx * 0.5


func play(id: String, from_frame := 0.0, speed := 1.0) -> void:
	if not _motions.has(id):
		id = "idle"
	if _sfx_m.has(id) and (id != _cur or _kind(id) == "attack"):
		_sound(_sfx_m[id], float(motion_frames(id)) / FPS / maxf(speed, 0.1))
	_cur = id
	_f = from_frame
	_speed = speed
	_fired.clear()


func motion_frames(id: String) -> int:
	return int(_motions.get(id, {"frames": 30})["frames"])


func _next_attack() -> String:
	if _attacks.is_empty():
		return "idle"
	if _attacks.size() == 1:
		return _attacks[0]
	return _attacks[1] if (_attack_count % 3) == 2 else _attacks[0]  # 2回は通常技、3回目は大技


func update_from(u: Dictionary, now: float) -> void:
	var hp := float(u["hp"])
	if _hp >= 0.0 and hp < _hp - 0.01:
		_hurt = 1.0
		_flash = 1.0
		_hp_show = 2.5
		Sfx.play_throttled("unit_hit_0%d" % randi_range(1, 3), 0.06, randf_range(0.92, 1.08), 0.35)
		if _kind(_cur) in ["idle", "walk"] and _motions.has("hurt"):
			play("hurt")
	_hp = hp
	_hp_ratio = clampf(hp / float(u["max"]), 0.0, 1.0)
	var ht := float(u["hit_t"])
	if ht != _hit_t and ht > 0.0:
		_hit_t = ht
		_last_hit_clock = now
		var id := _cur
		if _kind(_cur) != "attack":
			# 交戦の初撃：溜めを短縮して当たりから見せる
			id = _next_attack()
			var m: Dictionary = _motions.get(id, {"hit": 0})
			play(id, maxf(0.0, float(m["hit"]) - 6.0), _fit_speed(id))
		_attack_count += 1
		if not _sfx_m.has(_cur):  # 固有の効果音がある技は、汎用の攻撃音を重ねない
			Sfx.play_throttled(_attack_sound(), 0.07, randf_range(0.94, 1.06), 0.4)


func _fit_speed(id: String) -> float:
	## 攻撃間隔より長い技は速めて間に合わせる
	var frames := float(motion_frames(id))
	return maxf(1.0, frames / (_interval * FPS))


func _process(delta: float) -> void:
	if _dead:
		return
	_t += delta
	var now := Time.get_ticks_msec() / 1000.0
	# 次の命中を予測して攻撃を始める（交戦中＝直前に命中した）
	if now - _last_hit_clock < _interval + 0.4 and _kind(_cur) != "attack":
		var id := _next_attack()
		var sp := _fit_speed(id)
		var lead := float(_motions.get(id, {"hit": 0})["hit"]) / FPS / sp
		if now >= _last_hit_clock + _interval - lead:
			play(id, 0.0, sp)
	# 移動
	var dx := target_x - position.x
	var walking := absf(dx) > 0.4
	position.x += dx * (1.0 - exp(-12.0 * delta))
	var m: Dictionary = _motions[_cur]
	_f += delta * FPS * _speed
	_fire_effects()
	if _f >= float(m["frames"]):
		if bool(m["loop"]):
			_f = fmod(_f, float(m["frames"]))
			_fired.clear()
		else:
			play("walk" if walking else "idle")
	elif _kind(_cur) in ["idle", "walk"]:
		var want := "walk" if walking else "idle"
		if _cur != want and _motions.has(want):
			play(want, _f)
	_hurt = maxf(0.0, _hurt - delta * 4.0)
	_flash = maxf(0.0, _flash - delta * 6.0)
	_hp_show = maxf(0.0, _hp_show - delta)
	_update_visual()
	var w := _h * 0.6 * _hp_ratio
	_hp_fill.polygon = PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, 5), Vector2(0, 5)])
	_hp_root.modulate.a = clampf(_hp_show, 0.0, 1.0) if _hp_ratio < 0.999 else 0.0


func _fire_effects() -> void:
	## sync は "motion@frame" をカンマで複数並べられる（例 "walk@6,walk@18"）
	for e: Dictionary in _effects:
		for sync: String in String(e.get("sync", "")).split(","):
			var at := sync.find("@")
			if at < 0 or sync.substr(0, at) != _cur:
				continue
			var fr := int(sync.substr(at + 1))
			var key := String(e["id"]) + sync
			if _f >= fr and not _fired.has(key):
				_fired[key] = true
				fx_request.emit(self, e)
				if _sfx_e.has(e["id"]):
					_sound(_sfx_e[e["id"]], float(e.get("frames", 24)) / FPS)


# ---------------- ポーズ（関節角・伸縮・移動） ----------------

func _pose() -> Dictionary:
	var m: Dictionary = _motions[_cur]
	var frames := float(m["frames"])
	var p := clampf(_f / frames, 0.0, 1.0)
	var hit := float(m["hit"]) / frames
	var po := {"lean": 0.0, "hip": 0.0, "chest": 0.0, "head": 0.0, "sx": 1.0, "sy": 1.0, "dx": 0.0, "dy": 0.0, "step": 0.0}
	var kind := _kind(_cur)
	var big := _h >= 100.0
	match kind:
		"idle":
			var b := sin(TAU * p)
			if _flyer:
				po["dy"] = sin(TAU * p * 2.0) * _h * 0.04  # 空中でゆっくり上下
			po["sy"] = 1.0 + b * 0.018
			po["sx"] = 1.0 - b * 0.008
			po["chest"] = b * 0.02
			po["head"] = sin(TAU * p + 0.8) * 0.03
		"walk":
			if _flyer:
				# 羽ばたき：打ち下ろしで少し沈んで伸び、打ち上げで縮む。前傾して滑空
				var wb := sin(TAU * p * 2.0)
				po["dy"] = wb * _h * 0.045
				po["sy"] = 1.0 + wb * 0.035
				po["sx"] = 1.0 - wb * 0.02
				po["lean"] = 0.1 * dir
				po["chest"] = -wb * 0.03 * dir
				po["head"] = sin(TAU * p * 2.0 + 0.9) * 0.04
			else:
				var ph := TAU * p * 2.0
				po["dy"] = -absf(sin(ph * 0.5)) * _h * (0.03 if big else 0.045)
				po["lean"] = 0.06 * dir + sin(ph * 0.5) * 0.025
				po["hip"] = sin(ph * 0.5) * 0.05
				po["chest"] = -sin(ph * 0.5) * 0.04
				po["head"] = sin(ph * 0.5 + 0.6) * 0.03
				po["sy"] = 1.0 - absf(cos(ph * 0.5)) * 0.025
				po["step"] = sin(ph * 0.5) * _h * 0.06  # 足さばき（足元を前後に振る）
		"attack", "skill":
			_attack_pose(po, p, hit)
		"hurt":
			var k := sin(PI * p)
			po["lean"] = -0.18 * dir * k
			po["chest"] = -0.12 * dir * k
			po["head"] = -0.15 * dir * k
			po["dx"] = -dir * _h * 0.08 * k
		"death":
			po["lean"] = -0.6 * dir * _ease_in(p)
			po["sy"] = 1.0 - 0.15 * p
			po["dx"] = -dir * _h * 0.15 * p
			po["dy"] = _h * 0.12 * _ease_in(p)
		"roar":
			# ボスの登場：のけぞって伸び上がり、咆哮の瞬間に前へ突き出す
			var hp2 := float(m["hit"]) / frames
			if p < hp2:
				var w := _ease_out(p / maxf(hp2, 0.01))
				po["lean"] = -0.12 * dir * w
				po["chest"] = -0.2 * dir * w
				po["head"] = -0.25 * dir * w
				po["sy"] = 1.0 + 0.1 * w
			else:
				var k := 1.0 - _ease_out((p - hp2) / maxf(1.0 - hp2, 0.01))
				po["chest"] = 0.15 * dir * k
				po["head"] = 0.25 * dir * k
				po["sx"] = 1.0 + 0.08 * k
				po["dx"] = sin(_t * 60.0) * 2.0 * k  # 咆哮の震え
		"spawn":
			var e := _ease_out_back(clampf(p * 1.4, 0.0, 1.0))
			po["sy"] = lerpf(0.2, 1.0, e)
			po["sx"] = lerpf(1.4, 1.0, e)
		"takeoff":
			po["dy"] = -_h * 0.4 * _ease_in(p)
			po["lean"] = 0.15 * dir * sin(PI * p)
		"land":
			po["dy"] = -_h * 0.4 * (1.0 - _ease_out(p))
			po["sy"] = 1.0 - 0.1 * sin(PI * p)
	if _hurt > 0.0 and kind != "hurt":
		po["lean"] = float(po["lean"]) - 0.1 * dir * _hurt
		po["dx"] = float(po["dx"]) - dir * _h * 0.05 * _hurt
	return po


func _attack_pose(po: Dictionary, p: float, hit: float) -> void:
	## 種類ごとの攻撃：近接＝溜め（後傾）→叩きつけ（前傾＋潰れ）→戻り。範囲＝高く伸び上がって地面へ。
	## 飛び道具・魔法・ブレス・光線＝のけぞって溜め→前へ突き出す反動。回復・支援＝伸び上がって輝く。
	var atype := String(design.get("attack", {}).get("type", "melee"))
	if _cur.begins_with("heal") or _cur.begins_with("buff"):
		atype = "heal"
	var wind := clampf(p / maxf(hit, 0.01), 0.0, 1.0)
	var after := clampf((p - hit) / maxf(1.0 - hit, 0.01), 0.0, 1.0)
	var pre := p < hit
	match atype:
		"melee":
			if pre:
				var w := _ease_out(wind)
				po["lean"] = -0.14 * dir * w
				po["chest"] = -0.22 * dir * w
				po["head"] = -0.1 * dir * w
				po["sy"] = 1.0 + 0.05 * w
				if wind > 0.75:  # 振り下ろし
					var s := (wind - 0.75) / 0.25
					po["lean"] = lerpf(-0.14, 0.2, s) * dir
					po["chest"] = lerpf(-0.22, 0.3, s) * dir
					po["dx"] = dir * _h * 0.2 * s
			else:
				var k := 1.0 - _ease_out(after)
				po["lean"] = 0.2 * dir * k
				po["chest"] = 0.3 * dir * k
				po["head"] = 0.15 * dir * k
				po["dx"] = dir * _h * 0.2 * k
				po["sy"] = 1.0 - 0.1 * k
				po["sx"] = 1.0 + 0.08 * k
		"aoe":
			if pre:
				var w := _ease_out(wind)
				po["sy"] = 1.0 + 0.12 * w
				po["sx"] = 1.0 - 0.05 * w
				po["chest"] = -0.15 * dir * w
				po["dy"] = -_h * 0.08 * w
				if wind > 0.8:
					var s := (wind - 0.8) / 0.2
					po["sy"] = lerpf(1.12, 0.82, s)
					po["sx"] = lerpf(0.95, 1.15, s)
					po["dy"] = lerpf(-_h * 0.08, 0.0, s)
					po["chest"] = lerpf(-0.15, 0.25, s) * dir
			else:
				var k := 1.0 - _ease_out(after)
				po["sy"] = 1.0 - 0.18 * k
				po["sx"] = 1.0 + 0.15 * k
				po["chest"] = 0.25 * dir * k
		"heal":
			var k := sin(PI * p)
			po["sy"] = 1.0 + 0.08 * k
			po["chest"] = -0.08 * dir * k
			po["head"] = -0.12 * dir * k
			po["dy"] = -_h * 0.05 * k
		_:  # projectile / beam / breath
			if pre:
				var w := _ease_out(wind)
				po["lean"] = -0.08 * dir * w
				po["chest"] = -0.2 * dir * w
				po["head"] = -0.18 * dir * w
				po["sy"] = 1.0 + 0.04 * w
			else:
				var k := 1.0 - _ease_out(after)
				po["lean"] = 0.1 * dir * k
				po["chest"] = 0.18 * dir * k
				po["head"] = 0.2 * dir * k
				po["dx"] = -dir * _h * 0.05 * k  # 撃った反動で少し下がる


func _apply_pose(po: Dictionary) -> void:
	if _rest.is_empty():
		return
	var angles := [float(po["lean"]), float(po["hip"]), float(po["chest"]), float(po["head"])]
	# 関節の現在位置と累積角
	var jp: Array = []
	var ja: Array = []
	var acc := 0.0
	var hover := _hover * (1.0 - _fall)  # 撃破されると地面へ落ちる
	var pos := Vector2(float(po["dx"]), float(po["dy"]) - hover)
	for i in 4:
		acc += angles[i]
		if i > 0:
			var seg: float = (JOINTS[i] - JOINTS[i - 1]) * _h * float(po["sy"])
			pos += Vector2(0, -seg).rotated(acc - angles[i])
		jp.append(pos)
		ja.append(acc)
	var out := PackedVector2Array()
	out.resize(_rest.size())
	var sx := float(po["sx"])
	var sy := float(po["sy"])
	for v in _rest.size():
		var r := _rest[v]
		var w: Array = _weights[v]
		var acc_p := Vector2.ZERO
		for i in 4:
			var wi: float = w[i]
			if wi <= 0.0:
				continue
			var jy: float = -JOINTS[i] * _h
			var local := Vector2(r.x * sx, (r.y - jy) * sy)
			acc_p += (jp[i] + local.rotated(ja[i])) * wi
		var stp := float(po["step"])
		if stp != 0.0 and _hn[v] < 0.3:
			acc_p.x += stp * (1.0 - _hn[v] / 0.3)
		out[v] = acc_p
	_mesh.polygon = out
	var lift := clampf((hover - float(po["dy"])) / _h, 0.0, 1.0)
	_shadow.scale = Vector2(1.0 + float(po["dy"]) / _h * 0.8 - lift * 0.5, 1.0 - lift * 0.4)
	_shadow.modulate.a = 1.0 - lift * 0.55
	_shadow.position.x = float(po["dx"]) * 0.5


static func _ease_out(x: float) -> float:
	return 1.0 - pow(1.0 - x, 3.0)


static func _ease_in(x: float) -> float:
	return x * x * x


static func _ease_out_back(x: float) -> float:
	var c1 := 1.70158
	var c3 := c1 + 1.0
	return 1.0 + c3 * pow(x - 1.0, 3.0) + c1 * pow(x - 1.0, 2.0)


# ---------------- 撃破 ----------------

func die() -> void:
	Sfx.play_throttled("unit_die", 0.1, randf_range(0.9, 1.1), 0.45)
	_hp_root.visible = false
	play("death")
	var frames := float(motion_frames("death"))
	var tw := create_tween()
	tw.tween_method(func(f: float) -> void:
		_f = f
		_fall = clampf(f / frames * 2.0, 0.0, 1.0)
		if _sheet != null:
			_sheet.set_motion_frame("death", f)
			_apply_sheet_pose(_pose(), _hover * (1.0 - _fall))
		else:
			_apply_pose(_pose())
		var visual := _visual()
		var death_p := clampf(f / frames, 0.0, 1.0)
		var fade := smoothstep(0.86, 1.0, death_p)
		visual.modulate = Color(1.0 + (1.0 - death_p) * 0.6, 1.0, 1.0, 1.0 - fade), 0.0, frames, frames / FPS)
	tw.parallel().tween_property(_shadow, "modulate:a", 0.0, frames / FPS)
	tw.tween_callback(queue_free)
	_dead = true


## 固有技の効果音（data/golem_sfx.json）。別テイクがあれば1つ選ぶ。_loop は seconds の間だけ繰り返す
func _load_sfx() -> void:
	for r: Dictionary in Game.golem_sfx.get(gid, []):
		for mid: String in r["motions"]:
			(_sfx_m.get_or_add(mid, []) as Array).append(r["sfx"])
		for eid: String in r["effects"]:
			(_sfx_e.get_or_add(eid, []) as Array).append(r["sfx"])


func _sound(names: Array, seconds: float) -> void:
	var n: String = names[randi() % names.size()]
	if n.ends_with("_loop"):
		Sfx.play_loop(n, seconds, 0.4)
	else:
		Sfx.play_throttled(n, 0.25, randf_range(0.97, 1.03), 0.45)


func _attack_sound() -> String:
	match role:
		"メイジ":
			return "attack_magic"
		"ヒーラー":
			return "attack_heal"
		"遠距離":
			return "attack_arrow_0%d" % randi_range(1, 3)
		"戦士", "アサシン", "速攻":
			return "attack_slash_0%d" % randi_range(1, 3)
		"タンク", "ボス":
			return "attack_bash_0%d" % randi_range(1, 3)
	return "attack_punch_0%d" % randi_range(1, 3)


## 演出の基準点（BattleFx が使う。ユニット層のローカル座標）
func anchor_point(anchor: String) -> Vector2:
	match anchor:
		"self":
			return position + Vector2(0, -_h * 0.5 - _hover)
		"weapon":
			return position + Vector2(dir * _h * 0.42, -_h * 0.55 - _hover)
		"target":
			return target_px + Vector2(0, -_h * 0.45)
		"ground_target":
			return target_px
		"sky_above_target":
			return target_px + Vector2(0, -_h * 2.0)
		"projectile":
			return position + Vector2(dir * _h * 0.4, -_h * 0.6 - _hover)
	return position + Vector2(0, -_h * 0.5 - _hover)


func height() -> float:
	return _h
