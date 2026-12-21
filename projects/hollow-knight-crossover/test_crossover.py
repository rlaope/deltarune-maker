#!/usr/bin/env python3
"""Exercise the DELTARUNE × Hollow Knight crossover verifier and prove rejection of every historical defect."""

import copy
import unittest

from check_crossover import check, load_fixture


class CrossoverRegressionTests(unittest.TestCase):
    def setUp(self):
        self.data = copy.deepcopy(load_fixture())

    def test_approved_cut_passes(self):
        check(self.data)

    def test_rejects_inverted_projectile_orientation_or_noncanon_throw(self):
        for proj_key in (
            "shade_cloak_left_right_orientation_verified",
            "void_shade_soul_head_first_and_solid_core_verified",
            "crystal_hunter_nose_first_dart_verified",
            "husk_miner_genuine_pickaxe_forward_arc_verified",
            "rude_buster_left_right_symmetry_and_detonation_verified",
            "mantis_lords_wind_cones_and_full_return_boomerangs_verified",
        ):
            with self.subTest(proj_key=proj_key):
                mutated = copy.deepcopy(self.data)
                mutated["episode2"]["qa_report"]["projectile_orientations_and_canon_trajectories"][proj_key] = False
                with self.assertRaisesRegex(ValueError, proj_key):
                    check(mutated)

    def test_rejects_fourth_wall_act_or_bosses_dialogue(self):
        for bad_line, word in (
            ("Whoa... wait. Your ACT works on HIM?!", "ACT"),
            ("Three bosses blockin' our road?! Bring it ON!", "bosses"),
            ("My cooldown meter is empty!", "cooldown"),
        ):
            with self.subTest(bad_line=bad_line):
                mutated = copy.deepcopy(self.data)
                mutated["episode2"]["dialogue"][3]["text"] = bad_line
                with self.assertRaisesRegex(ValueError, word):
                    check(mutated)

    def test_rejects_rude_buster_or_pre_hit_bgm(self):
        mutated = copy.deepcopy(self.data)
        mutated["episode2"]["audio_summary"]["main_bgm_track"] = "ruder_buster.mp3"
        with self.assertRaisesRegex(ValueError, "from-now-on.mp3"):
            check(mutated)

        mutated2 = copy.deepcopy(self.data)
        mutated2["episode2"]["audio_summary"]["from_now_on_start_s"] = 6.20
        with self.assertRaisesRegex(ValueError, "strictly after 15-DMG hit"):
            check(mutated2)

    def test_rejects_hornet_or_false_knight_boss_voice_loans(self):
        for loan in ("Hornet_Fight_Flourish_02.wav", "hornet_ground_land.wav", "false_knight_strike_ground.wav"):
            with self.subTest(loan=loan):
                mutated = copy.deepcopy(self.data)
                mutated["episode2"]["audio_summary"]["distinct_assets"].append(loan)
                with self.assertRaisesRegex(ValueError, "Hornet / False Knight"):
                    check(mutated)

    def test_rejects_early_k_action_short_flash_or_launch_lag(self):
        early = copy.deepcopy(self.data)
        early["episode2"]["act_windows"][0]["actor"] = "knight"
        with self.assertRaisesRegex(ValueError, "Pinch-First violated"):
            check(early)

        short_flash = copy.deepcopy(self.data)
        short_flash["episode2"]["act_windows"][1]["end"] = short_flash["episode2"]["act_windows"][1]["start"] + 0.28
        with self.assertRaisesRegex(ValueError, "0.62s"):
            check(short_flash)

        laggy = copy.deepcopy(self.data)
        laggy["episode2"]["qa_report"]["act_bijection_and_pinch_k_action"]["max_launch_lag_s"] = 0.12
        with self.assertRaisesRegex(ValueError, "0.02s"):
            check(laggy)

    def test_rejects_missing_mutual_gaze_or_excessive_idle_waiting(self):
        rushed = copy.deepcopy(self.data)
        rushed["episode2"]["qa_report"]["cold_open_teaser_mutual_gaze_and_canon_boss_voices"][
            "post_pinch_mutual_gaze_duration_s"
        ] = 0.35
        with self.assertRaisesRegex(ValueError, "mutual-gaze"):
            check(rushed)

        parked = copy.deepcopy(self.data)
        parked["episode2"]["qa_report"]["nonstop_pacing_and_kris_combat_audio"][
            "max_single_idle_wait_outside_gaze_s"
        ]["kris"] = 3.40
        with self.assertRaisesRegex(ValueError, "1.25s"):
            check(parked)

    def test_rejects_criticalswing_or_missed_melee_contact(self):
        crit = copy.deepcopy(self.data)
        crit["episode2"]["audio_summary"]["distinct_assets"].append("snd_criticalswing.wav")
        with self.assertRaisesRegex(ValueError, "snd_criticalswing.wav"):
            check(crit)

        early_swing = copy.deepcopy(self.data)
        early_swing["episode2"]["qa_report"]["enemy_authenticity_and_zero_pop_in"]["max_melee_contact_dx_px"] = 95.0
        with self.assertRaisesRegex(ValueError, "melee"):
            check(early_swing)

    def test_rejects_overlap_biome_snap_or_boss_scale_drift(self):
        overlap = copy.deepcopy(self.data)
        overlap["episode2"]["qa_report"]["zero_overlap_and_story_dialogue"]["knight_kris_overlap_frames"] = 4
        with self.assertRaisesRegex(ValueError, "overlapped"):
            check(overlap)

        snap = copy.deepcopy(self.data)
        snap["episode2"]["qa_report"]["authentic_hk_physics_and_map_integrity"]["max_1frame_backdrop_rgb_delta"] = 8.4
        with self.assertRaisesRegex(ValueError, "1-frame biome"):
            check(snap)

        scale_drift = copy.deepcopy(self.data)
        scale_drift["episode2"]["qa_report"]["uniform_scales"]["mantis_lords"]["max_px_err"] = 19
        with self.assertRaisesRegex(ValueError, "scale drift"):
            check(scale_drift)


if __name__ == "__main__":
    unittest.main()
