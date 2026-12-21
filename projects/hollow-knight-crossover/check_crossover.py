#!/usr/bin/env python3
"""Verify the DELTARUNE × Hollow Knight crossover regression gates against recorded or live QA reports."""

import argparse
import json
from pathlib import Path
import re
import sys

EVIDENCE = Path(__file__).resolve().parent / "evidence" / "crossover-evidence.json"

BANNED_4TH_WALL_RE = re.compile(
    r"\b(act|acts|game|boss|bosses|hp|tp|ui|menu|button|cooldown|recharge|player|level)\b",
    re.IGNORECASE,
)

REQUIRED_CANON_OGGS = (
    "GG_mantis_lord_3_stand.ogg",
    "Mantis_Lords_Door_close.ogg",
    "hero_unsheath.ogg",
    "mantis_lord_down_slash.ogg",
    "mantis_lord_down_slash_impact.ogg",
    "mantis_lord_horizontal_dash.ogg",
    "mantis_lord_land_cage.ogg",
    "ruin_shield_sentry_sword_2.ogg",
    "Mantis_Lord_death_01.ogg",
    "Mantis_Lord_death_02.ogg",
    "Mantis_Lord_death_03.ogg",
    "big_fly_snore_startle.ogg",
    "big_fly_stomache_problems_final_and_explode.ogg",
    "hollow_shade_fireball.ogg",
    "hero_quake_spell_impact.ogg",
    "hero_shade_dash_2.ogg",
    "hero_super_dash_burst.ogg",
    "hero_mantis_claw.ogg",
    "grass_cut_1.ogg",
    "geo_rock_hit_1.ogg",
)


def require(condition: bool, message: str):
    if not condition:
        raise ValueError(message)


def load_fixture(workspace: Path = None) -> dict:
    base = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    if workspace is None:
        return base
    ws = workspace.expanduser().resolve()
    rep = json.loads((ws / "qa" / "verify_ep2_report.json").read_text(encoding="utf-8"))
    cues_data = json.loads((ws / "qa" / "audio-cues.json").read_text(encoding="utf-8"))
    sys.path.insert(0, str(ws))
    import action_ui_v7 as act7  # type: ignore
    import timeline_v4 as tl  # type: ignore

    ep2 = dict(base["episode2"])
    ep2["approved_version"] = rep["version"]
    ep2["act_windows"] = [
        {"start": s, "end": e, "actor": who, "target": tgt, "description": desc}
        for s, e, who, tgt, desc in act7.ACT_WINDOWS
    ]
    ep2["dialogue"] = list(tl.DIALOGUE)
    ep2["audio_summary"] = {
        "cold_open_teaser_end_s": cues_data["cold_open_teaser_end_s"],
        "main_bgm_track": cues_data["main_bgm_track"],
        "from_now_on_start_s": cues_data["from_now_on_start_s"],
        "susie_spike_hit_s": cues_data["susie_spike_hit_s"],
        "pinch_k_action_rescue_s": cues_data["pinch_k_action_rescue_s"],
        "sisters_of_battle_start_s": cues_data["sisters_of_battle_start_s"],
        "cue_count": cues_data["cue_count"],
        "distinct_assets": sorted({c["asset"] for c in cues_data["cues"]}),
        "kris_slash_leads_s": [
            round(h["time"] - s["time"], 4)
            for h, s in zip(
                [c for c in cues_data["cues"] if c["role"].startswith("kris_hit:")],
                [c for c in cues_data["cues"] if c["role"].startswith("kris_swing:")],
            )
        ],
        "kris_spin_leads_s": [
            round(h["time"] - s["time"], 4)
            for h, s in zip(
                [c for c in cues_data["cues"] if c["role"].startswith("kris_spin_hit:")],
                [c for c in cues_data["cues"] if c["role"].startswith("kris_spin_swing:")],
            )
        ],
    }
    ep2["qa_report"] = rep
    out = dict(base)
    out["episode2"] = ep2
    return out


