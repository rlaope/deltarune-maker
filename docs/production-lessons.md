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
