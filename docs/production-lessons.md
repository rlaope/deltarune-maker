# Production lessons

Lessons from finished crossovers, each learned from a rejected cut. They apply to every project in the studio. The workflow says what to do; this page records what went wrong when it was skipped.

## Susie at the school closet

The [Pokémon starter episode](../projects/pokemon-bw-starter/README.md) crosses from a recorded chapter 2 return into a staged room. Susie had visible eyes in the recording, then her bangs covered them on the first idle frame. Checking the two shots individually missed the change. Start with the chapter 2 `spr_susie_walk_{direction}_{lw,dw}` families in their original frame order. The three gold pixels in a front view and two in profile descend one pixel on the extended step. [The eye check](../projects/pokemon-bw-starter/check_eyes.py) compares the 24 front and profile cels and the last recorded landing pose. Check the rest and talk versions of each portrait too. The visible grin uses `spr_face_susie_alt` cels 1 and 34. For a ball in her hand, `spr_susie_point_right` keeps the face readable and places the release at the fingertip.

- Give the logo a reaction. Susie turns to Kris at the door and calls dibs on “the tough one.” In the bedroom she looks at the three balls, turns toward Kris and says “Found the tough one.” The cursor confirms her choice after the line. The portrait mouth and voice use the same reveal schedule and settle at the end.
- Match the approach to the first recorded pose and widen the camera before the leap. Restore each recorded hold to the nearest 30 Hz tick. At 60 fps the first 126 cels occupy 270 frames through impact. In the last 13 cels, replace the indigo floor with the destination and move the room and actors together. The GIF floor varies by one palette value in vacated pixels. A small key tolerance removes the trailing contour.
- Stage the full action after the choice. Susie raises the ball, recalls Kris, waits for the click and laughs. The recall starts 0.70 seconds into the shot, the latch closes at 1.33 and the original 1.5-second laugh starts at 1.90. [The scene check](../projects/pokemon-bw-starter/check_scene.py) guards the registered effects and the length of the laugh. Check the encoded audio separately.
- Use the receiving game’s visual language for its own actions. Character speech in the hall and room uses the DELTARUNE portrait. Juniper’s gift, the wild encounter, the health bars and the Pokédex use Black and White assets. Switch to the DS touch menu while choosing a move and return to the top screen for the action. Both editions preserve the complete 4:3 image.

## Queen's Chapter 2 speaking voice

The speaker table sets `snd_txtq`, but `scr_textsound` actually restarts `snd_txtq_2` with randomized pitch from 0.90 up to 1.05. Use the original 6,866-sample, 44.1 kHz mono WAV. The native writer allows another blip after two 30 Hz ticks and skips spaces and control punctuation. Play the final blip to its natural end. The studio previously imported the 41 ms selector sample from an older video and passed a basic filename check. [Original runtime](https://github.com/TeamBlossomDevs/DeltaruneDecomp_beta/blob/154f9a97b8f18fa6974e917c4c4e774bde6b7eba/scripts/scr_textsound/scr_textsound.gml#L52-L59)

Call `verify(sample, text, reveal_ticks, blips)` from [the shared validator](../scripts/verify_queen_voice.py) before the final mix. Alternatively, pass the WAV and a JSON array of actual rendered Queen lines to the script. Each line contains `text`, `reveal_ticks` and `blips`; each blip gives its line-relative start in seconds (`at`), pitch ratio (`rate`), and time until cutoff (`max`, zero for the natural ending). The Shorts preflight reads this schedule from `qa/queen-schedule.json` whenever the story has Queen dialogue. Specify a workspace-relative `sample` path per line if the original WAV has another filename. Check the exact MP4 at the first Queen line as well.

## Match the original before inventing anything

- Measure the source before drawing. Cut dense frame sheets (0.05-0.12 s apart) around each event and read the exact frame of every throw, release, catch and contact. Sheets at 0.5 s alias with the beat and give unusable times.
- Copy the original's layout and mechanic: who stands where, what comes in, what the player does on the cue. Then swap the cast in. A medley of loose, invented actions was rejected. A few games done faithfully beat many loose ones.
- For a game move from DELTARUNE, port its behaviour from decompiled code and compare the result with real gameplay footage frame by frame. The Rude Buster bolt is not the beam sprite alone: `obj_rudebuster_bolt` leaves an afterimage every step (beam frame 4, y-scale 1.8 shrinking 0.1 per step, alpha 0.8 fading 0.04 per step). Those afterimages make the stacked fan of 10-17 chevrons that players recognise. A beam with three ghosts read as "not the original sprite".
- Keep the original's transitions. A remix that cuts between games on a few black frames should cut the same way. A folding-screen transition read as a glitch.

## Put every cue on the sound

- Look for an on-screen input indicator in the source run first, such as a badge, counter or judgement icon that reacts on each hit. Scan it at the video frame rate. It tells you which inputs exist. In a Korean Rhythm Heaven DS Perfect run, the pink "P" badge flashes blue for one frame on every successful input.
- The indicator frame is not the hit. Pair each flash with the nearest high-band audio onset and measure the lag (about 30 ms early in that run). Cue on the onset. Cues placed on the raw flash frames cut encoded-audio sync from 137 to 62 of 173 inputs within 30 ms.
- A partner's action (a throw, the other player's kick) is audible in the music. Take its time from the onset between two player inputs. A computed midpoint was up to 40 ms off, and a fixed lead time made a whole game feel off-beat.
- Let each flight last exactly the gap between its two strikes. A fixed-tempo rally drifts.
- After rendering, re-detect onsets in the encoded audio and report how many cues land within 30 and 70 ms, compared with the previous version. State that sync was measured, not heard, when nobody listened.

