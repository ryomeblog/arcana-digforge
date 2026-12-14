extends RefCounted


func collect_sheet_pngs(path: String, out: Array[String]) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	dir.list_dir_begin()
	var name := dir.get_next()
	while name != "":
		var child := path.path_join(name)
		if dir.current_is_dir():
			if not name.begins_with("."):
				collect_sheet_pngs(child, out)
		elif name.ends_with("_sheet.png"):
			out.append(child)
		name = dir.get_next()
	dir.list_dir_end()


func sheet_kind(stem: String, config: Dictionary) -> String:
	var lower := stem.to_lower()
	for entry: Dictionary in config.get("kinds", []):
		for pattern: String in entry.get("patterns", []):
			if lower.contains(pattern):
				return String(entry.get("name", "default"))
	return "default"


func sheet_category(path: String) -> String:
	var rel := path.replace("res://assets/images/", "")
	if rel.begins_with("fx/enemies/"):
		return "fx_enemy"
	if rel.begins_with("fx/golems/"):
		return "fx_golem"
	if rel.begins_with("fx/"):
		return "fx_common"
	if rel.begins_with("golems/"):
		return "unit_golem"
	if rel.begins_with("moles/"):
		return "unit_mole"
	if rel.begins_with("bases/"):
		return "base_sheet"
	return "unit_enemy"


func quality_thresholds(category: String, kind: String, sheet_path: String, config: Dictionary) -> Dictionary:
	var base := {
		"min_max_occupancy": 0.018,
		"min_mean_alpha": 115.0,
		"min_mean_frame_delta": 0.005,
	}
	var categories: Dictionary = config.get("categories", {})
	if categories.has(category):
		for key: String in (categories[category] as Dictionary).keys():
			base[key] = (categories[category] as Dictionary)[key]
	for entry: Dictionary in config.get("kinds", []):
		if String(entry.get("name", "")) == kind:
			for key: String in (entry.get("rules", {}) as Dictionary).keys():
				base[key] = (entry.get("rules", {}) as Dictionary)[key]
	var rel := sheet_path.replace("res://assets/images/", "")
	var key_rules: Dictionary = config.get("key_rules", {})
	if key_rules.has(rel):
		for key: String in (key_rules[rel] as Dictionary).keys():
			base[key] = (key_rules[rel] as Dictionary)[key]
	var exceptions: Dictionary = config.get("exceptions", {})
	if exceptions.has(rel):
		for key: String in ((exceptions[rel] as Dictionary).get("rules", {}) as Dictionary).keys():
			base[key] = ((exceptions[rel] as Dictionary).get("rules", {}) as Dictionary)[key]
	return base


func sample_frame(img: Image, x0: int, y0: int, cell_w: int, cell_h: int) -> Dictionary:
	var stride := 16
	var samples: Array[Color] = []
	var total := 0
	var visible := 0
	var alpha_sum := 0.0
	var weight_sum := 0.0
	var rgb := Vector3.ZERO
	var min_x := cell_w
	var max_x := -1
	var min_y := cell_h
	var max_y := -1
	var centroid := Vector2.ZERO
	for yy in range(y0 + stride / 2, y0 + cell_h, stride):
		for xx in range(x0 + stride / 2, x0 + cell_w, stride):
			var color := img.get_pixel(xx, yy)
			samples.append(color)
			total += 1
			if color.a * 255.0 > 30.0:
				visible += 1
				alpha_sum += color.a * 255.0
				min_x = mini(min_x, xx - x0)
				max_x = maxi(max_x, xx - x0)
				min_y = mini(min_y, yy - y0)
				max_y = maxi(max_y, yy - y0)
				centroid += Vector2(float(xx - x0) / cell_w, float(yy - y0) / cell_h)
			weight_sum += color.a
			rgb += Vector3(color.r, color.g, color.b) * color.a
	return {
		"occupancy": float(visible) / max(1.0, float(total)),
		"mean_alpha": alpha_sum / max(1.0, float(visible)),
		"mean_rgb": rgb / max(0.0001, weight_sum),
		"bbox_height": float(maxi(0, max_y - min_y + stride)) / max(1.0, float(cell_h)),
		"centroid": centroid / max(1.0, float(visible)),
		"samples": samples,
	}


func sampled_frame_delta(a: Dictionary, b: Dictionary) -> float:
	var sa: Array = a["samples"]
	var sb: Array = b["samples"]
	if sa.is_empty() or sb.is_empty():
		return 0.0
	var alpha_delta := 0.0
	var rgb_delta := 0.0
	var union_count := 0
	for i in min(sa.size(), sb.size()):
		var ca: Color = sa[i]
		var cb: Color = sb[i]
		alpha_delta += absf(ca.a - cb.a)
		if ca.a * 255.0 > 30.0 or cb.a * 255.0 > 30.0:
			rgb_delta += (absf(ca.r - cb.r) + absf(ca.g - cb.g) + absf(ca.b - cb.b)) / 3.0
			union_count += 1
	return alpha_delta / float(sa.size()) * 0.55 + (rgb_delta / max(1.0, float(union_count))) * 0.45


