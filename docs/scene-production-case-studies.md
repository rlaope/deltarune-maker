# Scene production: lessons from three revisions

These notes describe decisions verified in the Castle Town Maker V12, Gerson rescue V14, Ralsei scarf V5, and scarf bloopers V2 production records. They complement the [production lessons](production-lessons.md) and [workflow](workflow.md). Version labels identify those production snapshots; they are not claims that every film or its source footage is distributed here.

The [Castle Town Maker project](../projects/castle-town-maker/) contains the runnable editor. Use the [asset library](../asset-library/) for shared asset preparation and provenance, and keep scene-specific timing in the project. Original game files and third-party video are not included by this document.

## 1. Reuse the correct action, not just the correct character

**What If Gerson Saved Monster Kid?** depends on the viewer recognizing an interruption of UNDERTALE's Monster Kid encounter. An Undertale shopkeeper portrait identifies Gerson, but does not supply the DELTARUNE battle pose needed for this scene. The later version uses Chapter 4 resources such as `spr_gerson_idle`, `spr_gerson_hair`, and `spr_gerson_laugh`, with `snd_txger` and `snd_gerlaugh` for his text and laugh. The original text voice and laugh are separate assets.

Several rejected approaches changed the meaning of the action: bringing Gerson in from the side made him look like a late arrival; adding him during the strike made his appearance look like the hit effect; rotating the wrong sprite or attaching a body to a spinning hammer did not read as the native action. Possessing a sprite sheet is not evidence that a chosen cel depicts the requested move.

V14 preserves the recorded FIGHT input, Ballet Shoes strike, hit sound, and whiteout. Gerson is already between the player and Monster Kid when the white lifts. Monster Kid stays in place. This makes the rescue legible without an invented sideways escape or extra hand-on-shoulder gesture. The staging is a crossover adaptation, not a claim that Gerson appears in the original encounter.

The [Gerson story clock](../projects/gerson-rescue/story.py) supplies the 30 fps timing; the recorded verification adds the reveal and final assembly offsets:

| Event | Frame / time |
| --- | --- |
| Recorded strike begins | 108 / 3.600 s |
| Last recorded prefix frame | 160 / 5.333 s |
| Gerson reveal begins / completes | 161 / 5.367 s → 179 / 5.967 s |
| Camera push begins / finishes | 199 / 6.633 s → 223 / 7.433 s |
| “Hi there, young'un.” starts / finishes typing | 7.467 s → 8.500 s |
| Line remains visible until | 10.167 s |
| Laugh and transition begin | 308 / 10.267 s |

The pause before the push lets the audience discover who took the hit. The close-up then supports the greeting. Moving the camera, revealing the rescuer, typing the line, and starting the punchline on one frame would remove those distinct beats.

## 2. A shot boundary and a music cue are separate decisions

The Gerson iterations explored a late video entry, a musical highlight, and a shortened ending. Those were separate editorial questions. Moving the picture's start to a spoken line does not imply that the music should start at the same source time. Selecting the right tune also does not establish that the chosen phrase supports the impact.

The final V14 choice is explicit: the supplied clip starts at source frame **0**, its own soundtrack starts at source time **0**, and both enter on Gerson's laugh. A ten-frame flash bridges the game into the face close-up. All **703 source frames, 0–702**, remain in order; the assembled film is **1,011 frames at 30 fps**. The first source frames play under the transition rather than being discarded. One sweat bead appears at source frame **25**, the first shoulder contact, and clears after frame **60**.

A reconstructed full Frisk body had been rejected as less convincing than the original face-only composite. The final edit returns to the tracked original pixel face and preserves the plate's body motion and occlusions. A foreground rope must cover the face when the rope passes in front; a fully hidden face should not be painted through an obstruction. The small sweat reaction works because it follows an observable contact.

Maintain separate fields for `shot_source_in`, `shot_source_out`, `music_source_in`, `music_timeline_start`, and `reaction_frame`. Do not derive all five from a single trim value. For a replacement cue, audition the lead-in, contact accent, and ending as a sequence. For a preserved source clip, verify its last frame as carefully as its first.

**Evidence precedence matters.** The Gerson folder retained detailed notes for an earlier “Hammer of Justice” cue. V14's actual `assemble.py` instead uses the supplied clip's soundtrack. Its `qa/timeline.json` verifies the restored range and reports tail-music correlation of at least **0.9997647**. A detailed abandoned analysis must not override the code and measurements for the selected edit.

## 3. Put the cause on screen before the reaction

**What If Ralsei's Scarf Doubled With Every Step?** has a rule the audience can test. In V5, the multiplier advances on planted-foot frames, not on arbitrary scene boundaries:

```text
30 fps foot contacts: 110, 642, 899, 1011, 1218, 1404,
                     1578, 1767, 1941, 2124, 2334
Displayed result:     ×2 through ×2048
```