## Use native sprites the way the game uses them

- Never draw limbs, liquid streams or props when a native action sprite exists. Hand-drawn arms and tea streams were rejected as unnatural.
- A thrown object must be the object the thrower is holding. Crop it from the thrower's release frame and launch it from those pixels. A teacup flying from a hand that held an orange glass read as a prop swap.
- Bust sprites drawn for a counter go behind the counter at one fixed scale. Standing them on the floor made the character change height between frames.
- Draw every sprite at its native origin, and keep idle and action frames on the same feet line and scale.
- Rotate small sprites only in 90-degree steps. Free rotation garbles 30-pixel art.
- Give an airborne object a ground shadow, or it reads as a stray sprite.

## Cast for recognition

- Keep a game's approved cast and staging when it appears again in a later film. Port the approved code instead of rewriting it.
- Give each character a role built on their own signature action or prop. For example, Aqua throws her knife and Gerson bats back Rude Buster.
- The premise of the original game must be obvious with no explanation. Courtship needs a date scene. Farming needs crops coming out of soil and a basket. Two characters standing at a sunset meant nothing to the audience.

## Keep the picture full and quiet

- Fill the frame. Trim a native room's black void and scale it to cover the canvas. Never leave a black band under a cropped room.
- Do not add information panels nobody asked for. A progress counter and a full set list on the longform layout were rejected.
- Give each contact effect a short life and let it end before the next contact starts. Overlapping rings and a white flash on every hit read as clutter and strobing.

## Review the actual export

- Check a reworked hand-off one still per phase: hold, raise, release, first flight frame, apex, catch, toss. Ask whether the same object is in the hand, then in the air, then caught, and whether the actor's size stays constant. Three renders in a row each found the next defect that this check would have caught first.
- Review fast exchanges on a strip of 12-18 consecutive encoded frames, and ask where the projectile is and what covers whom in each frame. Single stills hid blobs, teleports and strobing.
- Cut encoded frames of every scene touched in a revision, not only the ones in the feedback. A scene that passed as a still can freeze or skip its key frame in the encode. Fix a failed beat and render again before delivering.

## Field combat case study

*What If DELTARUNE Had Real-Time Combat?* turned Chapter 1 encounters into a solo action game. These were the checks that changed the cut.

| Feedback | Revision | How to check the next cut |
| --- | --- | --- |
| Character changes looked automatic. | X opens the portrait strip and pauses enemies and projectiles. Left or right highlights a candidate. Confirm hands control to that character in place. Each of the five recorded choices took 0.8 seconds. | Move the cursor and cancel while a projectile is airborne. The original character should resume from the same position. Confirm with the attack button and check that the incoming character does not also cast. |
| Susie's Rude Buster looked small even with the right sprite. | Anchor Susie's feet for the 28-tick casting pose. Release the crescent at tick 10, carry its afterimages through flight, and trigger the impact sound and ring on contact. | Follow a single projectile from the casting pose to its target. Verify release and impact against separate events, then check the size of the crescent beside Susie in the encoded frame. |
| Jevil appeared before the player had entered his cell. | Keep the Chapter 1 staircase and east-facing bars. This cut compresses the key quest into one complete Door Key pickup. Using it plays the sparkle. The door and locker sounds play together 80 ticks later, followed by 60 ticks of settling. Walking through the opening starts the fight. | Approach without the key, approach with it but skip the interaction, then unlock and stand still. All three runs should leave Jevil offscreen. The winning run crosses the threshold at 42.73 seconds. |
| The field needed more game information. | Put each character's live HP below their portrait using the Chapter 1 HP label, slash and number sprites. Show the held key beside the party using the pickup's silhouette in white for contrast. | Check the frame before and after pickup and consumption. Watch the benched character during a heal. Susie fell from 6/6 to 4/6 and returned to 6/6 while Ralsei was active. |

