class_name SaveService
extends RefCounted
## user://save.json に一時ファイル経由で保存し、直前の正常版を .bak に残す（DESIGN 8章）。

const PATH := "user://save.json"
const TMP := "user://save.json.tmp"
const BAK := "user://save.json.bak"


static func save(s: GameState) -> bool:
	var f := FileAccess.open(TMP, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(s.to_dict(), "\t"))
	f.close()
	var dir := DirAccess.open("user://")
	if dir.file_exists("save.json"):
		dir.copy(PATH, BAK)
	return dir.rename(TMP, PATH) == OK


static func load_state(repo: MasterRepository) -> GameState:
	for path in [PATH, BAK]:
		if not FileAccess.file_exists(path):
			continue
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if parsed is Dictionary:
			return GameState.from_dict(parsed, repo)
	return null


static func delete_all() -> void:
	var dir := DirAccess.open("user://")
	for f in ["save.json", "save.json.bak", "save.json.tmp"]:
		if dir.file_exists(f):
			dir.remove(f)
