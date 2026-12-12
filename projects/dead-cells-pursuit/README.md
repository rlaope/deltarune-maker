# DELTARUNE × Dead Cells — You Picked the Wrong Fight

This is the revision record and verification kit for the 92-second pursuit film. The party chases the Beheaded, crosses the spike pit and finds the gate locked behind them. The game footage, assets and private renderer stay in the production workspace.

## Revision record

| Feedback | Change in the approved cut | How to check |
| --- | --- | --- |
| The opening needed a reason to keep watching. | Start on the fourth grip. Lift 110 frames from 50.90 s, fire at 0.60 s and return to school at 3.67 s. Copy the same mix and fade only at the edges. | [Opening clock](evidence/teaser.json). Compare source frames and audio samples outside the fades in the local renderer. |
| The crossing left too much time to recover. | Between 45.07 and 55.07 s, replace four selections and three hooks with eight selections and six hooks. Both jumpers use each grip. Five decks collapse behind them. | [Contact report](evidence/relay-check.json) and [input and sound times](evidence/relay-sync.json). Check contact before release and the final foot leaving each deck in motion. |
| The repeated spell felt late. | Keep 0.30 s and 0.45 s of anticipation on the first two casts. For the two relay shots, chain and lift, launch on ACT release. Projectile flight still takes time. | [Selected audio cues](evidence/audio-cues.json) and [chain and lift](evidence/field-acts.json). Test a one-frame change in each delay. |
| The portrait image had too much black space. | V13 increases the gameplay band from 608 to 730 rows. Show 533 of 640 source columns. Keep dialogue on its original screen layer. At 45.53 s pan to source column 60 so the first gate reticle fits. | [Measured exports and SHA-256](evidence/framing.json). Inspect the longest ACT hint, the lift and the final standoff on a phone. |

The measurements describe this cut. For another scene, measure its own framing, target bounds, action order and cue times. The [production lessons](../../docs/production-lessons.md#dead-cells-pursuit-and-portrait-framing) cover combat, flower staging and the missing asset references.

## Verify the record

From this directory, run the timing check with Python 3.9 or later. The fixture includes 36 selected cue names and times from the final mix schedule. The tests alter copies in memory to catch mistimed shots, missing support and other regressions.

```sh
python3 check_timing.py
python3 test_timing.py
```

The framing check needs NumPy, Pillow 9.1 or later, FFmpeg and ffprobe. Its tests use a synthetic texture and reject the earlier 608-row layout, a stretched frame and a centered crop that clips the gate.

```sh
python3 test_framing.py
```

## Verify the production files

With the original production workspace available, set `WORKSPACE` to the episode directory. Regenerate its QA reports before comparing a new cut. The first command reads the workspace reports. The second measures seven frames from the encoded files and checks the approved landscape hash and both decoded audio streams.

```sh
python3 check_timing.py "$WORKSPACE"
python3 check_framing.py "$WORKSPACE/out/general.mp4" "$WORKSPACE/out/shorts.mp4"
```

These checks cover the recorded timing and the specific V13 portrait revision. They cannot establish perceived difficulty, prove the origin of an effect or replace full playback and listening. Record new expectations separately if the master or the mix is intentionally revised.
