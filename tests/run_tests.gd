extends SceneTree
## マスター検証・受け入れテスト（SPECIFICATION 11章・DESIGN 9章）。実行:
##   godot --headless --path . -s res://tests/run_tests.gd

var _failures: int = 0
var _count: int = 0
var repo: MasterRepository


func _initialize() -> void:
	repo = MasterRepository.load_default()
	var tests: Array[String] = [
		"test_master_loads", "test_master_counts", "test_all_ores_minable",
		"test_gacha_rates", "test_golem_acquisition", "test_fusion_acyclic", "test_game_clock",
		"test_rules_mining", "test_rules_stamina", "test_special_pickaxe", "test_mole_limits", "test_atomic_spend", "test_rest_stage",
		"test_battle_aoe_event", "test_battle_hit_fx_target", "test_battle_fx_classification", "test_fx_classification_snapshot", "test_golem_sfx",
		"test_crossfade_keeps_unit_sprites_opaque",
	]
	for t in tests:
		var before: int = _failures
		call(t)
		print(("  ok   " if _failures == before else "  FAIL ") + t)
	print("%d checks, %d failures" % [_count, _failures])
	quit(1 if _failures > 0 else 0)


func check(cond: bool, msg: String) -> void:
	_count += 1
	if not cond:
		_failures += 1
		printerr("    ✗ " + msg)


func test_master_loads() -> void:
	var scanner: RefCounted = preload("res://tests/sheet_quality_scan.gd").new()
	var sheet_scan: Dictionary = scanner.call("scan_asset_sheets")
	for e: String in sheet_scan["errors"]:
		repo.errors.append(e)
	print("sheet QA: %d sheets, %d structural errors, %d sampled warnings" % [sheet_scan["scanned"], (sheet_scan["errors"] as Array).size(), (sheet_scan["warnings"] as Array).size()])
	for warning: String in (sheet_scan["warnings"] as Array).slice(0, 8):
		print("sheet QA warning: " + warning)
	for e in repo.errors:
		check(false, e)
	check(repo.errors.is_empty(), "マスター検証・シート構造エラーなし")


func test_master_counts() -> void:
	check(repo.ores.size() == 30, "鉱石30種")
	check(repo.mines.size() == 20, "採掘所20カ所")
	check(repo.pickaxes.size() == 12, "ツルハシ10等級＋特殊2種")
	check(repo.golems.size() == 50, "ゴーレム50種")
	check(repo.enemies.size() == 30, "敵30種")
	check(repo.stages.size() == 10, "戦闘ステージ10種")
	check(repo.fusion.size() == 20, "合成レシピ20種")


func test_all_ores_minable() -> void:
	var minable: Dictionary = {}
	for m: Dictionary in repo.mines.values():
		for oid: String in m["ore_ids"]:
			minable[oid] = true
	for oid: String in repo.ores:
		check(minable.has(oid), "鉱石 %s の採掘所が存在" % oid)


func test_gacha_rates() -> void:
	var total := 0.0
	for w: float in repo.gacha["rarity_weights"].values():
		total += w
	check(is_equal_approx(total, 1.0), "ガチャ確率合計100%")
	check(repo.gacha["pool"].size() == 30, "ガチャ排出30種")
	for gid: String in repo.gacha["pool"]:
		check(repo.gacha["rarity_weights"].has(repo.golems[gid]["rarity"]), "%s のレアリティが排出対象" % gid)


func test_golem_acquisition() -> void:
	var fusion_outputs: Dictionary = {}
	for r: Dictionary in repo.fusion:
		fusion_outputs[r["output"]] = true
	for g: Dictionary in repo.golems.values():
		var ok: bool = repo.gacha["pool"].has(g["id"]) if g["acquisition"] == "gacha" else fusion_outputs.has(g["id"])
		check(ok, "ゴーレム %s に取得経路" % g["id"])


