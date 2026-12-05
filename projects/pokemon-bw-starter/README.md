# Susie Chose Kris as Her Starter Pokémon

A scripted 73.47-second film. A Pokémon logo on the school closet gets Susie to call dibs on “the tough one.” She follows Kris through the doorway, passes over Juniper’s three Poké Balls, and chooses Kris. Their first Route 1 encounter gives Kris a chance to try Compliment on Berdly.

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

## Sources

DELTARUNE and its characters belong to Toby Fox and their respective creators. Pokémon Black and White is by GAME FREAK, with rights held by Nintendo, Creatures and GAME FREAK. The film uses original sprite and sound assets along with captured game imagery. The dialogue, selection of Kris, recall choreography and crossover battle are authored for this episode.

The [asset library](../../asset-library/README.md) indexes the private pack by hash. Each restored asset group has a source manifest. The original media stays in the local pack. Key references include the [closet return](https://deltarune.wiki/images/Kris_and_Susie_screenshot_entering_Dark_World.gif), [short return sound](https://www.youtube.com/watch?v=6bPd37cEVxI), [Route 1 encounter](https://www.youtube.com/watch?v=js9D2jG3Zag&t=25s), and [capture and registration](https://www.youtube.com/watch?v=MsAlLtz8bCM&t=20s).
