class_name Rules
extends RefCounted
## 仕様書の計算式（SPECIFICATION 4.3 / 4.4 / 6.1 / 9章）。すべて副作用なし。

const MAX_LEVEL := 1000
const MAX_REBIRTH := 100
const DIG_SPOTS := 4
const MAX_MOLES := 8
const GOLEM_MAX_LEVEL := 100
const LINEUP_MAX := 10
const UNIT_CAP := 50
const BASE_SPEED := 0.4   ## 転生0・Lv.1・素手相当の採掘速度（回/秒）。2026-12-09 に 0.2→0.4（sim_player で調整）


## 最低速度到達時間 T（分）
static func min_speed_minutes(level: int, rebirth: int) -> float:
	return (10.0 + 710.0 * float(level - 1) / 999.0) * (1.0 + 0.03 * rebirth)


## 最大体力（採掘1分で1消費する単位）
static func stamina_max(level: int, rebirth: int) -> float:
	return min_speed_minutes(level, rebirth) / 0.8


static func fatigue_multiplier(ratio: float) -> float:
	if ratio >= 0.8:
		return 1.0
	if ratio >= 0.6:
		return 0.9
	if ratio >= 0.4:
		return 0.75
	if ratio > 0.2:
		return 0.5
	return 0.25


static func fatigue_label(ratio: float) -> String:
	if ratio >= 0.8:
		return "元気"
	if ratio >= 0.6:
		return "少し疲れ"
	if ratio >= 0.4:
		return "疲れ"
	if ratio > 0.2:
		return "へとへと"
	return "限界"


## 採掘速度（回/秒、疲労補正前）
static func mining_speed(level: int, rebirth: int, pick_speed: float, upgrade: int) -> float:
	var base := BASE_SPEED + 0.01 * rebirth + (level - 1) * 0.0005 * (1.0 + 0.02 * rebirth)
	return base * pick_speed * (1.0 + 0.05 * upgrade)


## 対応鉱石の1周期あたり取得確率
static func ore_probability(base_p: float, level: int, pick_bonus: float) -> float:
	return minf(1.0, base_p + (1.0 - base_p) * float(level - 1) / 999.0 + pick_bonus)


## 次のレベルに必要な経験値。2026-12-09 に 10+2×Lv → 5+⌊Lv/4⌋（Lv.100 まで約40分、sim_player で調整）
static func xp_to_next(level: int) -> int:
	return 5 + int(level / 4.0)


## ツルハシで掘れるか（特殊ツルハシの対応鉱石指定は等級判定より優先）
static func can_mine(pickaxe: Dictionary, ore: Dictionary) -> bool:
	if pickaxe.get("ore_whitelist") != null:
		return (pickaxe["ore_whitelist"] as Array).has(ore["id"])
	return int(ore["required_tier"]) <= int(pickaxe["tier"])


static func golem_stat(base: int, level: int) -> float:
	return base * (1.0 + 0.05 * (level - 1))


static func golem_level_cost(level: int) -> int:
	return ceili(level / 5.0)


static func rebirth_gold(next_rebirth: int) -> int:
	return 1000 * next_rebirth * next_rebirth


## 次の転生回数 r に必要な転生石 {R01: r, ...}
static func rebirth_materials(next_rebirth: int) -> Dictionary:
	var out := {}
	for i in range(1, ceili(next_rebirth / 10.0) + 1):
		out["R%02d" % i] = next_rebirth
	return out


static func upgrade_gold(tier: int, next_upgrade: int) -> int:
	return 100 * tier * next_upgrade


static func upgrade_shard(tier: int) -> String:
	return "F01" if tier <= 4 else "F%02d" % (tier - 1)