func test_fusion_acyclic() -> void:
	# ガチャ排出種から合成で全合成限定種に到達できること（循環があれば到達不能）。
	var have: Dictionary = {}
	for gid: String in repo.gacha["pool"]:
		have[gid] = true
	var changed := true
	while changed:
		changed = false
		for r: Dictionary in repo.fusion:
			if not have.has(r["output"]) and have.has(r["input_a"]) and have.has(r["input_b"]):
				have[r["output"]] = true
				changed = true
	check(have.size() == 50, "全50種に合成で到達可能（到達 %d）" % have.size())


func test_game_clock() -> void:
	var c := GameClock.new()
	check(c.advance(0.05) == 0, "0.05秒では tick なし")
	check(c.advance(0.06) == 1, "累積0.11秒で1 tick")
	check(c.advance(1.0) == 10, "1秒で10 tick")
	check(c.advance(1000.0) == GameClock.MAX_TICKS_PER_ADVANCE, "長時間停止は上限で打ち切り")


func test_rules_mining() -> void:
	var stone: Dictionary = repo.ores["O01"]
	check(is_equal_approx(Rules.ore_probability(0.05, 1000, 0.0), 1.0), "Lv1000 は対応鉱石100%")
	check(not Rules.can_mine(repo.pickaxes["P01"], repo.ores["O04"]), "木のツルハシで銅鉱石は掘れない")
	check(Rules.can_mine(repo.pickaxes["P02"], repo.ores["O04"]), "銅のツルハシで銅鉱石は掘れる")
	check(Rules.can_mine(repo.pickaxes["P01"], stone), "木のツルハシで石ころは掘れる")


func test_rules_stamina() -> void:
	check(is_equal_approx(Rules.min_speed_minutes(1, 0), 10.0), "転生0・Lv1で10分")
	check(is_equal_approx(Rules.min_speed_minutes(1000, 0), 720.0), "転生0・Lv1000で12時間")
	check(is_equal_approx(Rules.min_speed_minutes(1000, 100), 2880.0), "転生100・Lv1000で48時間")
	check(Rules.fatigue_multiplier(0.2) == 0.25, "体力20%ちょうどで最低速度")


func test_special_pickaxe() -> void:
	var sp: Dictionary = repo.pickaxes["SP01"]
	check(Rules.can_mine(sp, repo.ores["O01"]), "修行のツルハシは石ころを掘れる")
	check(not Rules.can_mine(sp, repo.ores["O02"]), "修行のツルハシは砂岩を掘れない")
	check(float(sp["exp_multiplier"]) == 2.0, "修行のツルハシは経験値2倍")
	check(float(repo.pickaxes["SP02"]["speed_multiplier"]) == 2.0, "疾風のツルハシは速度2倍")


func test_mole_limits() -> void:
	var rng := RandomNumberGenerator.new()
	var eco := Economy.new(repo, rng)
	var s := GameState.new_game(repo)
	s.gold = 999999999
	check(eco.buy_mole(s) != "", "Lv.100 未満では2体目を迎えられない")
	s.moles[0]["level"] = 100
	check(eco.buy_mole(s) == "", "Lv.100 で2体目を迎えられる")
	s.moles[0]["level"] = 1000
	s.moles[0]["rebirth"] = 50
	while eco.buy_mole(s) == "":
		pass
	check(s.moles.size() == 8, "最大8体")
	check(s.digging_count() == 4, "同時採掘は4体まで")
	check(eco.set_digging(s, 7, true) != "", "5体目は穴に入れない")
	s.moles[0]["rebirth"] = 100
	check(eco.rebirth(s, 0) != "", "転生101回目は不可")


func test_atomic_spend() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var s := GameState.new_game(repo)
	var b := BattleSystem.new(repo, rng)
	b.start_round(s)
	s.lineup = ["G01", "G02"]
	s.ores["O01"] = 6
	s.ores["O02"] = 2
	b.step(s, 0.1)
	check(s.ore("O01") >= 0 and s.ore("O02") >= 0, "同時生成で鉱石が負にならない")
	check(b.count("g") == 1, "資源不足の種類は生成しない")
	var eco := Economy.new(repo, rng)
	s.gold = 500
	check(eco.gacha(s, 1).is_empty() and s.gold == 500, "G不足のガチャは何も消費しない")