The [scarf story clock](../projects/ralsei-scarf/story.py) records these events. The first contact at 3.667 s precedes Susie's “Did your scarf just grow?” at 4.400 s. The backward step precedes Ralsei's “Backwards counts too.” Lancer's failed bike, the handle catch, the tie, and the tow give the growing scarf a physical job. Later, “One tiny step!” precedes the last growth and Queen's wrapped-up reaction. The displayed multiplier expresses the fictional rule; the drawn cloth is not a surveyed proof of an exact 2,048-fold length.

Three visual corrections made that rule easier to read:

- A fixed-width four-digit multiplier left a large empty area beside small numbers. V5 uses the original bitmap digits with a black outline, starts `×2` at the first real contact, and checks the plate against the characters' feet.
- The previous camera jumped **22 px** around 45.60 s and **26 px** around 51.57 s. V5 holds a fixed pixel scale within each shot and uses intentional cuts at **47.18 s**, **57.55 s**, and **78.42 s** for the fork, café grouping, and castle view. A cut can explain new geography; an unexplained jump inside a pan looks like dropped motion.
- Queen's gait uses the original directional walk cels, fixed per-sheet anchors, and animation phase derived from distance traveled. Advancing the walk cycle while the character is stopped produces skating. The scarf uses Ralsei's native pink, consistent floor color, fold outlines, and one visibly connected strand from the Dojo into town.

Check the foot-contact frame and several frames on either side. A multiplier or ribbon that covers the landing hides the cause even if the timing number is correct.

## 4. Reuse footage to make a new joke, not merely a shorter copy

**What If Ralsei's Scarf Doubled With Every Step? — Bloopers** re-edits the original 27-second sketch as two fictional filming takes. The [blooper timeline](../projects/ralsei-scarf/bloopers/timeline.py) keeps source-frame mappings and dialogue intervals explicit. Fast setup portions lead into the catch and drag at their original speed.

Take 1 establishes the wheel catch at **7.77 s**, Ralsei's warning at **11.17 s**, Susie's release at **13.43 s**, and the drag/music stop at **14.30 s**. Susie then asks for another take without a bike. The Take 2 slate appears at **19.27 s**; “It's a motorcycle!” arrives at **23.47 s**, followed by the repeat drag cut at **25.20 s**.

The second take is funny because the instruction is clear, Lancer's distinction is recognizable, and the same consequence returns. The abrupt cut is part of the payoff. Applying a smooth dissolve to every transition would weaken that particular joke. Keep the clean reaction hold and the sound stop in the edit specification, rather than treating them as unused time.

## 5. A maker demonstration needs real state changes

**What If DELTARUNE Had an RPG Maker?** became clearer when the video reduced its operations to one brush drag, two character drags, one event script, and one playtest. Extra dialogs and repeated demonstrations made the cause harder to follow.

The Castle Town recording starts with Susie and no Ralsei. Dragging Ralsei from the Events palette shows a preview while the button is held; releasing adds one event. Moving an existing Susie event is a different operation. The capture checks that Ralsei is absent before and during the palette drag, that the preview is active, and that the drop adds exactly one instance. Test an occupied target as well as a valid tile, and ensure the temporary grid disappears when the gesture ends.

The edited Susie text is “Kris. I have legs, you know.” The event also contains a battle command. The playtest first shows Ralsei's “Oh! I like this spot, Kris.”, then Susie's saved line, then advances into the encounter. This connects the editor command to its visible result. Do not substitute a finished mockup for this chain of interactions.

Desktop styling was also a behavioral reference: tool palette, map, event commands, nested text dialog, and playtest remain distinct windows. Stacking dark modal backdrops dimmed the map twice and made it look like a web overlay. The revision retained inactive title bars without the black backdrops. Darker chrome, actual drag targets, and breathing room around the application were more useful than decorative panels.

The final landscape and Shorts show the same captured take. The Shorts active desktop is **1980×1242**, placed at **y=1138** on a **1980×3520** black canvas, with a white English title above. The landscape is **1980×1080** and includes more side scenery. The native **640×480** battle fits with sidebars instead of stretching to the wide field. These dimensions are specific to this approved composition, not a universal Shorts template.

## 6. Native transitions include timing and sound