func scan_asset_sheets() -> Dictionary:
	var paths: Array[String] = []
	for root: String in ["res://assets/images/fx", "res://assets/images/golems", "res://assets/images/enemies", "res://assets/images/moles", "res://assets/images/bases"]:
		collect_sheet_pngs(root, paths)
	var config_data: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://tools/assets/sheet_quality_rules.json"))
	var config: Dictionary = config_data if config_data is Dictionary else {}
	var errors: Array[String] = []
	var warnings: Array[String] = []
	var scanned := 0
	for path: String in paths:
		var meta_base := path.get_basename()
		var meta_path := meta_base + ".json"
		if not FileAccess.file_exists(meta_path) and meta_base.ends_with("_sheet"):
			var alias_path := meta_base.trim_suffix("_sheet") + ".json"
			if FileAccess.file_exists(alias_path):
				meta_path = alias_path
		if not FileAccess.file_exists(meta_path):
			errors.append("シートメタデータなし: " + path)
			continue
		var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(meta_path))
		if not meta is Dictionary:
			errors.append("シートメタデータJSON不正: " + path)
			continue
		var img := Image.load_from_file(ProjectSettings.globalize_path(path))
		if img == null:
			errors.append("シート画像を読めない: " + path)
			continue
		var meta_dict: Dictionary = (meta as Dictionary).duplicate()
		if not meta_dict.has("animations") and meta_dict.has("frames") and meta_dict.has("size"):
			var legacy_size := int(meta_dict["size"])
			meta_dict["cell_width"] = legacy_size
			meta_dict["cell_height"] = legacy_size
			meta_dict["columns"] = max(1, img.get_width() / legacy_size)
			meta_dict["animations"] = {"default": {"start": 0, "frames": int(meta_dict["frames"]), "fps": int(meta_dict.get("fps", 12))}}
		var cell_w := int(meta_dict.get("cell_width", 0))
		var cell_h := int(meta_dict.get("cell_height", cell_w))
		var columns := int(meta_dict.get("columns", 0))
		if cell_w <= 0 or cell_h <= 0 or columns <= 0:
			errors.append("シートセル情報不正: " + path)
			continue
		if img.get_width() % cell_w != 0 or img.get_height() % cell_h != 0:
			errors.append("シート画像サイズがセルで割り切れない: " + path)
		var rows := img.get_height() / cell_h
		var capacity := rows * columns
		var animations: Dictionary = meta_dict.get("animations", {})
		if animations.is_empty():
			errors.append("シートアニメーション定義なし: " + path)
			continue
		var category := sheet_category(path)
		if category.begins_with("fx"):
			var display: Variant = meta_dict.get("display", {})
			if not display is Dictionary:
				errors.append("FXシート表示正規化メタデータなし: " + path)
			else:
				var display_dict: Dictionary = display
				var display_scale := float(display_dict.get("scale", 0.0))
				var alpha_scale := float(display_dict.get("alpha_scale", 0.0))
				var target_occupancy := float(display_dict.get("target_max_occupancy", 0.0))
				var measured_occupancy := float(display_dict.get("measured_max_occupancy", 0.0))
				if String(display_dict.get("kind", "")) == "" or target_occupancy <= 0.0 or measured_occupancy <= 0.0:
					errors.append("FXシート表示正規化メタデータ不正: " + path)
				elif display_scale < 0.2 or display_scale > 3.0 or alpha_scale < 0.2 or alpha_scale > 1.5:
					errors.append("FXシート表示補正値が範囲外: " + path)
		var stem_key := path.get_file().get_basename()
		var kind := sheet_kind(stem_key, config)
		var thresholds := quality_thresholds(category, kind, path, config)
		for anim_name: String in animations:
			var anim: Dictionary = animations[anim_name]
			var start := int(anim.get("start", 0))
			var count := int(anim.get("frames", 0))
			if count <= 0:
				errors.append("シートアニメーション空: %s:%s" % [path, anim_name])
				continue
			if start < 0 or start + count > capacity:
				errors.append("シートフレーム範囲外: %s:%s" % [path, anim_name])
				continue
			var frames: Array[Dictionary] = []
			for index in count:
				var frame_index := start + index
				var x0 := (frame_index % columns) * cell_w
				var y0 := (frame_index / columns) * cell_h
				frames.append(sample_frame(img, x0, y0, cell_w, cell_h))
			var max_occupancy := 0.0
			var alpha_total := 0.0
			var delta_total := 0.0
			for frame: Dictionary in frames:
				max_occupancy = max(max_occupancy, float(frame["occupancy"]))
				alpha_total += float(frame["mean_alpha"])
			for index in range(1, frames.size()):
				delta_total += sampled_frame_delta(frames[index - 1], frames[index])
			var mean_alpha := alpha_total / float(frames.size())
			var mean_delta: float = delta_total / max(1.0, float(frames.size() - 1))
			if max_occupancy < float(thresholds["min_max_occupancy"]):
				warnings.append("%s:%s max occupancy %.2f%%" % [path, anim_name, max_occupancy * 100.0])
			if mean_alpha < float(thresholds["min_mean_alpha"]):
				warnings.append("%s:%s mean alpha %.1f" % [path, anim_name, mean_alpha])
			if mean_delta < float(thresholds["min_mean_frame_delta"]):
				warnings.append("%s:%s nearly static" % [path, anim_name])
			if category.begins_with("unit") and anim_name.contains("spawn") and frames.size() >= 2:
				var previous_frame: Dictionary = frames[frames.size() - 2]
				var final_frame: Dictionary = frames[frames.size() - 1]
				var height_ratio: float = float(final_frame["bbox_height"]) / max(0.0001, float(previous_frame["bbox_height"]))
				var occupancy_ratio: float = float(final_frame["occupancy"]) / max(0.0001, float(previous_frame["occupancy"]))
				var final_centroid: Vector2 = final_frame["centroid"]
				var previous_centroid: Vector2 = previous_frame["centroid"]
				var centroid_distance := final_centroid.distance_to(previous_centroid)
				if height_ratio < 0.55 or occupancy_ratio < 0.55 or centroid_distance > 0.18:
					warnings.append("%s:%s final spawn frame shape jump" % [path, anim_name])
		scanned += 1
	return {"errors": errors, "warnings": warnings, "scanned": scanned}
