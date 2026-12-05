# Susie Chose Kris as Her Starter Pokémon

A scripted 73.47-second film. A Pokémon logo on the school closet gets Susie to call dibs on “the tough one.” She follows Kris through the doorway, passes over Juniper’s three Poké Balls, and chooses Kris. Their first Route 1 encounter gives Kris a chance to try Compliment on Berdly.

**Approved template version — v3.** Start here when the premise calls for a school doorway that leads into another game's playable world. The school approach, portrait dialogue and recorded return can be reused together. Choose the action on the far side of the door from the new game's rules. [Maker skill](../../.agents/skills/deltarune-maker/SKILL.md) · [Revision record](#revision-record)

## Rebuild the two editions

Use Python 3.12 and FFmpeg with libx264, libx264rgb and AAC. The reference build used Python 3.12.16 and FFmpeg 9.0.2. Set `PACK_SOURCE` to a prepared episode folder containing `assets/` or to a companion object store containing the indexed files. Start at the studio root.

```sh
project=projects/pokemon-bw-starter
python3 -m venv /tmp/starter-env
source /tmp/starter-env/bin/activate
python3 -m pip install -r "$project/requirements.txt"
python3 asset-library/prepare.py --pack pokemon-bw-starter --source "$PACK_SOURCE" --output "$project/assets"
python3 asset-library/prepare.py --pack pokemon-bw-starter --output "$project/assets" --check
python3 "$project/audio.py"
python3 "$project/check_scene.py"
python3 "$project/render.py"
```

The mixer writes `mix.wav` and `out/audio-cues.json`. The renderer writes a lossless frame sequence in `out/native.mkv` and builds `out/shorts.mp4` (1080 × 1920) and `out/gameplay.mp4` (1536 × 1152) from that sequence. Both are 60 fps with identical stereo audio. Running the commands again replaces generated outputs in this project. [Approved export measurements](export.json)

## Reuse a scene

| Module | What to adapt |
| --- | --- |
| [world.py](world.py) | Change the door logo, dialogue and destination plate. Keep the approach aligned with the first recorded frame. The final landing cels share the camera movement with the replacement floor. |
| [dialogue.py](dialogue.py) | Pass a portrait expression and rows to `draw`. The same letter schedule drives the mouth and the text voice in [audio.py](audio.py). |
| [recall.py](recall.py) | Pass the elapsed time after the choice confirmation to `draw`. It stages the held ball, recall beam, close, pause and full-body laugh. |
| [battle.py](battle.py) and [dex.py](dex.py) | Follow the encounter from tall grass to the battle camera, touch menu, three shakes and registration. The DS screens alternate in a single 4:3 playfield. |
| [render.py](render.py) | `frame(seconds)` samples the film. `BATTLE_START` derives from the duration of the return and starter scene. The two editions share a clock and use nearest-neighbour scaling. |

Run `python3 projects/pokemon-bw-starter/check_scene.py` after mixing for a quick review before encoding. Rendering runs the picture check before capture and the cue check before muxing. The checks cover Susie’s front and side walk cycles, the recorded return through impact, and the order and duration of the recall sounds. Inspect the pose change at 14.07 s and the throw and laugh at 30–33 s in the encoded film. [Production lessons](../../docs/production-lessons.md#susie-at-the-school-closet)

## Start another episode from the template

1. Rebuild v3 above to establish the reference. Start a separate episode directory with the modules you need, a fresh README, the requirements and the ignore rules for local media. Write its English title and the action that identifies the destination game. Restore the relevant source assets and record the provenance of the new logo, room, UI and cues.
2. For a closet opening, edit `SCHOOLSPEECH` and `school_poses` together. Align the approach with the first frame of the recorded return. Replace the landing floor behind the recorded actors and check their first standing poses in the new room. If the premise begins elsewhere, choose the corresponding entrance and reference.
3. Write the destination scene on its own clock. In this episode `SCHOOL_END` anchors the room and `BATTLE_START` anchors the encounter. Edit `ROOM_SPEECH` or `OUTRO_SPEECH` in `world.py`. Each entry supplies the start, stop, rows and expression. The picture and mixer read that entry, including the music level under room dialogue. For instance, the first room line starts at local time 15.38, which is 0.38 s after landing. Place each page within its shot and leave a reading hold. Rebuild the mix after editing. The mixer checks that the last letter fits before the page closes. Replace the recall assertions with checks for the new interaction if its actions differ. Update the title, Shorts header and duration for the new premise.
4. Review each changed boundary in both encoded editions. Have a second reviewer check the matching reference, the new action and its sound. Write a fresh revision record and measure the new exports. The hashes in this directory identify the approved starter film. [Studio feedback loop](../../docs/workflow.md#turn-feedback-into-a-regression-check)

## Revision record

Times in the last column refer to the approved v3 cut. All four corrections were verified in the two exports indexed in [export.json](export.json).

| Reported problem | Source change | Evidence to check on reuse |
| --- | --- | --- |
| v1 reached the room before Susie's first line at 16 s. The logo had no reaction. | v2 put two voiced portrait pages at the door and paid off “Dibs on the tough one” when Susie looked past the starter balls at Kris. The hand cursor follows her choice. | At 2.13 s Susie turns to Kris. At 25.87 s she says “Found the tough one.” The cursor moves over Kris before the 28.22 s confirmation. The mouth and original voice follow the same glyph schedule. |
| v1's simulated fall changed speed and cropped the actors. | v2 widened the camera into the actual chapter 2 return, played its original sound, then revealed the bedroom behind the landing cels. | From 8.40 to 12.90 s, 270 consecutive lossless output frames matched the captured return. At 14.07 s the actors are standing in the room. Compare the direction, foot positions and edges across that join. [Picture check](check_scene.py) |
| v1 rushed from the choice into the Route 1 walk. | v2 showed Susie holding the ball, recalling Kris, waiting for the click and laughing. v3 placed the ball at the fingertip of her original pointing pose. | The beam starts at 30.32 s, the click lands at 30.95 s and the full 1.5 s laugh begins at 31.52 s. Inspect the hand at release again when Susie sends Kris out. [Recall](recall.py) · [Cue check](check_scene.py) |
| v2 switched to hair covering Susie's eyes after landing and during a grin. | v3 restored the chapter 2 walking families in both worlds, paired the original grin cels 1 and 34 and used the pointing pose for both ball actions. | Compare the first school frame, the landing and the first idle. The guard checks 24 front and side walk cels and the first 23 rows of three rest/talk pairs. A missing eye pixel fails with the affected pose. The native rear view and head-back laugh follow their own artwork. [Eye check](check_eyes.py) |

The v3 review compared 80 timestamps per encoded edition and included 25 close views of Susie. Both editions retained the v2 return and landing across 340 lossless frames and the same decoded stereo signal. The saved MP4s were played through muted. Audio verification used signal comparison. [Source references](#sources)

## Sources

DELTARUNE and its characters belong to Toby Fox and their respective creators. Pokémon Black and White is by GAME FREAK, with rights held by Nintendo, Creatures and GAME FREAK. The film uses original sprite and sound assets along with captured game imagery. The dialogue, selection of Kris, recall choreography and crossover battle are authored for this episode.

The [asset library](../../asset-library/README.md) indexes the private pack by hash. Each restored asset group has a source manifest. The original media stays in the local pack. Key references include the [closet return](https://deltarune.wiki/images/Kris_and_Susie_screenshot_entering_Dark_World.gif), [short return sound](https://www.youtube.com/watch?v=6bPd37cEVxI), [Route 1 encounter](https://www.youtube.com/watch?v=js9D2jG3Zag&t=25s), and [capture and registration](https://www.youtube.com/watch?v=MsAlLtz8bCM&t=20s).