A plausible filename was the wrong reference for the generic combat entry. The [pinned Chapter 1 encounter code](https://github.com/TeamBlossomDevs/DeltaruneDecomp/blob/84eb52f0da1f3a7fcc6fed46881fa9003e0aa963/objects/obj_encounterbasic/Step_0.gml) plays `snd_impact` at gain **0.7** and `snd_weaponpull_fast` at **0.8**, together on the tenth 30 Hz step. It then changes state, preventing repeated playback. The Susie-and-Lancer story encounter has a different entry; it is not interchangeable with this generic one-versus-one adaptation.

V10 had two independently visible defects: the dialogue disappeared and exposed a bright strip of map for one frame, then the transition's character/grid geometry changed when the encounter canvas took over. V11 faded the dialogue with the field and kept the battle geometry continuous. Across 96 decoded frames from 53.3–54.9 s, the largest average frame-luma change fell from **5.486 to 1.659**. Immediate reversals exceeding one luma unit in the 24-region diagnostic fell from **11 regional events to zero**. The later 55.315 s splice was checked separately. These measurements locate the defect; they do not replace viewing the motion.

V12 changed the audio only. At 48 kHz, the recorded Z cue is sample **2,570,453**; both native effects start at **2,586,453**, exactly 16,000 samples later. Rude Buster still starts from its beginning at sample **2,609,496**. Effect tails continue to **2,617,954**. Starting the effects and music together would erase the native preparation interval; cutting the tails at the music start would truncate the sound.

## 7. Record what the final file proves

The V12 checks used decoded output and encoded packet data, rather than accepting the render log alone:

| Check | Recorded V12 result |
| --- | --- |
| Both formats | 58.000 s, 60 fps, 3,480 video frames |
| Video versus V11 | Every video payload, PTS, DTS, and duration identical in both formats |
| AAC edit scope | 2,666 of 2,720 packets unchanged; 54 contiguous packets replaced; all timestamps unchanged |
| Pair audio | Identical AAC bytes in Shorts and landscape |
| New effects against native mixture | Correlation 0.998275 / 0.998232, left / right; best alignment at zero-sample lag |
| Music during effect overlap | After subtracting the predicted effect tail: correlation to V11 of 0.999572 / 0.999476 |
| Old immediate cue | Exact silence from 53.601104–53.834438 s |
| Peak / clipping | Absolute decoded peak 0.835502; zero full-scale samples |
| Decode | Both complete files decoded without errors |

For an overlapping cue, compare the mixture or subtract the known effect before judging music correlation. Comparing a music-only reference against music plus an impact gives a misleading failure. Packet identity establishes unchanged compressed content and timing; decoded AAC samples near a replaced section can still differ because of codec state.

Keep the source identifier, original hash, sprite origin, palette, native frame rate, and action name together. Reuse a proven face tracker, dialogue renderer, or gait anchor with that evidence. Reusing a familiar filename without its variant and timing is how the wrong Gerson or wrong entry sound returns.

For review, extract consecutive frames around contacts, reveals, and joins; test the actual editable UI; inspect both final crops; and play the final file through its ending with sound. Label waveform measurements as measured sync, not subjective listening. Copy approved media bytes into delivery and publishing paths, then verify their hashes. A later audio-only fix should not silently regenerate already approved picture.

## Checking a fresh editor recording

The browser can deliver a valid 58-second movie while the pictures drift from the event log. On a clean Chromium capture, CDP frame timestamps placed the visible battle about two seconds after its sound. The recorder now times incoming screenshots against its monotonic recording clock and checks the captured pixel dimensions. Verify the battle-trigger input, first fade frames, arena settling, and music onset together after changing browsers or capture settings. A correct frame count alone misses that offset. See the [recorder](../projects/castle-town-maker/capture/record.cjs).

## Ralsei series continuity

Use this production history before pitching another rule. Versions and delivery formats count as one episode. Durations below come from studio working cuts and delivery records. Channel publication and view counts have not been verified.

| Premise | Recorded cut | Distinguishing payoff |
| --- | --- | --- |
| Body size doubles | v2, 51.6 seconds | Castle Town gives way to space, then a doll. See the [showcase](../examples/ralsei-doubles/). |
| Number of Ralseis doubles | v3, 118 seconds | A physical crowd escalates into a black hole. See the [multiplication project](../projects/ralsei-multiplication/). |
| Body size halves | v3, about 70 seconds | The shrinking episode has its own delivery record. |
| Speed doubles | v6, 90 seconds | Movement speed supplies the escalation. |
| Weight doubles | v2, 86.2 seconds | Susie cannot lift Ralsei. The floor gives way in successive layers while his size stays constant. |
| Voice volume doubles | v2, 79 seconds | Each spoken line sends a stronger shockwave through the scene. |
| Ralsei becomes a cat | v5, 62.6 seconds | A viewer prompt led to a transformation, battle and dance. |
| Scarf length doubles each step | v5, 83 seconds | The tow line stretches to the castle towers. The [27-second blooper cut](../projects/ralsei-scarf/bloopers/) uses two failed takes. |

Three earlier pitches were declined: unlimited healing, a collection of equipment reactions, and randomized spells. When choosing the next premise, storyboard the action that changes the world and the character who has to deal with it. The weight and scarf episodes make that relationship visible in a single shot.