The browser replay reproduced all 316 events across 1,878 ticks at 30 Hz. Sampling movement between ticks produced 3,756 frames in each 60 fps export. Of 1,259 ticks with directional input, 1,209 contained two distinct pictures. Decode both editions at damage, pickup and key use to confirm that the final HUD agrees with the playable state.

Chapter 1 implementation references used for the port include [Susie's casting animation](https://github.com/TeamBlossomDevs/DeltaruneDecomp/blob/84eb52f0da1f3a7fcc6fed46881fa9003e0aa963/objects/obj_rudebuster_anim/Step_0.gml) and [the cell door event](https://github.com/TeamBlossomDevs/DeltaruneDecomp/blob/84eb52f0da1f3a7fcc6fed46881fa9003e0aa963/objects/obj_event_room/Step_0.gml).

## Pick the format from data

- Before pitching ideas, search the platform and collect the view count, length and channel of a few hundred recent fan shorts. Group them by format and compare medians. Pitches made without numbers were all rejected.
- In one snapshot of about 300 DELTARUNE shorts under three minutes, the medians were: songs with lyrics about 800K, battle animations about 560K, "what if" or "but it's X" about 250K, dialogue skits about 120K, and crossovers that drop the cast into another game about 4K. Re-measure before trusting these numbers; trends move.
- "DELTARUNE, but it's X" works as a series. Each episode keeps the frame (a handheld, a fighting game, an anime opening) and swaps the subject. Plan the next boss or opening as an episode with a title card.
- For an anime-opening remake, first search for openings that have already been remade with the game, and pick a popular one that has not.

## Pace for reading, not for length

- A story that hurries from walk to boss to win reads as rushed, even when every beat is present. Let each beat hold for its text at about 21 glyphs per second plus a hold, and put the cause on screen before each reaction.
- When the runtime has to shrink, cut whole beats (an extra attack, a flavour line, a heal) rather than speeding everything up. Keep the story beats (the walk, the reveal, the boss's own lines) and shorten the middle of the battle.
- Give a series episode a short title card ("EPISODE: <BOSS>") after the boot screen.
- On a small screen, draw battle sprites slightly smaller than the field sprites and leave visible room in the bullet box. A full-size cast pressed against the box left no space to read a dodge.

## Port the boss, then make it readable

- Port each attack's spawn pattern, speed and timing from the decompiled object code, and quote the native line that announces it. Then thin the bullets until they read at the target resolution, and say so in the notes.
- A bullet that touches the SOUL always causes a hurt flash and an HP drop. Plan the SOUL's path so near misses and hits both happen on purpose.
- Use the reward the game actually gives for the route shown. Sparing a boss and fighting him to defeat give different items, so check the event code for which flag gives which reward.
- In a fighting-game parody, keep the opponent's signature attacks from the boss fight (arrow volleys, shell pinball, the swing-down) and drop decoration that duplicates them. Every reaction still needs its cause on screen.
- After a knockout, let the boss return to his overworld form and react in character before the win screen. A body hanging in mid-air after the K.O. read as a bug.
- Frame both fighters whole during every beat that matters to both of them, including the post-K.O. reaction. A camera biased to one side clipped the other fighter off the edge.

## Music, Content ID and length

- Game music is the composer's work. Chiptune or MIDI arrangements of it still match Content ID, and the publisher claims them. Never describe an arrangement as original music in a hand-off.
- On YouTube, a vertical Short of one to three minutes with any active claim is blocked worldwide. Under 60 seconds it stays viewable, though the claimant may take the revenue. Long-form videos over three minutes, and horizontal videos, stay viewable with a monetise or track claim.
- So a Short that uses game or label music must be 59 seconds or less. Assert the limit in the story clock and check the encoded file's duration before delivering. To run longer, either write fully original music or publish as a different format.
- Replacing a boss theme with original music to keep the length was rejected: the audience expects that boss's theme. Prefer the theme in a 59-second cut.
- Do not dispute a claim on music you did use, and do not detune or retime a theme to slip past matching.

## Editions

- A longform edition gets its own 16:9 layout around the same game screen, not the vertical frame with bars.
- Split a long vertical cut into parts on the original's own scene changes, about a minute each. Re-encode each part for a frame-exact cut, with a short audio fade at both ends.
- If the source ends with a results screen, keep a few seconds of it after the ending.
- Discord attachments over 10 MB are dropped silently. Encode a review copy under that limit and keep the full-resolution master separately.

## Ori movement and quiet scenes

- Match the stride to distance traveled over terrain. Track a planted foot against a landmark in the final crop. Give Kris distinct takeoff, rise, descent and contact poses. A seated or compressed landing pose at the apex breaks the jump.
- Introduce Bash with a missed crossing, recovery and a small light. Look for a held target and aim arrow in the reference, then check both launch directions. Keep the incoming spell, knot and deck visible so the reversal explains how the route opens. The hold came from a gameplay still. The spell interaction and release were staged for the crossover.
- For a resting group, anchor hips and boots to the bank and retain the grass across the shoes. Stagger the actors’ gaze toward one passing subject. Check that the ground stays still while the water, hair and clouds move.
- At phone width, check the height of a capital letter as well as the dialogue box. Rewrap the line if the portrait or the action needs room.

## Champion Iris in Black 2

### Encounter and commands

- Keep the two DS screens visible. Susie climbs the center stairs and stops before Iris leaves the throne. Iris approaches head-on. Open dialogue when both are still. Time Susie’s Dark World portrait and `snd_txtsus` from the same glyph clock. Keep the Champion silhouettes, blue VS letters, starfield, flash and corresponding sound together.
- Keep the field animated behind the battlers. On the lower screen, switch from the C-Gear to battle commands. Show four moves, types and remaining PP. Close the board on confirmation. Drive move order, misses, HP, PP, items, switches and knockouts from the same replay. Match the recalled name to the outgoing partner and the send-out to the selected replacement after Shift.
- On the FIGHT and move boards, use `SELECT1` for cursor motion and `DECIDE2` for confirmation. Let the sound finish after the board closes. Check the three transients at 174.718, 175.238 and 175.354 seconds in the [Aspertia Gym capture](https://www.youtube.com/watch?v=q7NNzTu1jZM&t=174s). Check other menus separately. Redraws and narration need no keypress.
- For a field-view variation, check that only the active pair fights through each handoff. Test the dialogue position against both silhouettes and the speaking trainer over the whole line. Keep the box fixed until the page closes. Use the stair and lamp bases to check takeoff, landing and recall depth.

### Send-outs, attacks and registration

- Match the first hand throw and later offscreen throws separately, including the spin. The six Pokémon cries start one 30 Hz tick after opening. Aggron and Lapras move the field up to 12 DS pixels, Druddigon and Haxorus up to six. Hydreigon and Archeops stay airborne. Move the actors with the floor and keep the interface fixed. Align the [landing dust](https://www.youtube.com/watch?v=g5EWf3i5P8A&t=18s) to the feet, carry its fade through the next command and check the impact sound separately from the cry.
- The ball effect masked Flowery’s opening syllables. Start the full 2.921-second English call after that effect and hold the music down through the last word. Check the quietest syllable in the encode. Lancer and Queen use their own laughs once. Kris enters silently in this episode.
- Match the caster’s side and the recipient’s occlusion. The Iris edit follows Lapras through 103 frames at 30 Hz from the Electivire encounter, including the push-in, wave crest, retreat and camera reset. Pair moves with uninterrupted music-free battle sound and let effects finish independently of HP changes.
- Mirror Queen’s entire seated frame, including exhaust. Check Jarona’s blue flare and pollen through recovery. In this battle Susie casts from behind Kris for 28 ticks at 30 Hz. Release the seven-cel crescent at tick 10, leave a fading echo each tick and split into four diagonal pairs on contact. The platform chase uses its own release clock.
- After victory, show the statue descend and the stairs extend north. Susie climbs first, then Iris leads inside the Hall. Keep the tray fixed through all five placements. The second transient belongs to the same `BOWA1` cue. Space registrations 40 frames apart at 60 fps. Inspect the bottom row, the front-facing group and the final card in both editions.

## Animal Crossing exploration

- Check the school walk, idle, turns and first-frame foot clearance against the same Chapter 2 atlas. Save the compressed launch pose for the leap. Check Susie’s visible eyes again in the island profiles, walk, portraits and photograph.
- Start the requested recording at the destination. The island cut uses the New Horizons opening theme. Land on open terrain, give the party a reaction, then walk past a landmark before the first resident appears. Measure travel in character heights after subtracting camera movement.
- Face the actual landing point of fruit or a nest. Keep the fruit at the hand through the pickup and remove it from the same pocket when gifted. Stop before a resident answers. Use each speaker’s own portrait, writer and voice. Repeat the selected catchphrase in a later exchange.

## Dead Cells pursuit and portrait framing

The [pursuit project](../projects/dead-cells-pursuit/README.md) records the timing and framing checks for this episode.

- Keep the same doorpost and floor edge through the overhead statue interaction and side-view transition. Measure the first stride separately from room motion. Reveal the next setting at the passage and draw each follower and recharge meter once across the seam.
- Show why the jump needs a hook. Pause the room, trails and cooldowns during ACT selection. Check the SOUL, target description and reticle on integer frames. Keep the grip until release and the deck until the last foot leaves. Check the hook drop, scarf contact, apex and landing in order.
- Separate attack pose, projectile, contact and smoke. The first two casts allow 0.30 and 0.45 seconds after confirmation. The four late casts launch with their sound on the release frame. Check the first 80 ms of each hit against the score after retiming. For the cold open, compare frames and mixed samples with the main passage outside the fades.
- Measure flower size from visible petals, keep the center fixed and check the blade against the closed bud. Inspect the six-tick contact hold and one continuous arc to the next platform. The added bloom and pollen were staged. Flower sound slots 421 and 397, impact slot 371 and the directional hit frames remained unavailable. Leave those layers absent. The physical hit uses `punchmed` as a crossover choice. Bank membership alone cannot identify a runtime event.
- A fixed center crop clipped the gate reticle. Pan around the caster and target, draw dialogue in screen coordinates and check the longest ACT prompt. For this 20% zoom the visible gameplay band grew from 608 to 730 rows. Compare scene pixels against the corresponding in-game frame and verify that the master file and decoded audio stayed unchanged.


## Side-view platformer crossovers and boss raids

Lessons distilled from the two-episode *DELTARUNE × Hollow Knight* series — *Episode 1: Hornet Sentinel Pursuit* (`v1`–`v13`) and *Episode 2: Deep Shafts, Gray Focus, and the Mantis Lords* (`v1`–`v8`) — extending the [Dead Cells pursuit checks](../projects/dead-cells-pursuit/README.md) with the [Hollow Knight crossover verification kit](../projects/hollow-knight-crossover/README.md).

### Platformer sprite, chapter variant, crossover contour and HUD purity

- Keep 100% of party rendering in Chapter 5 side-view platformer form (`cast.py`, `party_gait.py`, `party_air.py`). Never mix turn-based RPG battle sprites (`spr_krisb_*`, `spr_susieb_*`, `spr_susie_rudebuster`, `spr_ralsei_battle_*`) into a side-view platformer room or boss fight; switching from 2D platformer form into turn-based battle poses mid-fight reads as a pasted asset swap.
- Never draw the turn-based RPG `TP` tension bar (`spr_tensionbar`, `spr_tplogo`) or Red-SOUL TP-grazing rings in side-view platformer mode. Use only canon platformer HUD elements: party HP cards on hurt events, host-game HUD (`HeroController.cs` `1/3` SOUL spell cost and `+0.11` SOUL nail gain), Susie's `RECHARGE` meter (`spr_rechargebar`), and the crossover partner's post-ACT `FOCUS` micro-gauge.
- Keep bareheaded Chapter 2+ Ralsei consistent across every actor sprite, HUD head icon, and dialogue face. Reject Chapter 1 hatted sprites (`spr_ralseib_*`, `spr_headralsei`) at asset-load and QA time.
- Never invent non-canon magic visuals (`spr_dw_church_statue_wings`), procedural `ImageDraw` hit circles/lines, or muddy low-alpha `Glow1` fog blobs. Use authentic native FX atlases with solid opaque interiors (`_crisp_vfx`, center alpha `255`), and wrap downscaled high-resolution vector characters, enemies, props, and spells in a 2-layer crossover contour (`1 px` dark-obsidian ink + `1 px` biome/faction rim) so vector art and `2×` `NEAREST` DELTARUNE pixel art share one visual world.

### Strict 1-to-1 ACT bijection, Pinch-First partner K-Action and frame-zero release

- Every Ralsei scarf grapple (`cast.hook`), Susie platform Rude Buster (`cast.platform_bolt`, rightward or leftward), and partner co-op maneuver requires its own explicit `ACT` freeze window (`0` un-ACTED hooks, bolts, or partner `ACT` skills).
- Hold every `ACT` window for `0.62–1.04 s` (never flash `0.28 s` truncated prompts) so the viewer clearly sees neutral press (`0..0.14 s` on `Kris`), SOUL target-jump, `1 px`-outlined rotating reticle lock, dual streaming arrows, `78%`-dark accent-bordered writer bar, and `100%` of the typed command description before unfreezing. Require the selected caster to settle in calm grounded `idle` before `ACT` opens, and launch on **Frame 0** (`<= 0.02 s` lag) upon unfreeze.
- When introducing co-op `ACT` control for the crossover partner (`K-Action` in luminous Silver-Gray `(222, 236, 255)` with mask badge and concentric focus ring), follow **Pinch-First progression**:
  1. Optional **~3 s Cold-Open Flash-Forward Teaser** (`0.00–3.05 s`): fade in from black (`0.24 s`), preview the signature `K-Action` selection (`~1.04 s`) and spell payoff, fade out to black (`0.32 s`), then fade into the chronological story at `3.05 s` (suppressing chronological dialogue and hurt HUD inside the teaser).
  2. **Act I (`R-Action` & `S-Action` only)**: let Susie and Ralsei handle early obstacles while the partner clears an opening trail hazard on their own (e.g. thorny briar + bouncing Geo deposit) to earn the party's trust.
  3. **Pinch Rescue & `~2.0–2.2 s` Mutual-Gaze Reaction Beat**: unlock the first `K-Action` (`>= 1.00 s` hold) only when the party is pinned down in an ambush with Susie's `RECHARGE` blinking empty; immediately after landing, pause for **`~2.0–2.2 s` in a centered face-to-face composition** (`Partner ->` on the left giving a small hop/salute, `<- Ralsei / Susie / Kris` turned left on the right) for the reaction dialogue before charging into full 4-teammate `K + S + R` co-op chains.

### Non-overlapping 4-party formation, non-stop pacing and frame-locked combat audio

- Keep the crossover partner **4th behind Ralsei** (`Kris -> Susie -> Ralsei -> Partner`, `>= 55 px` spacing) during shared corridors so the partner never overlaps Kris, and route forward partner `K-Action`s or waits along `dy >= 60–120 px` overhead arcs and elevated perches (`0` body-overlap frames across the entire export).
- Eliminate dead waiting: outside an intentional `~2 s` story mutual-gaze beat, keep per-actor stationary `idle` below `20%` of world time and cap single stationary `idle` waits at `<= 1.25 s` (arrive `0.05–0.35 s` before `ACT` freezes, fight incoming waves during fast elevator descents, open Void Gates and Acid Bridges in stride, and stay in active combat through the final frame).
- Never hold `slash_ready` or `plat_ready` as a waiting/running pose, and keep running combat hitstop `freeze_f = 0`. Use `RouteBuilder.run_attack_through` so running melee swings (`0.36 s`) start `-0.13 s` *before* enemy contact (`0.05 <= seg_age < 0.34 s` and `|dx| <= 36 px` at `hit_wt`, never swinging 1 s early in empty air) and immediately resume 6-cel distance-integrated `party_gait` running (`[245, 365] px/s`).
- Synchronize Chapter 5 platformer combat audio to those exact contact frames: pair Kris's ground/running slashes with pre-lead `snd_smallswing.wav` (`-0.12 s`) + `snd_punchmed.wav` (`0.3 ms` attack), mid-air spin cuts with pre-lead `snd_ultraswing.wav` (`-0.18 s`) + `snd_punchmed.wav`, parries with `snd_smallswing.wav` (`-0.10 s`) + `snd_parry_fast_nodelay.wav`, and Susie's axe cleaves with `snd_heavyswing.wav` (`-0.13 s`) + `snd_punchmed.wav`. Ban turn-based RPG critical whistles (`snd_criticalswing.wav`) on normal slashes.

### Host-game physics, subpixel pivot stability and seamless 2D Metroidvania maps

- In a sequel episode, continue directly from the previous episode's ending landmark (e.g. grounded at Episode 1's Iron Bench) rather than rehashing a sky-fall arrival, and traverse an unbroken 2D `(cam_x, cam_y)` Metroidvania world combining rightward corridors, deep vertical shaft descents (`>= 1,640 px`), right-to-left mine backtracks (`>= 1,450 px`, leftward `S-Action` & `hook_left`), and zig-zag wall-jump chutes.
- Port host-game movement constants faithfully (for *Hollow Knight* `HeroController.cs`: asymmetric jump gravity `G_FALL / G_RISE ≈ 1.44` with terminal fall velocity cap, strictly horizontal zero-gravity dashes `dy == 0, vy == 0` for `Shade Cloak` and `Crystal Heart`, `0.14 s` mid-air coil + strictly vertical `dx == 0` `Desolate Dive`, and constant-friction `Mantis Claw` wall-slides).
- Lock the Knight's horizontal pivot to each cel's white mask centroid (`head_dx_jitter <= 0.5 px`), loop only steady-run frames `run[3..7]` integrated over distance (`dy_span <= 2.5 px`, reserving `run[0..2]` crouch for takeoff), composite vector sprites at subpixel precision via `BICUBIC` affine transforms while keeping DELTARUNE sprites on integer `2× NEAREST` grids, and filter `(cam_x, cam_y)` with a 9-tap Gaussian `C^2` kernel.
- Blend 2D biome backdrops with continuous 320–360 px smoothstep weights (`max 1-frame RGB delta < 2.5`, zero 1-frame biome color pops). Never vertically `ImageOps.flip` room plates (which creates upside-down chandeliers and floating ceilings) or rotate `floor1.png` sideways for walls; build vertical shaft walls from upright `floor2.png` masonry + upright `column2.png` pillars + rounded stone cornice caps, alpha-feather surface transitions (`ash -> moss -> mine`), and ground platforms on `145 px` carved masonry bedrock.

### Uniform native-atlas scale, projectile orientation, enemy authenticity and canon boss voices

- Lock **one** uniform pixel ratio from each multi-sheet boss or partner's upright standing cel (`ratio = target_idle_h / native_idle_h`, e.g. `118 / 448` for Mantis Lords, `86 / 220` for Gruz Mother, `64 / 128` for the Knight) across every pose sheet (`max_px_err == 0`), without per-sheet `scale_h` normalization or rubber squash-and-stretch.
- **Verify every projectile's head/tip orientation, canon sprite, velocity-aligned trail, and contour cache key**:
  - Never key sprite/contour/VFX caches on `id(sp)` for temporary rotated, mirrored, or `Image.fromarray(...)` images — Python immediately recycles freed object addresses of the same `(w, h)` size and returns stale opposite-facing silhouettes (e.g. stamping a rightward `Shade Cloak` during a leftward dash); key caches by a deterministic pixel digest (`zlib.adler32(sp.tobytes())`, `sp.size`, `rim_rgb`).
  - Match each projectile and spell to its canonical sprite and travel vector: render upgraded `Shade Soul` as a pitch-black Void spirit core with blazing pure-white eyes leading forward (`+sign`) ahead of streaming Void tendrils (`-sign`); rotate single pointed darts (`Crystal Hunter` crystal needle) nose-first by `-degrees(atan2(dy, dx))` and bloom into multi-prong floor clusters only on ground impact; hurl enemy thrown weapons (`Husk Miner` curved pickaxe, never a straight `spike2.png` boomerang) along monotonic forward parabolic arcs; loft leftward and rightward `Rude Buster` bolts symmetrically above the floor tread and orient leftward detonations with `dir_x = -1`; orient vertical leap vs. dive wind cones in opposite directions (`-90°` up vs. `+90°` down); and drive boss boomerangs (`Mantis Lords` wall-perched on outer stone pillars) along full-return `sin(u * pi)` loops with motion-blur ghosts offset strictly along `-(vx, vy) / hypot(vx, vy)`.
- Isolate each atlas crop's primary connected component (`_clean_primary_component`) to strip 100% of neighboring sprite bleed, verify `BESTIARY_NATIVE_RIGHT` facing per species, never substitute wrong characters (such as 6-eyed Herrah for 2-horned Mantis Lords) or glue foreign props (`moth_feather.png`) onto flyers, and keep unidirectional upright cels on multi-frame bosses (`Gruz Mother`).
- Place enemies continuously in 2D world space or fly them in smoothly via `approach_from` (`0` on-screen pop-ins, `0` enemies glued to moving `elev_y`), vault cleanly `>= 40 px` over armored shells (`Glimback`) instead of clipping through them, apply `1.30 s` Newtonian knockback + gravity fall onto `floor_wy` (or spore burst for jellyfish/balloons) instead of `0.24 s` thin-air vanishings, and emit silver-white clash sparks on uninfected foes (`Mantis Warrior`, `Mantis Youth`, `Mantis Lords`).
- **Never borrow another boss's voice or impact clips**: ban `Hornet_*` and `false_knight_*` audio on Mantis Lords, Gruz Mother, or Knight spells. Extract and verify the exact scene-matched source `.ogg` clips from the host game's state machines (for Mantis Lords `Fungus2_15_boss` / `GG_Mantis_Lords_V`: `GG_mantis_lord_3_stand.ogg` `"DO-SA!!"` battle cry, `Mantis_Lords_Door_close.ogg`, `hero_unsheath.ogg`, `mantis_lord_down_slash/_impact.ogg`, `mantis_lord_horizontal_dash.ogg`, `mantis_lord_land_cage.ogg`, `ruin_shield_sentry_sword_2.ogg` spinning Blade Boomerang, and trimmed `Mantis_Lord_death_01..03.ogg` recoil cries; `big_fly_*` for Gruz Mother; `hollow_shade_fireball.ogg`, `hero_quake_spell_*`, `hero_shade_dash_2.ogg`, `hero_super_dash_*`, `hero_mantis_claw.ogg` for Knight abilities).

### Diegetic fourth-wall-free storytelling dialogue, From Now On BGM and multi-tier pincer raids

- **Never break the fourth wall in character dialogue**: portrait dialogue lines must never mention UI prompts or meta video-game vocabulary (`ACT`, `game`, `boss`/`bosses`, `HP`, `TP`, `UI`, `menu`, `button`, `cooldown`, `recharge`, `player`, `level`). Express partnership, pinches, and directional detours purely in-universe (`"Anyway, looks like this guy's helpin' us out!"`, `"Dammit - they boxed us in! I can't reach 'em!"`, `"Whoa, you moved right with Kris! Nice save!"`, `"He felt Kris's light! We're a real team now!"`, `"East tunnel's caved in! Left down the mine!"`, `"Three blades blockin' our way?! Bring it ON!"`).
- Hold every dialogue box for `>= 2.70 s` with **`>= 1.25 s` post-typing reading hold**, `>= 0.30 s` inter-line gap, ASCII-safe glyphs in `fnt_mainbig` / `fnt_main`, `0.00 s` `ACT` overlap, and 2-tick `scr_textsound` blips (`33.3 ms` at 60 Hz) strictly separated from 16-tick `lip_ticks`.
- Cue the main DELTARUNE pursuit/exploration BGM **`From Now On` (`from-now-on.mp3`)** strictly **after** starter-hazard contact (`15` damage popup + bareheaded overworld HP strip drop, `t_bgm > t_hit`) — do not fall back to `rude-buster.mp3` or `ruder_buster.mp3` in *Hollow Knight* crossovers — ducking during the Pinch Crisis and transitioning cleanly into the boss's canonical theme (`hornet_theme.mp3` or `sisters_of_battle.mp3`) on the boss challenge roar.
- Stage 4-hero vs. boss battles across wide (`>= 900–1,040 px`), multi-tier arenas (ground floor + elevated flanking ledges) with dynamic horizontal camera panning in both `1280×720` General and `1080×1920` Shorts (`730`-row band `y=596..1326`), maintaining `>= 330–420 px` mean party spread and `>= 60–80%` two-sided pincer flanking right through `90.00 s`.

## Multi-room pixel dance choreography

- Keep one continuous beat accumulator (`beat = (frame / fps - first_downbeat) * BPM / 60`, accumulating across tempo changes) across every room cut rather than restarting or rounding beat frame counts per room.
- Match planted foot, knee bend, kick extension, and recovery across the lead dancer, party members, and active dancing guests on the same beat while letting hair and cloth lag naturally. Inspect maximum left/right extensions and the frames immediately before, on, and after each room cut in the encoded video.
