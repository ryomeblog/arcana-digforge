class_name UnitSprite
extends Node2D
## 戦場の1体。現状は立ち絵＋手続きの仮モーション（歩行の上下動と体の傾き、攻撃の溜めと踏み込み、
## 被弾の白フラッシュとのけぞり、撃破の白飛び→沈み込み→消滅）。
## カットアウトのスプライトシート（idle/walk/attack/hurt/death）が揃ったら AnimatedSprite2D に置き換える。

var target_x := 0.0
var sprite: Sprite2D
var shadow: Polygon2D
var hp_root: Node2D
var hp_fill: Polygon2D
var is_golem := true
var _h := 84.0
var _hp := -1.0
var _hit_t := -9.0
var _t := 0.0
var _walking := false
var _attack := 0.0      # 1→0 で攻撃モーション
var _hurt := 0.0        # 1→0 で被弾
var _dir := -1.0        # 進行方向（ゴーレムは左）
var _hp_ratio := 1.0
var _hp_show := 0.0
var _bs := 1.0          # 立ち絵の基本倍率
var role := ""


func setup(tex: Texture2D, height: float, golem: bool, _ground_y: float) -> void:
	is_golem = golem
	_dir = -1.0 if golem else 1.0
	_h = height
	_t = randf() * 10.0
	shadow = Polygon2D.new()
	var pts := PackedVector2Array()
	for i in 20:
		var a := TAU * i / 20.0
		pts.append(Vector2(cos(a) * height * 0.38, sin(a) * height * 0.07))
	shadow.polygon = pts
	shadow.color = Color(0, 0, 0, 0.35)
	add_child(shadow)
	sprite = Sprite2D.new()
	sprite.texture = tex
	if tex:
		var s := height / (tex.get_height() * 0.9)  # 立ち絵は上下に約5%の余白
		_bs = s
		sprite.scale = Vector2(s, s)
		sprite.offset = Vector2(0, -tex.get_height() * 0.45)  # 足元（下端の余白ぶん上）を原点に
		sprite.position.y = tex.get_height() * 0.05 * s
	add_child(sprite)
	hp_root = Node2D.new()
	hp_root.position = Vector2(-height * 0.3, -height - 10)
	var track := Polygon2D.new()
	track.polygon = PackedVector2Array([Vector2(0, 0), Vector2(height * 0.6, 0), Vector2(height * 0.6, 5), Vector2(0, 5)])
	track.color = Color(0, 0, 0, 0.8)
	hp_root.add_child(track)
	hp_fill = Polygon2D.new()
	hp_fill.color = Color("#8fe07a") if golem else Color("#ff8a7a")
	hp_root.add_child(hp_fill)
	hp_root.modulate.a = 0.0
	add_child(hp_root)
	# 出現：下からせり上がり＋白から戻る
	sprite.modulate = Color(3, 3, 3, 0)
	var tw := create_tween().set_parallel()
	tw.tween_property(sprite, "modulate", Color.WHITE, 0.35)


func update_from(u: Dictionary) -> void:
	var hp := float(u["hp"])
	if _hp >= 0.0 and hp < _hp - 0.01:
		_hurt = 1.0
		_hp_show = 2.5
		Sfx.play_throttled("unit_hit_0%d" % randi_range(1, 3), 0.06, randf_range(0.92, 1.08), 0.35)
	_hp = hp
	_hp_ratio = clampf(hp / float(u["max"]), 0.0, 1.0)
	var ht := float(u["hit_t"])
	if ht != _hit_t:
		if _hit_t > -9.0 or ht > 0.0:
			_attack = 1.0
			Sfx.play_throttled(_attack_sound(), 0.07, randf_range(0.94, 1.06), 0.4)
		_hit_t = ht


