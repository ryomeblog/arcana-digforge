# -*- coding: utf-8 -*-
"""Helpers for the golem design bible."""

STYLE_SUFFIX = (
	" Original character design. Hand-drawn 2D cartoon game art, polished commercial mobile-game quality, "
	"bold clean dark-brown outlines (not black), soft cel shading with one gentle highlight, warm saturated colors, "
	"lighting from top-left, side view FACING LEFT, full body, centered, transparent background, "
	"no ground shadow, no text, no letters, no logo."
)
BEAUTY_SUFFIX = " All-ages design: modest, fully covering outfit, cute and cool, no fan-service, no exposed midriff or cleavage."
VFX_SUFFIX = (
	" Hand-drawn 2D cartoon VFX animation frames in the same game art style, bold shapes, dark-brown or colored outlines "
	"where appropriate, crisp cel-shaded flame/light shapes, readable at small size, transparent background, no text."
)


# 重要な演出の明示種別・表示倍率。語句推測だけに依存すると、charge/spawn/backdrop が
# hit 系語や装飾語によって不意に移動系・小枠系へ再分類されるため、意味が強いものはここで固定する。
# scale_mult は BattleFx 側の最終表示倍率で、kind 変更による縮小だけを埋める用途に使う。
FX_OVERRIDES = {
	("E10", "burn_embers"): {"kind": "aura", "scale_mult": 1.2},
	("E21", "core_charge"): {"kind": "aura", "scale_mult": 1.25},
	("E23", "hex_orbs"): {"kind": "aura", "scale_mult": 1.5},
	("E27", "void_breath"): {"kind": "beam", "scale_y_mult": 0.55},
	("G02", "uppercut_heat_charge"): {"kind": "aura", "scale_mult": 1.3},
	("G09", "crystal_orb_charge"): {"kind": "aura", "scale_mult": 1.8, "alpha_mult": 1.25},
	("G11", "urn_water_spiral"): {"kind": "aura", "scale_mult": 1.2},
	("G13", "rune_bolt_impact"): {"kind": "burst"},
	("G18", "siege_steam_charge"): {"kind": "aura", "scale_mult": 1.45},
	("G20", "genesis_breath_charge"): {"kind": "aura", "scale_mult": 1.5},
	("G20", "genesis_light_crystals"): {"kind": "aura", "scale_mult": 1.3},
	("G26", "regen_moon_aura"): {"kind": "aura"},
	("G27", "sun_disk_backdrop"): {"kind": "aura", "scale_mult": 1.8, "elevate_px": 58.0},
	("G29", "void_orb_charge"): {"kind": "aura", "scale_mult": 1.5},
	("G30", "breath_charge_glow"): {"kind": "aura", "scale_mult": 1.5},
	("G30", "ground_fire_spread"): {"kind": "aura"},
	("G35", "prism_beam"): {"kind": "beam", "scale_y_mult": 0.55},
	("G38", "ash_pile_ember"): {"kind": "aura", "scale_mult": 1.2},
	("G38", "ember_feather_particles"): {"kind": "aura", "scale_mult": 1.2},
	("G39", "regen_ally_glow"): {"kind": "aura"},
	("G39", "spawn_moon_door"): {"kind": "aura", "scale_mult": 1.5},
	("G41", "spawn_constellation"): {"kind": "aura", "scale_mult": 1.2},
	("G41", "star_shard_scatter"): {"kind": "aura", "scale_mult": 1.2},
	("G43", "giant_barrier_dome"): {"kind": "aura", "scale_mult": 1.2},
	("G45", "scepter_dark_charge"): {"kind": "aura", "scale_mult": 1.5},
	("G46", "revived_ally_glow"): {"kind": "heal", "scale_mult": 1.2},
	("G47", "siege_impact_explosion"): {"kind": "shock"},
	("G47", "burning_debris_linger"): {"kind": "aura"},
	("G48", "slowed_stardust_debuff"): {"kind": "aura"},
	("G48", "stardust_fog_field"): {"kind": "aura", "scale_mult": 1.2},
	("G49", "crystal_tree_glow"): {"kind": "aura", "scale_mult": 1.5},
	("G50", "heat_vent"): {"kind": "aura"},
	("G50", "overdrive_aura"): {"kind": "aura"},
	("G50", "spawn_descend_column"): {"kind": "aura", "scale_mult": 1.35, "scale_x_mult": 1.8},
}


def apply_fx_overrides(unit_id, effects):
	for effect in effects:
		override = FX_OVERRIDES.get((unit_id, effect.get("id")))
		if override:
			effect.update(override)


def M(id, frames, desc, loop=False, hit=None, hits=None):
	m = {"id": id, "frames": frames, "loop": loop}
	if hit is not None:
		m["hit_frame"] = hit
	if hits:
		m["hit_frames"] = hits
	m["description_en"] = desc
	return m


def E(id, frames, phase, layer, anchor, sync, desc, loop=False, frame_labels_en=None, scale_mult=None, elevate_px=None):
	effect = {
		"id": id, "frames": frames, "loop": loop, "phase": phase, "layer": layer,
		"anchor": anchor, "sync": sync, "description_en": desc,
	}
	if frame_labels_en is not None:
		effect["frame_labels_en"] = frame_labels_en
	if scale_mult is not None:
		effect["scale_mult"] = scale_mult
	if elevate_px is not None:
		effect["elevate_px"] = elevate_px
	return effect


def A(type, target, origin, range_feel, desc, timing):
	return {
		"type": type, "target": target, "origin": origin, "range_feel": range_feel,
		"description_ja": desc, "hit_timing_ja": timing,
	}


def S(id, motion, trigger, type, target, origin, desc, timing):
	"""Secondary skill / ability presentation (buff, counter, siege...)."""
	return {
		"id": id, "motion": motion, "trigger_ja": trigger, "type": type, "target": target,
		"origin": origin, "description_ja": desc, "hit_timing_ja": timing,
	}


HUMANOID = [
	"pelvis", "torso", "neck", "head", "eye_blink",
	"arm_front_upper", "arm_front_lower", "hand_front",
	"arm_back_upper", "arm_back_lower", "hand_back",
	"leg_front_upper", "leg_front_lower", "foot_front",
	"leg_back_upper", "leg_back_lower", "foot_back",
]
GIRL = HUMANOID + ["mouth", "hair_front", "hair_back_1", "hair_back_2", "skirt_front", "skirt_back", "apron_or_frill"]
CHUNKY = [
	"body", "head", "eye_glow",
	"arm_front_upper", "arm_front_lower", "hand_front",
	"arm_back_upper", "arm_back_lower", "hand_back",
	"leg_front", "foot_front", "leg_back", "foot_back",
]
QUAD = [
	"body", "chest", "neck", "head", "jaw", "eye_blink",
	"leg_fl_upper", "leg_fl_lower", "paw_fl", "leg_bl_upper", "leg_bl_lower", "paw_bl",
	"leg_fr_upper", "leg_fr_lower", "paw_fr", "leg_br_upper", "leg_br_lower", "paw_br",
	"tail_1", "tail_2", "tail_3",
]


def parts(base, extra):
	return list(base) + list(extra)
