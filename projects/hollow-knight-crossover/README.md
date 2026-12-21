# DELTARUNE × Hollow Knight — Hornet Sentinel Pursuit & Deep Shafts, Gray Focus, and the Mantis Lords

This is the two-episode revision record and portable verification kit for the *DELTARUNE × Hollow Knight* side-view platformer and 2D Metroidvania crossover series (`60 fps`, `1280×720` landscape and `1080×1920` Shorts with a `730`-row gameplay band at `y = 596..1326`, `48 kHz` stereo AAC):

- **Episode 1 (`v13`, `88.0 s`)**: *Hornet Sentinel Pursuit* — Chapter 5 side-view arrival in Forgotten Crossroads, starter spike `15`-damage trigger into *From Now On*, chained `S-Action + R-Action` traversal, wide multi-tier Hornet Sentinel pincer raid, and ending alliance on the Dirtmouth Iron Bench.
- **Episode 2 (`v9`, `90.0 s`)**: *Deep Shafts, Gray Focus, and the Mantis Lords* — `3.05 s` Cold-Open Silver-Gray `K-Action` flash-forward hook with black fade-in/out, direct continuation from Episode 1's Iron Bench with Little Ghost clearing a Greenpath vine-briar & bouncing Geo deposit ahead of the running party, Pinch-First first `K-Action` Void `Shade Soul` rescue followed by a `2.15 s` face-to-face mutual-gaze reaction beat, `1,768.9 px` vertical shaft descent and `1,993.0 px` leftward mine backtrack, `HeroController.cs` zero-gravity horizontal `Shade Cloak` & `Crystal Heart`, velocity-aligned canon projectiles (nose-first `Crystal Hunter` crystal needles, forward-arcing curved `Husk Miner` pickaxe, symmetric upward-lofted left/right `Rude Buster`, wall-perched full-return `Mantis Lords` Blade Boomerangs), diegetic fourth-wall-free storytelling dialogue, *From Now On* pursuit BGM, and `100%` scene-matched Team Cherry `.ogg` Mantis Lords (*Sisters of Battle*) boss raid.

Original copyrighted game assets are restored locally through the `hollow-knight-crossover` pack in the [asset library](../../asset-library/README.md) (`redistributionStatus: "local-only"`).

## Consolidated revision record (`Ep. 1 v1–v13` & `Ep. 2 v1–v9`)