func test_battle_aoe_event() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var b := BattleSystem.new(repo, rng)
	b.units = [
		{"uid": 1, "side": "g", "id": "G03", "role": "メイジ", "hp": 100.0, "max": 100.0, "atk": 20.0, "speed": 0.0, "range": 100.0, "interval": 1.0, "timer": 0.0, "x": 500.0, "boss": false, "hit_t": -9.0},
		{"uid": 2, "side": "e", "id": "E01", "role": "小型", "hp": 100.0, "max": 100.0, "atk": 5.0, "speed": 0.0, "range": 10.0, "interval": 1.0, "timer": 1.0, "x": 490.0, "boss": false, "hit_t": -9.0},
		{"uid": 3, "side": "e", "id": "E01", "role": "小型", "hp": 100.0, "max": 100.0, "atk": 5.0, "speed": 0.0, "range": 10.0, "interval": 1.0, "timer": 1.0, "x": 460.0, "boss": false, "hit_t": -9.0},
	]
	b._tick_units(0.1)
	var has_aoe := false
	for e: Dictionary in b.events:
		if e["type"] == "aoe" and is_equal_approx(float(e["x"]), 490.0):
			has_aoe = true
	check(has_aoe, "範囲攻撃はUI演出用のaoeイベントを出す")
	check(float(b.units[1]["hp"]) == 80.0 and float(b.units[2]["hp"]) == 80.0, "範囲内の両方にダメージ")


func test_battle_hit_fx_target() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var b := BattleSystem.new(repo, rng)
	b.units = [
		{"uid": 1, "side": "g", "id": "G02", "role": "戦士", "hp": 100.0, "max": 100.0, "atk": 20.0, "speed": 0.0, "range": 30.0, "interval": 1.0, "timer": 0.0, "x": 500.0, "boss": false, "hit_t": -9.0},
		{"uid": 2, "side": "e", "id": "E01", "role": "小型", "hp": 100.0, "max": 100.0, "atk": 5.0, "speed": 0.0, "range": 10.0, "interval": 1.0, "timer": 1.0, "x": 490.0, "boss": false, "hit_t": -9.0},
	]
	b._tick_units(0.1)
	var attacker: Dictionary = b.units[0]
	check(is_equal_approx(float(attacker.get("hit_x", -1.0)), 490.0), "命中位置は実際の対象座標として記録される")
	check(String(attacker.get("hit_target_kind", "")) == "unit" and int(attacker.get("hit_target_uid", 0)) == 2, "命中対象の種別とuidが記録される")
	b.units[1]["hp"] = 1.0
	attacker["timer"] = 0.0
	b._tick_units(0.1)
	check(b.units.size() == 1, "倒された対象は戦線から消える")
	check(is_equal_approx(float(attacker.get("hit_x", -1.0)), 490.0), "対象消滅後も実命中座標を保持し、拠点前面へ飛ばない")

	b.units = [
		{"uid": 3, "side": "g", "id": "G02", "role": "戦士", "hp": 100.0, "max": 100.0, "atk": 20.0, "speed": 0.0, "range": 30.0, "interval": 1.0, "timer": 0.0, "x": 100.0, "boss": false, "hit_t": -9.0},
	]
	b.enemy_hp = 100.0
	b.enemy_max = 100.0
	b._tick_units(0.1)
	var base_attacker: Dictionary = b.units[0]
	check(is_equal_approx(float(base_attacker.get("hit_x", -1.0)), BattleSystem.ENEMY_FRONT), "拠点攻撃時だけ命中位置が拠点になる")
	check(String(base_attacker.get("hit_target_kind", "")) == "base" and is_equal_approx(b.enemy_hp, 80.0), "拠点攻撃の種別とダメージが記録される")

	var fx := BattleFx.new()
	var sprite_a := Sprite2D.new()
	var sprite_b := Sprite2D.new()
	fx.set("_a", sprite_a)
	fx.set("_b", sprite_b)
	fx.set("_count", 4)
	sprite_a.hframes = 2
	sprite_a.vframes = 2
	sprite_b.hframes = 2
	sprite_b.vframes = 2
	fx.dur = 1.0
	fx.kind = "slash"
	fx.from_p = Vector2(100.0, 0.0)
	fx.to_p = Vector2(300.0, 0.0)
	fx.anchor = "target"
	fx.call("_play_sheet")
	check(is_equal_approx(sprite_a.position.x, 300.0), "target指定のslashシートは対象位置に出る")
	fx.anchor = "weapon"
	fx.call("_play_sheet")
	check(is_equal_approx(sprite_a.position.x, 100.0), "weapon指定のslashシートは武器位置に残る")
	sprite_a.free()
	sprite_b.free()
	fx.free()


