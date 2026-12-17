extends RefCounted
## スプライトシートJSONの display メタデータから表示補正を読む。


static func scale_factor(meta: Dictionary) -> float:
	var display: Variant = meta.get("display", {})
	if not display is Dictionary:
		return 1.0
	return clampf(float((display as Dictionary).get("scale", 1.0)), 0.2, 3.0)


static func alpha_factor(meta: Dictionary) -> float:
	var display: Variant = meta.get("display", {})
	if not display is Dictionary:
		return 1.0
	return clampf(float((display as Dictionary).get("alpha_scale", 1.0)), 0.2, 1.5)


static func beam_width_factor(meta: Dictionary) -> float:
	var display: Variant = meta.get("display", {})
	if not display is Dictionary:
		return 0.55
	return clampf(float((display as Dictionary).get("beam_width_ratio", 0.55)), 0.25, 1.0)

static func beam_center_factor(meta: Dictionary) -> float:
	var display: Variant = meta.get("display", {})
	if not display is Dictionary:
		return 0.5
	return clampf(float((display as Dictionary).get("beam_center_ratio", 0.5)), 0.0, 1.0)

