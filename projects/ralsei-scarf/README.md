# What If Ralsei’s Scarf Doubled With Every Step?

This Castle Town short runs for 83 seconds. Eleven footfalls take the scarf from ×1 to ×2048. The scarf follows Ralsei's collar, slides across the floor, and catches the bicycle as the rest of the cast reacts. The story, character paths, and sound cues use a common 30 fps clock.

## Restore and render

From the studio repository root, with the local asset store in a sibling checkout:

```sh
python3 asset-library/prepare.py --pack ralsei-scarf --source ../deltarune-maker-assets --output projects/ralsei-scarf/assets
cd projects/ralsei-scarf
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python audio.py
python render.py
```

Install FFmpeg and ffprobe on the command path. The renderer writes the native scene to `out/shorts-scene.mkv`, the sound mix to `out/mix.wav`, and the 2160 × 3840, 60 fps portrait export to `out/shorts-v5.mp4`. For a timing pass, run `python render.py pixels` and inspect the native scene before running `python render.py encode`.

## Reuse a scene

- [Story clock](story.py) holds the dialogue, footfalls and reaction beats. Set the joke's timing here first.
- [Scene renderer](visual.py) draws the original directional cels, scarf path, Queen's walking route, and dialogue box. Call `portrait_frame(seconds)` to inspect a beat.
- [Sound mixer](audio.py) pairs native voice samples with visible typewriter glyphs and places movement sounds on the story clock.
- [Blooper cut](bloopers/render.py) and [timeline](bloopers/timeline.py) re-render two takes from the earlier scarf sketch with their own title slates, source-frame cuts, dialogue and native audio. The original scene camera lives in `bloopers/original/`.

To rebuild the 27-second outtake, run the following from the studio repository root with the same Python dependencies. `--preview` renders the sound mix and a contact sheet with frames from both takes. Omit the flag to export the portrait MP4.

```sh
python3 asset-library/prepare.py --pack ralsei-scarf-ng --source ../deltarune-maker-assets --output projects/ralsei-scarf/bloopers/assets
python3 projects/ralsei-scarf/bloopers/render.py --preview
```

See the [scene notes](../../docs/scene-production-case-studies.md) for the timing and readability changes that survived review.