func test_battle_fx_classification() -> void:
	## 語の一部分に別語が含まれるだけでは移動系エフェクトへ分類しない。
	## narrow→arrow、uppercut→cut、rainbow→rain を防ぎ、地面の着弾痕は空から落とさない。
	var enemy_designs: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemy_designs.json"))
	var golem_designs: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/golem_designs.json"))
	var find_effect := func(designs: Array, unit_id: String, effect_id: String) -> Dictionary:
		for unit: Dictionary in designs:
			if unit["id"] != unit_id:
				continue
			for effect: Dictionary in unit.get("effects", []):
				if effect["id"] == effect_id:
					return effect
		return {}
	var void_breath: Dictionary = find_effect.call(enemy_designs, "E27", "void_breath")
	var prism_beam: Dictionary = find_effect.call(golem_designs, "G35", "prism_beam")
	var heat_charge: Dictionary = find_effect.call(golem_designs, "G02", "uppercut_heat_charge")
	var genesis_charge: Dictionary = find_effect.call(golem_designs, "G20", "genesis_breath_charge")
	var rain_impacts: Dictionary = find_effect.call(golem_designs, "G19", "fire_rain_impacts")
	var meteor_crater: Dictionary = find_effect.call(golem_designs, "G41", "meteor_impact_crater")
	var prism_hit: Dictionary = find_effect.call(golem_designs, "G35", "prism_beam_hit")
	var sun_disk: Dictionary = find_effect.call(golem_designs, "G27", "sun_disk_backdrop")
	var arrow_hit: Dictionary = find_effect.call(enemy_designs, "E05", "arrow_hit")
	var sweep_explosions: Dictionary = find_effect.call(golem_designs, "G50", "beam_sweep_explosions")
	check(not void_breath.is_empty() and FxClassification.classify(void_breath, "breath") == "beam", "void_breath は narrow の埋め込み arrow で飛び道具化しない")
	check(not prism_beam.is_empty() and FxClassification.classify(prism_beam, "beam") == "beam", "prism_beam は beam")
	check(is_equal_approx(float(prism_beam.get("scale_y_mult", 1.0)), 0.78) and is_equal_approx(float(void_breath.get("scale_y_mult", 1.0)), 1.1), "prism/void beam は縦方向補正を持つ")
	check(not heat_charge.is_empty() and FxClassification.classify(heat_charge, "melee") == "aura", "uppercut の埋め込み cut で斬撃化しない")
	check(not genesis_charge.is_empty() and FxClassification.classify(genesis_charge, "breath") != "fall", "rainbow の埋め込み rain で落下化しない")
	check(not rain_impacts.is_empty() and FxClassification.classify(rain_impacts, "aoe") == "burst", "rain の地面着弾痕は落下ではなく着弾扱い")
	check(not meteor_crater.is_empty() and FxClassification.classify(meteor_crater, "aoe") != "fall", "meteor impact crater は落下ではなく地面の着弾扱い")
	check(not prism_hit.is_empty() and FxClassification.classify(prism_hit, "beam") == "burst", "beam_hit は着弾バーストで光束を伸ばさない")
	check(not sun_disk.is_empty() and FxClassification.classify(sun_disk, "beam") == "aura", "装飾の rays だけでは背景円盤を beam 化しない")
	check(not arrow_hit.is_empty() and FxClassification.classify(arrow_hit, "projectile") == "burst", "arrow_hit は着弾バーストで飛翔体へ戻さない")
	check(not sweep_explosions.is_empty() and FxClassification.classify(sweep_explosions, "beam") == "burst", "beam sweep の地面爆発は術者へ戻さず着弾扱い")
	var crystal_charge: Dictionary = find_effect.call(golem_designs, "G09", "crystal_orb_charge")
	var spawn_column: Dictionary = find_effect.call(golem_designs, "G50", "spawn_descend_column")
	check(FxClassification.effective_kind(crystal_charge, "projectile") == "aura" and is_equal_approx(float(crystal_charge.get("scale_mult", 1.0)), 1.8) and int(crystal_charge.get("frames", 0)) >= 32, "G09 charge は明示 aura・拡大倍率・持続時間を持つ")
	check(FxClassification.effective_kind(spawn_column, "beam") == "aura" and is_equal_approx(float(spawn_column.get("scale_mult", 1.0)), 1.35) and float(spawn_column.get("scale_x_mult", 1.0)) > 1.0, "G50 spawn column は明示 aura と太さ補正を持つ")
	var clock_face: Dictionary = find_effect.call(golem_designs, "G44", "giant_clock_face")
	check(is_equal_approx(float(clock_face.get("scale_mult", 1.0)), 1.25) and is_equal_approx(float(clock_face.get("elevate_px", 0.0)), 35.0), "G44 clock はUIを覆わない拡大率・高さを持つ")


