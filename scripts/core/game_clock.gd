class_name GameClock
extends RefCounted
## 固定ステップ時計（DESIGN 2章：0.1秒、描画から分離）。
## advance() に実経過秒を渡すと、消化すべき tick 数を返す。

const STEP := 0.1
const MAX_TICKS_PER_ADVANCE := 600  # 長い停止後の暴走防止（暫定：1分ぶん）

var tick: int = 0
var _accum: float = 0.0


func advance(delta: float) -> int:
	_accum += maxf(delta, 0.0)
	var n := int(floor(_accum / STEP))
	if n > MAX_TICKS_PER_ADVANCE:
		n = MAX_TICKS_PER_ADVANCE
		_accum = 0.0
	else:
		_accum -= n * STEP
	tick += n
	return n
