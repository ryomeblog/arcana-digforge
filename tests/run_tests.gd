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
	for e in repo.errors:
		check(false, e)
	check(repo.errors.is_empty(), "マスター検証エラーなし")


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
