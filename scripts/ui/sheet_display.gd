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
