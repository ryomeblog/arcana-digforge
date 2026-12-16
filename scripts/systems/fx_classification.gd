class_name FxClassification
extends RefCounted

## エフェクトID・説明文・anchor・phase から演出種別を決める純粋ロジック。
## UI や Game シングルトンへ依存しないため、ヘッドレステストでも同じ分類を直接検証する。


static func _id_token_match(id_text: String, word: String) -> bool:
	# id は snake_case の意味単位として扱う。uppercut を cut、rainbow を rain と誤読しない。
	for token: String in id_text.split("_", false):
		if token == word or token == word + "s" or token == word + "es":
			return true
		if word == "beam" and token.ends_with("beam"):
			return true  # moonbeam / sunbeam のような複合語。rainbow→rain や uppercut→cut は許さない
	return false


static func _id_has_any(id_text: String, words: Array) -> bool:
	for word: String in words:
		if _id_token_match(id_text, word):
			return true
	return false


static func _description_word_match(description: String, word: String) -> bool:
	# 説明文は英語の単語境界で見る。単純な複数形は許し、spraying→ray / narrow→arrow / circling→circle のような埋め込み語や語幹推測は拾わない。
	if word.contains(" "):
		return description.contains(word)
	var forms := [word, word + "s", word + "es"]
	for form: String in forms:
		var re := RegEx.new()
		if re.compile("(^|[^A-Za-z0-9])" + form + "([^A-Za-z0-9]|$)") == OK and re.search(description) != null:
			return true
	return false


static func classify(e: Dictionary, attack_type: String) -> String:
	var explicit := String(e.get("kind", ""))
	if explicit in ["aura", "beam", "burst", "circle", "dust", "fall", "heal", "projectile", "shock", "slash"]:
		return explicit  # バイブルで明示した演出種別は語句推測より優先する
	var id_text := String(e.get("id", "")).to_lower()
	var description := String(e.get("description_en", "")).to_lower()
	var anchor := String(e.get("anchor", ""))
	var has := func(words: Array) -> bool:
		for w: String in words:
			if _id_token_match(id_text, w) or _description_word_match(description, w):
				return true
		return false
	var has_rain := _id_token_match(id_text, "rain") or _description_word_match(description, "rain")
	var phase := String(e.get("phase", ""))
	var ground_impact := anchor in ["ground_target", "target"] and phase in ["impact", "linger"]
	var falls_from_sky: bool = bool(has.call(["meteor", "falling", "drop from", "star fall", "comet"])) or has_rain
	var traveling_phase := phase in ["main", ""]
	if has.call(["footstep", "step", "puff", "skid", "landing dust"]) and anchor in ["self", ""]:
		return "dust"
	if anchor == "sky_above_target" or (falls_from_sky and not ground_impact):
		return "fall"
	if anchor == "projectile" or (traveling_phase and has.call(["projectile", "orb", "bolt", "fireball", "arrow", "needle", "bullet", "shot", "missile", "throw", "rolling", "boulder"])):
		return "projectile"
	if traveling_phase and _id_has_any(id_text, ["breath", "beam", "ray", "laser", "stream", "torrent", "jet"]):
		return "beam"
	if has.call(["circle", "rune", "sigil", "glyph", "seal"]):
		return "circle"
	if has.call(["heal", "sparkle", "leaf", "petal", "note", "blessing", "restore", "revive"]):
		return "heal"
	var target_hit := anchor in ["target", "ground_target"] and phase in ["impact", "linger"]
	if not target_hit and has.call(["slash", "arc", "claw", "blade", "cut", "rake", "swing", "sweep", "crescent"]):
		return "slash"
	if has.call(["shockwave", "quake", "ring", "wave", "crack", "dust", "stomp", "slam"]):
		return "shock"
	if has.call(["impact", "hit", "burst", "shard", "spark", "explosion", "flash"]) or String(e.get("phase", "")) == "impact":
		return "burst"
	if has.call(["aura", "shield", "barrier", "glow", "chain", "link"]):
		return "aura"
	return "burst" if attack_type == "melee" else "aura"


static func effective_kind(e: Dictionary, attack_type: String) -> String:
	## 実行時・表示正規化で使う種別。攻撃に同期しない演出は、推測で移動系になった場合だけ
	## 目標へ飛ばさないよう静止系へ落とす。明示 kind は作者意図なので置き換えない。
	var result := classify(e, attack_type)
	if String(e.get("kind", "")) != "":
		return result
	var sync := String(e.get("sync", ""))
	var on_attack := sync.begins_with("attack") or sync.begins_with("heal") or sync.begins_with("buff")
	if not on_attack and result in ["projectile", "beam", "fall", "slash"]:
		return "aura" if result != "slash" else "burst"
	return result
