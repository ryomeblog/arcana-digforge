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