| Feedback across iterations | Approved change | Executable check |
| --- | --- | --- |
| Turn-based RPG battle sprites, hatted Ch.1 Ralsei, `TP` tension bars, fake wing magic, or procedural hit circles broke platformer immersion. | Render 100% Chapter 5 side-view platformer sprites (bareheaded Ch.2+ Ralsei only), Susie `RECHARGE` + Knight `FOCUS` micro-gauges, solid `_crisp_vfx` native FX cores, and a 2-layer `1 px` obsidian + `1 px` faction rim crossover contour on downscaled vector art. | `check_crossover.py`: `platformer_purity_and_vfx` (`procedural_vfx_primitives == 0`, `solid_vfx_cores_verified`). |
| Un-ACTED scarf hooks/bolts, `0.28 s` unreadable `ACT` flashes, early partner `K-Action` before any crisis, or post-confirm launch lag felt unnatural. | Strict 1-to-1 `ACT` bijection (`13` windows = `6 K + 3 S + 4 R`), `0.62–1.04 s` holds typing `100%` of the prompt from calm `idle`, Frame-0 (`0.0 s` lag) launch, `3.05 s` fade-in/out Cold-Open `K-Action` hook, and Act I strictly `R + S` until the `1.04 s` Pinch-Rescue first `K-Action`. | `check_crossover.py`: `act_bijection_and_pinch_k_action` & `cold_open_teaser` (`first_k_action_hold_s == 1.04`, `max_launch_lag_s == 0.0`). |
| Little Ghost overlapped Kris on flat ground, characters stood idle for `6–16 s` waiting for gates/lifts, or rushed off `0.3 s` after the pinch rescue without reacting. | Place Little Ghost 4th behind Ralsei (`0 / 5,400` body-overlap frames via `dy >= 60–128 px` overhead arcs), pause `2.15 s` in a centered face-to-face mutual gaze (`Knight ->` vs `<- Ralsei / Susie / Kris`) right after `ACT #4`, and cap stationary `idle` outside that beat at `<= 20%` (`<= 1.12 s` single wait). | `check_crossover.py`: `zero_overlap`, `post_pinch_mutual_gaze_duration_s >= 2.0`, `max_single_idle_wait_outside_gaze_s <= 1.25`. |
| Running characters froze in `slash_ready`, swung `1 s` early in empty air, or played turn-based `snd_criticalswing.wav` whistles on Kris's sword attacks. | `RouteBuilder.run_attack_through` starts `0.36 s` swings `-0.13 s` before contact (`50 / 50` hits within `<= 33.75 px` mid-swing, `freeze_f = 0`), paired with Chapter 5 pre-lead `snd_smallswing` (`-0.12 s`) / `snd_ultraswing` (`-0.18 s`) + `snd_punchmed` (`0.3 ms` attack) and `snd_parry_fast_nodelay` (`0` `snd_criticalswing.wav`). | `check_crossover.py`: `banned_criticalswing_cues == 0`, `kris_ch5_slash_punchmed_pairs == 18`, `max_melee_contact_dx_px <= 36.0`. |
| Diagonal S-curve dashes, head-pivot jitter, 1-frame biome color jumps, upside-down flipped room backdrops, wrong bestiary crops/facings, or `0.24 s` enemy pop-outs looked synthetic. | Port `HeroController.cs` constants (`G_FALL/G_RISE = 1.444`, horizontal `dy == 0` `Shade Cloak` & `Crystal Heart`, vertical `dx == 0` `Desolate Dive`, `Mantis Claw` wall-slides), mask-centroid pivots (`0.0 px` jitter), continuous smoothstep 2D biome crossfades (`max 1-frame RGB delta = 2.085 < 2.5`, `0` room flips), locked uniform boss ratios (`118/448` Mantis Lords, `86/220` Gruz Mother, `64/128` Knight), and `1.30 s` Newtonian enemy corpse physics (`0` pop-ins). | `check_crossover.py`: `authentic_hk_physics_and_map_integrity`, `hk_motion_smoothness`, `uniform_scales`, `enemy_authenticity_and_zero_pop_in`. |
| Mantis Lords borrowed Hornet's voice (`Hornet_Fight_Flourish_02.wav`) and `false_knight_strike_ground.wav`, main BGM fell back to `ruder_buster.mp3` instead of *From Now On*, or dialogue broke the fourth wall (`"Your ACT works on HIM?!"`, `"Three bosses..."`). | Replace borrowed voices (`0` Hornet / False Knight cues) with `20+` verified Team Cherry `.ogg` clips (`GG_mantis_lord_3_stand.ogg` `"DO-SA!!"`, `Mantis_Lords_Door_close.ogg`, `hero_unsheath.ogg`, `ruin_shield_sentry_sword_2.ogg`, `big_fly_*`, `hollow_shade_fireball.ogg`, `hero_quake_spell_impact.ogg`), cue `from-now-on.mp3` strictly after Susie's `15`-DMG spike graze (`6.78 s > 6.36 s`), and rewrite all 9 lines as 100% diegetic in-universe storytelling (`0` fourth-wall meta words, every post-typing reading hold `>= 1.35 s`). | `check_crossover.py`: `banned_hornet_or_false_knight_cues == 0`, `main_bgm_track == "from-now-on.mp3"`, `fourth_wall_meta_terms_found == 0`. |
| Temporary PIL `id(sp)` cache keys stamped right-facing `Shade Cloak` silhouettes on leftward dashes, `Crystal Hunter` spat unrotated 3-prong floor clusters, `Husk Miner` boomeranged a straight `spike2.png`, or `Blade Boomerangs` popped out mid-room with forward-shifted ghosts. | Key contour/VFX caches on `zlib.adler32(sp.tobytes())`, render Tier-2 pitch-black Void `Shade Soul` with forward-leading white eyes, rotate single faceted `Crystal Hunter` needles nose-first by `-degrees(atan2(dy, dx))`, hurl genuine curved `Husk Miner` pickaxes along monotonic forward parabolic arcs, loft left/right `Rude Buster` bolts symmetrically above floor (`dir_x = -1` leftward detonation), and perch `Mantis Lords` on outer stone pillars with full-return `sin(u * pi)` velocity-aligned `Blade Boomerangs`. | `check_crossover.py`: `projectile_orientations_and_canon_trajectories` (`6 / 6` projectile & directional VFX gates). |

See [Side-view platformer crossovers and boss raids](../../docs/production-lessons.md#side-view-platformer-crossovers-and-boss-raids) for the full studio production guidelines.

## Verify the recorded fixture and negative regression tests

From this directory, run the portable crossover verifier and its mutation unit tests with Python 3.9 or later:

```sh
python3 check_crossover.py
python3 test_crossover.py
```

To verify a live Episode 2 production workspace directly (after running its `qa/verify_ep2.py`):

```sh
python3 check_crossover.py /path/to/hollow-knight-ep2-workspace
```

To verify the restored `504`-file local asset pack and studio-wide rule/link/manifest deduplication from the repository root:

```sh
python3 asset-library/prepare.py --pack hollow-knight-crossover --output /path/to/hollow-knight-ep2-workspace/assets --check
python3 scripts/check_studio_rules.py
python3 scripts/test_studio_rules.py
```
