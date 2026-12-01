class_name ArtView
extends Control
## Art の描画を1つ表示する Control。モーション付きのものは毎フレーム再描画する。

var kind := ""          ## golem / mole / enemy / pickaxe / ore / mat / coin / mine / stage / home / enemybase / lodge
var id := ""
var mode := "idle"      ## mole: dig / idle / tea
var index := 0          ## mole: 見た目番号 / stage: ステージ番号
var blade := Color("#a77b4a")
var period := 0.9
var silhouette := false
var animated := true


func setup(k: String, item_id: String, size_px: Vector2, opts: Dictionary = {}) -> ArtView:
	kind = k
	id = item_id
	custom_minimum_size = size_px
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for key: String in opts:
		set(key, opts[key])
	return self


func _process(_d: float) -> void:
	if animated and is_visible_in_tree():
		queue_redraw()


func _draw() -> void:
	var t := Time.get_ticks_msec() / 1000.0 + index * 0.37
	var sz := size
	var v: Dictionary = Game.repo.visuals
	if silhouette:
		modulate = Color(0, 0, 0, 0.55)
	match kind:
		"golem":
			var g: Dictionary = Game.repo.golems[id]
			var c := Art.col(v["ore_colors"][v["golem_ore"][id]])
			var s := minf(sz.x / 52.0, sz.y / 56.0)
			Art.golem(self, Vector2(sz.x / 2, sz.y - 2), s, c, g["role"], t, animated)
		"enemy":
			var e: Dictionary = Game.repo.enemies[id]
			var s2 := minf(sz.x / 50.0, sz.y / 56.0)
			Art.enemy(self, Vector2(sz.x / 2, sz.y - 2), s2, id, e["role"], t, int((int(id.substr(1)) - 1) / 3))
		"mole":
			var looks: Array = v["moles"]
			var s3 := minf(sz.x / 80.0, sz.y / 66.0)
			Art.mole(self, Vector2(sz.x / 2 + 4 * s3, sz.y - 2), s3, looks[index % looks.size()], mode, t, blade, period)
		"pickaxe":
			Art.pickaxe(self, sz / 2, minf(sz.x, sz.y) / 40.0, Art.col(v["pickaxe_colors"][id]), id, t)
		"ore":
			Art.ore(self, sz / 2, minf(sz.x, sz.y) * 0.42, Art.col(v["ore_colors"][id]))
		"mat":
			var gc := Color.GRAY
			if id.begins_with("C"):
				gc = Art.col(v["ore_colors"][v["golem_ore"]["G" + id.substr(1)]])
			Art.material(self, sz / 2, minf(sz.x, sz.y) * 0.45, id, gc)
		"coin":
			Art.coin(self, sz / 2, minf(sz.x, sz.y) * 0.45)
		"mine":
			Art.mine_bg(self, Rect2(Vector2.ZERO, sz), v["mine_themes"][id], int(id.substr(1)), t)
		"stage":
			var th: Array = v["stage_themes"][index] if index >= 0 else v["rest_theme"]
			Art.battle_bg(self, Rect2(Vector2.ZERO, sz), th)
			if index >= 0:
				Art.base_enemy(self, Vector2(sz.x * 0.16, sz.y - 46), sz.y / 260.0, index, t)
			else:
				Art.lodge(self, Vector2(sz.x * 0.5, sz.y - 46), sz.y / 220.0, t)
		"home":
			Art.base_home(self, Vector2(sz.x / 2, sz.y), sz.y / 130.0, t)
		"enemybase":
			Art.base_enemy(self, Vector2(sz.x / 2, sz.y), sz.y / 130.0, index, t)
		"lodge":
			Art.lodge(self, Vector2(sz.x / 2, sz.y), sz.y / 130.0, t)