func _process(delta: float) -> void:
	_t += delta
	var dx := target_x - position.x
	_walking = absf(dx) > 0.4
	position.x += dx * (1.0 - exp(-12.0 * delta))
	_attack = maxf(0.0, _attack - delta * 2.2)
	_hurt = maxf(0.0, _hurt - delta * 4.0)
	_hp_show = maxf(0.0, _hp_show - delta)
	# 歩行：2歩で1周期の上下動と左右の傾き
	var bob := 0.0
	var tilt := 0.0
	if _walking and _attack <= 0.0:
		var ph := _t * 7.0
		bob = -absf(sin(ph)) * _h * 0.045
		tilt = sin(ph) * 0.045
	# 待機：呼吸
	var breathe := 1.0 + sin(_t * 2.4) * 0.018
	# 攻撃：前半で後ろへ溜め、後半で前へ踏み込む
	var lunge := 0.0
	var squash := 1.0
	if _attack > 0.0:
		var p := 1.0 - _attack  # 0→1
		if p < 0.35:
			lunge = -p / 0.35 * _h * 0.08
			squash = 1.0 - p * 0.15
			tilt = -p * 0.25 * _dir * -1.0
		elif p < 0.55:
			var q := (p - 0.35) / 0.2
			lunge = lerpf(-_h * 0.08, _h * 0.22, q)
			squash = 1.08
			tilt = q * 0.18 * _dir
		else:
			var q2 := (p - 0.55) / 0.45
			lunge = lerpf(_h * 0.22, 0.0, q2)
			tilt = (1.0 - q2) * 0.18 * _dir
	# 被弾：のけぞりと白フラッシュ
	var knock := -_hurt * _h * 0.06
	sprite.position.x = (lunge + knock) * _dir
	sprite.rotation = tilt - _hurt * 0.12 * _dir
	var base_y := sprite.texture.get_height() * 0.05 * _bs if sprite.texture else 0.0
	sprite.position.y = base_y + bob
	sprite.scale = Vector2(_bs * (2.0 - squash), _bs * squash)
	scale = Vector2(1.0, breathe) if not _walking else Vector2.ONE
	if sprite.modulate.a >= 0.99:
		var f := 1.0 + _hurt * 2.0
		sprite.modulate = Color(f, f, f, 1.0)
	shadow.scale = Vector2(1.0 - bob / _h, 1.0)
	hp_fill.polygon = PackedVector2Array([Vector2(0, 0), Vector2(_h * 0.6 * _hp_ratio, 0), Vector2(_h * 0.6 * _hp_ratio, 5), Vector2(0, 5)])
	hp_root.modulate.a = clampf(_hp_show, 0.0, 1.0) if _hp_ratio < 0.999 else 0.0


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


func die() -> void:
	Sfx.play_throttled("unit_die", 0.1, randf_range(0.9, 1.1), 0.45)
	set_process(false)
	hp_root.visible = false
	var tw := create_tween()
	tw.tween_property(sprite, "modulate", Color(4, 4, 4, 1), 0.06)
	tw.tween_property(sprite, "modulate", Color(1.4, 1.2, 1.0, 0.9), 0.12)
	tw.set_parallel()
	tw.tween_property(sprite, "rotation", 0.5 * -_dir, 0.45).set_ease(Tween.EASE_IN)
	tw.tween_property(sprite, "position:y", sprite.position.y + _h * 0.25, 0.45).set_ease(Tween.EASE_IN)
	tw.tween_property(sprite, "modulate:a", 0.0, 0.45)
	tw.tween_property(shadow, "modulate:a", 0.0, 0.45)
	tw.chain().tween_callback(queue_free)
	_puff()


func _puff() -> void:
	## 撃破の土煙（共通エフェクト fx_* の生成後に差し替え）
	for i in 7:
		var p := Polygon2D.new()
		var pts := PackedVector2Array()
		var r := randf_range(6.0, 12.0) * _h / 84.0
		for k in 10:
			var a := TAU * k / 10.0
			pts.append(Vector2(cos(a), sin(a)) * r)
		p.polygon = pts
		p.color = Color(0.85, 0.78, 0.65, 0.7)
		p.position = Vector2(randf_range(-_h * 0.3, _h * 0.3), -randf_range(0, _h * 0.3))
		get_parent().add_child(p)
		p.global_position = global_position + p.position
		var tw := p.create_tween().set_parallel()
		tw.tween_property(p, "position", p.position + Vector2(randf_range(-20, 20), -randf_range(10, 30)), 0.6).set_ease(Tween.EASE_OUT)
		tw.tween_property(p, "scale", Vector2(2.0, 2.0), 0.6)
		tw.tween_property(p, "modulate:a", 0.0, 0.6)
		tw.chain().tween_callback(p.queue_free)