def check(data: dict):
    ep1 = data["episode1"]
    require(ep1["approved_version"] == "v13", "Episode 1 baseline must remain at approved v13")
    require(len(ep1["general_sha256"]) == 64 and len(ep1["shorts_sha256"]) == 64, "Invalid Episode 1 SHA-256")

    ep2 = data["episode2"]
    qa = ep2["qa_report"]
    au = ep2["audio_summary"]

    # 1. Cold-Open 3.05s K-Action Teaser + Opening Briar/Geo Clear + ~2.15s Post-Pinch Mutual-Gaze Beat
    teaser = qa["cold_open_teaser_mutual_gaze_and_canon_boss_voices"]
    require(2.80 <= teaser["cold_open_teaser_s"] <= 3.30, "Cold-open K-Action teaser must be ~3 seconds")
    require(teaser["teaser_fade_in_mean_rgb"] < 5.0 and teaser["teaser_fade_out_mean_rgb"] < 8.0,
            "Cold-open teaser must fade in from black and fade out to black cleanly")
    require(teaser["opening_briar_geo_clear_and_running_d01_verified"] is True,
            "Opening cooperative briar/Geo clear with running dialogue missing")
    require(teaser["post_pinch_mutual_gaze_duration_s"] >= 2.00,
            f"Post-pinch mutual-gaze reaction beat too short: {teaser['post_pinch_mutual_gaze_duration_s']}s < 2.00s")

    # 2. Pinch-First 1-to-1 ACT Bijection, Readable Holds (>= 0.62s) & Frame-0 Release (<= 0.02s)
    acts = ep2["act_windows"]
    act_qa = qa["act_bijection_and_pinch_k_action"]
    require(len(acts) == 13, f"Expected 13 chronological ACT windows, got {len(acts)}")
    for idx in range(3):
        require(acts[idx]["actor"] in ("ralsei", "susie"),
                f"Pinch-First violated: ACT #{idx + 1} controlled {acts[idx]['actor']} before Pinch Crisis")
    require(acts[3]["actor"] == "knight", "ACT #4 must unlock the first Silver-Gray K-Action")
    require(round(acts[3]["end"] - acts[3]["start"], 4) >= 1.00, "First K-Action hold must be >= 1.00s")
    for idx, w in enumerate(acts, 1):
        hold = round(w["end"] - w["start"], 4)
        require(hold >= 0.62, f"ACT #{idx} hold {hold}s < 0.62s")
        typed = 1 + int(max(0.0, hold - 0.14) * 115)
        require(typed >= len(w["description"]), f"ACT #{idx} prompt truncated ({typed}/{len(w['description'])})")
    require(act_qa["unacted_hooks"] == 0 and act_qa["unacted_bolts"] == 0, "Un-ACTED hook or Rude Buster detected")
    require(act_qa["max_launch_lag_s"] <= 0.02, f"ACT release lag {act_qa['max_launch_lag_s']}s > 0.02s")

    # 3. Diegetic Fourth-Wall-Free Storytelling Dialogue & Unhurried Reading Holds
    dlg = ep2["dialogue"]
    dlg_qa = qa["zero_overlap_and_story_dialogue"]
    require(len(dlg) == 9, f"Expected 9 story dialogue lines, got {len(dlg)}")
    require("helpin' us out" in dlg[0]["text"], "Opening helpful-partner running line missing from d01_help")
    for idx, line in enumerate(dlg):
        require(line["start"] >= teaser["cold_open_teaser_s"], f"Dialogue {line['id']} leaked into cold-open teaser")
        hit = BANNED_4TH_WALL_RE.search(line["text"])
        if hit is not None:
            raise ValueError(f"Fourth-wall meta term {hit.group(0)!r} found in {line['id']}: {line['text']!r}")
        dur = round(line["end"] - line["start"], 4)
        require(dur >= 2.70, f"Dialogue {line['id']} box duration {dur}s < 2.70s")
        if idx > 0:
            require(round(line["start"] - dlg[idx - 1]["end"], 4) >= 0.30,
                    f"Dialogue transition before {line['id']} too fast (< 0.30s)")
        for w in acts:
            ov = max(0.0, min(line["end"], w["end"]) - max(line["start"], w["start"]))
            require(ov == 0.0, f"Dialogue {line['id']} overlaps ACT {w['target']} by {ov:.3f}s")
    require(dlg_qa["fourth_wall_meta_terms_found"] == 0, "QA report recorded fourth-wall meta terms")
    require(dlg_qa["min_post_typing_reading_hold_s"] >= 1.25,
            f"Post-typing reading hold {dlg_qa['min_post_typing_reading_hold_s']}s < 1.25s")
    require(act_qa["verified_2tick_voice_blips"] >= 250, "2-tick scr_textsound voicefont blips missing")

    # 4. From Now On Main BGM (No Rude/Ruder Buster), Canon Boss .ogg Voices (No Hornet Loans) & Ch.5 Combat Audio
    assets = set(au["distinct_assets"])
    require(au["main_bgm_track"] == "from-now-on.mp3" and act_qa["main_bgm_track"] == "from-now-on.mp3",
            f"Main pursuit BGM must be 'from-now-on.mp3', got {au['main_bgm_track']!r}")
    require("ruder_buster.mp3" not in assets and "rude-buster.mp3" not in assets,
            "Banned Rude/Ruder Buster track present in audio cues")
    require(au["from_now_on_start_s"] > au["susie_spike_hit_s"],
            f"From Now On ({au['from_now_on_start_s']}s) must start strictly after 15-DMG hit ({au['susie_spike_hit_s']}s)")
    borrowed = [a for a in assets if a.lower().startswith("hornet") or a.lower().startswith("false_knight")]
    require(not borrowed and teaser["banned_hornet_or_false_knight_cues"] == 0,
            f"Borrowed cross-boss Hornet / False Knight audio detected: {borrowed}")
    for req_ogg in REQUIRED_CANON_OGGS:
        require(req_ogg in assets, f"Missing canon Team Cherry audio cue: {req_ogg}")
    require("snd_criticalswing.wav" not in assets, "Banned turn-based whistle snd_criticalswing.wav used in combat")
    require(len(au["kris_slash_leads_s"]) >= 15 and all(0.08 <= d <= 0.90 for d in au["kris_slash_leads_s"]),
            "Kris Chapter 5 pre-lead snd_smallswing -> snd_punchmed timing broken")
    require(len(au["kris_spin_leads_s"]) >= 7 and all(0.14 <= d <= 0.95 for d in au["kris_spin_leads_s"]),
            "Kris Chapter 5 pre-lead snd_ultraswing -> snd_punchmed timing broken")

    # 5. Zero Overlaps, Non-Stop Pacing, 2D Metroidvania Physics/Map, Enemy Sync & Uniform Boss Scales
    require(dlg_qa["knight_kris_overlap_frames"] == 0
            and dlg_qa["knight_susie_overlap_frames"] == 0
            and dlg_qa["knight_ralsei_overlap_frames"] == 0,
            "Partner overlapped party members in corridor or arena")
    pacing = qa["nonstop_pacing_and_kris_combat_audio"]
    for who, ratio in pacing["stationary_idle_ratios_outside_gaze"].items():
        require(ratio <= 0.20, f"{who} stationary idle ratio {ratio} > 0.20")
    for who, max_w in pacing["max_single_idle_wait_outside_gaze_s"].items():
        require(max_w <= 1.25, f"{who} max single idle wait {max_w}s > 1.25s outside mutual gaze")
    require(pacing["mantis_boss_avg_party_spread_px"] >= 420.0
            and pacing["mantis_boss_two_sided_pincer_ratio"] >= 0.80,
            "Mantis Lords multi-tier arena spread or two-sided pincer flanking below bar")

    mv = qa["ep1_continuation_and_2d_metroidvania"]
    require(mv["ep1_bench_grounded_start"] is True
            and mv["vertical_descent_px"] >= 1640.0
            and mv["leftward_backtrack_px"] >= 1450.0,
            "2D Metroidvania bench continuation, vertical descent, or leftward backtrack below threshold")
    hk_map = qa["authentic_hk_physics_and_map_integrity"]
    require(hk_map["horizontal_zero_g_dashes_verified"] is True
            and hk_map["vertical_desolate_dives_verified"] is True
            and hk_map["max_1frame_backdrop_rgb_delta"] < 2.5,
            "HeroController.cs zero-G dash / vertical dive or 1-frame biome color continuity failed")
    motion = qa["hk_motion_smoothness"]
    require(motion["knight_max_head_dx_jitter_px"] <= 0.5 and motion["knight_steady_run_dy_span_px"] <= 2.5,
            "Knight mask-centroid pivot or steady-run vertical bob exceeded subpixel threshold")
    for entity, sc_info in qa["uniform_scales"].items():
        require(sc_info["max_px_err"] == 0, f"Uniform native-atlas scale drift on {entity}: {sc_info}")
    en = qa["enemy_authenticity_and_zero_pop_in"]
    require(en["onscreen_enemy_pop_ins"] == 0 and en["melee_hits_verified"] >= 50 and en["max_melee_contact_dx_px"] <= 36.0,
            "Enemy pop-in or melee swing contact desync detected")
    purity = qa["platformer_purity_and_vfx"]
    require(purity["hitstop_freezes"] == 0 and purity["procedural_vfx_primitives"] == 0 and purity["solid_vfx_cores_verified"] is True,
            "Platformer sprite/VFX purity gate failed")

    # 6. Canon Projectile Orientations, Velocity-Aligned Trails & Content-Digest Contour Cache Safety
    proj = qa.get("projectile_orientations_and_canon_trajectories", {})
    for proj_key in (
        "shade_cloak_left_right_orientation_verified",
        "void_shade_soul_head_first_and_solid_core_verified",
        "crystal_hunter_nose_first_dart_verified",
        "husk_miner_genuine_pickaxe_forward_arc_verified",
        "rude_buster_left_right_symmetry_and_detonation_verified",
        "mantis_lords_wind_cones_and_full_return_boomerangs_verified",
    ):
        require(proj.get(proj_key) is True, f"Projectile orientation / canon trajectory check failed: {proj_key}")

    # 7. Dual 60fps Master Exports
    for key, res in (("encoded_general", "1280x720"), ("encoded_shorts", "1080x1920")):
        enc = qa[key]
        require(enc["resolution"] == res and enc["fps"] == "60/1" and enc["nb_frames"] == 5400,
                f"Invalid export stream geometry on {key}: {enc}")
        require(-20.5 <= enc["integrated_lufs"] <= -12.5 and enc["true_peak_dbfs"] <= -1.0,
                f"Loudness or true peak out of spec on {key}: {enc}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, nargs="?", help="Optional live Episode 2 workspace directory")
    args = parser.parse_args()
    try:
        data = load_fixture(args.workspace)
        check(data)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print("PASS DELTARUNE × Hollow Knight crossover (3.05s cold-open K-Action, 2.15s mutual gaze, diegetic dialogue, From Now On BGM, canon .ogg boss voices, 0 overlaps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