func test_fx_classification_snapshot() -> void:
	## 全FXの実行時kindを固定する。語句推測の変更で大量にkindが動いた場合は、
	## tests/fx_classification_snapshot.json の差分としてレビューできるようにする。
	var snapshot: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://tests/fx_classification_snapshot.json"))
	check(snapshot is Dictionary and (snapshot as Dictionary).has("effects"), "FX分類スナップショットを読める")
	if not snapshot is Dictionary:
		return
	var find_unit := func(designs: Array, unit_id: String) -> Dictionary:
		for unit: Dictionary in designs:
			if unit["id"] == unit_id:
				return unit
		return {}
	var golem_designs: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/golem_designs.json"))
	var enemy_designs: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemy_designs.json"))
	var mismatches: Array[String] = []
	for key: String in (snapshot as Dictionary)["effects"]:
		var parts := key.split(":", false, 1)
		if parts.size() != 2:
			mismatches.append(key + "=invalid-key")
			continue
		var unit: Dictionary = find_unit.call(golem_designs if String(parts[0]).begins_with("G") else enemy_designs, parts[0])
		var effect: Dictionary = {}
		for e: Dictionary in unit.get("effects", []):
			if String(e.get("id", "")) == parts[1]:
				effect = e
				break
		if effect.is_empty():
			mismatches.append(key + "=missing")
			continue
		var attack_type := String(unit.get("attack", {}).get("type", "melee"))
		var actual := FxClassification.effective_kind(effect, attack_type)
		if actual != String((snapshot as Dictionary)["effects"][key]):
			mismatches.append("%s:%s→%s" % [key, String((snapshot as Dictionary)["effects"][key]), actual])
	check(mismatches.is_empty(), "FX分類スナップショット一致（不一致: %s）" % ", ".join(mismatches.slice(0, 8)))

