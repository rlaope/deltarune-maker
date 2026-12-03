# What If Gerson Saved Monster Kid?

Reusable recipes from the V14 fan edit: a stationary Gerson reveal, the original Frisk face tracker, and a small shoulder-contact sweat reaction. These are working compositing tools, not a complete exported film or a playable encounter. The recorded UNDERTALE attack, final dialogue/audio assembly, and third-party meme footage must be supplied separately.

See the [scene production case study](../../docs/scene-production-case-studies.md) for the final staging and rejected alternatives. UNDERTALE and DELTARUNE art and audio belong to Toby Fox and their respective creators. Source identifiers, hashes, and local-only asset status are recorded by the [asset library](../../asset-library/).

## Setup

Use Python 3.11 or later, FFmpeg and FFprobe on `PATH`. FFmpeg needs the `libx264`, AAC, and QuickTime Animation (`qtrle`) encoders. From the repository root:

```sh
python3 -m venv projects/gerson-rescue/.venv
projects/gerson-rescue/.venv/bin/python -m pip install -r projects/gerson-rescue/requirements.txt
python3 asset-library/prepare.py --pack gerson-monster-kid \
  --source /path/to/your/gerson-source-pack \
  --output projects/gerson-rescue/assets
python3 asset-library/prepare.py --pack gerson-monster-kid \
  --output projects/gerson-rescue/assets --check
```

The source root must match the manifest's production layout or contain the content-addressed `objects/sha256/` store documented by the asset library. The preparer checks every hash; it does not download missing game files. Assets, `.venv/`, caches, and `out/` are ignored by Git.

The commands below run from `projects/gerson-rescue/` with `.venv/bin/python`. Inputs may be absolute paths; the default asset and output locations are relative to the scripts, not your working directory.

## Render a rescue frame

Supply two **960×720 PNGs** in the original battle composition:

- `plate.png`: the battle frame whose lower dialogue/interface region will remain. The upper battle area (y=0 through 372) is cleared to black for the new staging.
- `kid.png`: a battle screenshot containing Monster Kid's narrow white sprite inside **x=378..557, y=153..371**. This is a full screenshot, not a transparent sprite cutout. The recipe extracts the near-white sprite in that region and leaves it at its original position.

```sh
.venv/bin/python rescue.py /path/to/plate.png /path/to/kid.png \
  --frame 0 --output out/reveal-wide.png
.venv/bin/python rescue.py /path/to/plate.png /path/to/kid.png \
  --frame 62 --output out/reveal-close.png
.venv/bin/python rescue.py /path/to/plate.png /path/to/kid.png \
  --frame 147 --output out/reveal-laugh.png
```

`--assets` can override `assets/deltarune-assets/`. It needs `gerson-pose.gif` and `gerson-laugh.gif`. `--frame` is a **reveal-local 30 fps** frame from 0 through 156, covering a 157-frame / 5.233-second branch. The camera holds through frame 37, pushes in at 38–62, and moves closer around the laugh at frame 147. The full edit places this branch after its recorded attack; these are not global film frame numbers.

The CLI writes one silent 960×720 PNG. The existing `Reveal` class can be imported to call `.frame(index)` repeatedly. It preserves Monster Kid's position, uses Gerson's native pose/laugh cels, and applies the camera crop. It does **not** add the original strike, white reveal fade, greeting text, voices, music, or the final flash. `story.py` records the timing constants for those surrounding beats.

## Track Frisk's face through the supplied clip

```sh
.venv/bin/python track.py /path/to/reference.webm out/edited.mp4
```

This tracker is authored for the supplied [“Gerson core” reference clip](https://www.youtube.com/shorts/paO9nMm6l4k): **703 frames, 30 fps, 9:16**, with an audio stream. Keep its embedded creator credits intact; the third-party clip is not bundled or licensed by this repository. The original working plate is **1080×1920**, with active picture at x=0..1079, y=564..1355. Coordinates in `TRACKS` use a 360×640 reference and scale with the supplied width. A different crop, timing, or clip needs new keyframes; this is not automatic face detection.

The prepared faces are `assets/frisk/front-0.png`, `right-0.png`, and `left-0.png`. The code crops the original face cels, scales them with nearest-neighbor sampling, and protects foreground ropes and character colors. Rear-facing or fully occluded positions remain in the source. It tracks the face only; it does not replace the body.

All 703 video frames are retained in order: **23.433 seconds of picture**. Audio is taken from the supplied clip and encoded to AAC, so its container duration may extend slightly beyond the video. Output is H.264, 30 fps, BT.709, at the source dimensions. The script checks the final decoded frame count before replacing the target file. A failed run can leave an ignored `.tmp.mp4` for diagnosis.

## Render the sweat overlay

```sh
.venv/bin/python sweat.py
ffprobe -v error -show_streams out/sweat.mov
```

This writes **`out/sweat.mov`**, a silent **48×84**, **30 fps**, **36-frame / 1.2-second** QuickTime Animation clip with alpha. Its local frame 0 corresponds to source frame **25**; frame 35 corresponds to source frame **60**. It is a small drawn reaction overlay, not a claimed original game sprite.

For the original 1080×1920 face composite, place the overlay at source frame 25. This example keeps the full clip and copies its existing audio:

```sh
ffmpeg -i out/edited.mp4 -i out/sweat.mov \
  -filter_complex "[1:v]setpts=PTS-STARTPTS+25/30/TB[bead];[0:v][bead]overlay=x='if(lt(t,0.86),763,767)':y='if(lt(t,0.86),905,915)':eof_action=pass:repeatlast=0[v]" \
  -map '[v]' -map 0:a:0 -c:v libx264 -crf 15 -pix_fmt yuv420p \
  -c:a copy out/edited-with-sweat.mp4
```

Those positions belong to this source plate. Retune them after changing its framing. The generated sweat clip alone has no placement offset or audio.

## Check a reuse

Run the prepared asset check, render wide/close/laugh frames, and inspect them at full size. For tracking, inspect contact and occlusion frames as a sequence, including source frames 25, 240–245, 344–373, and 541–576. Verify 703 output video frames, the source dimensions, and the full ending. For the alpha overlay, check 36 frames and ensure it disappears after its last frame. Then play the actual composite with sound; a passing image or waveform check alone is not a listening review.