func test_rest_stage() -> void:
	## SPEC 4.5・13章：休憩所では敵が出ず、差し入れは到着時に1回だけ最も体力割合の低い休憩個体を回復し、
	## 満タンを超えない。対象がいなければ新規生成しない。鉱石不足でも自然回復は続く。
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var s := GameState.new_game(repo)
	var uid := s.add_pickaxe("P01")
	s.add_mole(repo, uid)            # 2体目（穴にいる）
	s.moles[1]["digging"] = false    # 2体目を休ませる
	var hmax := Rules.stamina_max(1, 0)
	s.moles[1]["stamina"] = hmax * 0.5
	s.ores["O01"] = 100
	var rest := RestSystem.new(repo)
	var mining := MiningSystem.new(repo, rng)
	check(RestSystem.pick_target(s) == 1, "差し入れ対象は休憩中のモグラ")
	var teas := 0
	var spawns := 0
	for i in 600:  # 60秒
		mining.step(s, 0.1)
		rest.step(s, 0.1)
		for e: Dictionary in rest.events:
			if e["type"] == "tea" and int(e["mole"]) == 1:
				teas += 1
			if e["type"] == "spawn":
				spawns += 1
		rest.events.clear()
	check(spawns >= 1, "編成のゴーレムが差し入れに出る")
	check(teas >= 1, "到着時に差し入れで回復する")
	check(float(s.moles[1]["stamina"]) <= hmax + 0.0001, "満タンを超えない")
	check(float(s.moles[1]["stamina"]) > hmax * 0.5 + hmax * 0.05 * teas * 0.99 - 0.001, "差し入れ1回につき最大体力の5%%回復（＋自然回復）")
	check(s.ore("O01") < 100, "通常の鉱石費用を使う")
	# 全員満タンなら生成しない
	s.moles[1]["stamina"] = hmax
	rest.reset({})
	for i in 100:
		rest.step(s, 0.1)
	check(rest.units.is_empty(), "全員満タンなら差し入れを生成しない")
	# 休憩中がいなければ対象なし
	s.moles[1]["digging"] = true
	check(RestSystem.pick_target(s) == -1, "休憩中がいなければ対象なし")
	# 鉱石不足でも自然回復は続く
	s.moles[1]["digging"] = false
	s.moles[1]["stamina"] = hmax * 0.3
	s.ores["O01"] = 0
	for i in 100:
		mining.step(s, 0.1)
		rest.step(s, 0.1)
	check(float(s.moles[1]["stamina"]) > hmax * 0.3, "鉱石不足でも自然回復する")


func test_crossfade_keeps_unit_sprites_opaque() -> void:
	var sprite := UnitSheetSprite.create("E01", 84.0)
	check(sprite != null, "E01の統合シートを再生できる")
	if sprite != null:
		for f in [0.0, 1.5, 3.0, 4.5, 6.0]:
			sprite.set_motion_frame("walk", f)
			var back := sprite.get_child(0) as Sprite2D
			var front := sprite.get_child(1) as Sprite2D
			check(back != null and front != null, "補間用の2枚がある")
			if back == null or front == null:
				continue
			check(is_equal_approx(back.modulate.a, 1.0), "walk %.1f では前フレームが不透明" % f)
			check(front.modulate.a >= -0.001 and front.modulate.a <= 1.001, "walk %.1f では次フレームalphaが範囲内" % f)
		for child: Node in sprite.get_children():
			child.free()
		sprite.free()
	var mole := MoleActionSprite.create(0, "idle", 84.0)
	check(mole != null, "モグラ待機シートを再生できる")
	if mole != null:
		mole.set("_t", 0.125)
		mole.call("_process", 0.0)
		var mole_back := mole.get_child(0) as Sprite2D
		check(mole_back != null and is_equal_approx(mole_back.modulate.a, 1.0), "モグラ補間でも前フレームが不透明")
		for child: Node in mole.get_children():
			child.free()
		mole.free()


func test_golem_sfx() -> void:
	## 固有技の効果音（data/golem_sfx.json）：音のファイルがあり、バイブルのモーション・演出に結び付いている
	var sfx: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/golem_sfx.json"))
	check(sfx is Dictionary and (sfx as Dictionary).size() > 0, "golem_sfx.json を読める")
	if not sfx is Dictionary:
		return
	var designs: Dictionary = {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://data/golem_designs.json")):
		designs[d["id"]] = d
	for gid: String in sfx:
		var ms: Array = designs[gid]["motions"].map(func(m: Dictionary) -> String: return m["id"])
		var es: Array = designs[gid]["effects"].map(func(e: Dictionary) -> String: return e["id"])
		for r: Dictionary in sfx[gid]:
			check(ResourceLoader.exists("res://assets/audio/sfx/%s.ogg" % r["sfx"]) or ResourceLoader.exists("res://assets/audio/sfx/%s.wav" % r["sfx"]), "%s の音がある" % r["sfx"])
			check(r["motions"].size() + r["effects"].size() > 0, "%s が鳴る場面がある" % r["sfx"])
			for mid: String in r["motions"]:
				check(ms.has(mid), "%s のモーション %s がバイブルにある" % [r["sfx"], mid])
			for eid: String in r["effects"]:
				check(es.has(eid), "%s の演出 %s がバイブルにある" % [r["sfx"], eid])
