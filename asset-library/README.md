# Local asset library

The [asset manifest](manifest.json) identifies the files used to build, run, and reference studio projects. Each entry records the destination path, byte size, SHA-256, scene role, original resource or extraction, and rights status. Images carry their measured canvas dimensions. Sprites also carry facing, animation, and frame information where the production source identifies them.

| Pack ID | Contents |
| --- | --- |
| `castle-town-maker` | Castle Town editor terrain, characters, fonts, battle entrance and field, original music and sound, and desktop wallpaper. |
| `gerson-monster-kid` | Gerson poses and audio, Frisk directional cels, Monster Kid encounter and exit cels, and UNDERTALE font assets. |
| `ralsei-scarf` | Complete local assets for the 83-second renderer, including the Castle Town exterior, cast and portraits, bicycle cels, and original audio. |
| `ralsei-scarf-ng` | Complete original blooper camera inputs, three dialogue portraits and native audio, including five outtake-specific sounds. |
| `chapter-sprites` | Chapter 1 and 2 GameMaker sprites, sequence metadata, fonts and sounds, plus production room plates, music and Chapter 3 Knight poses. |
| `party-cast` | Directional Dark World party and Gerson cels, portraits, voices and treasure chest. See [character provenance](party-cast-provenance.md). |
| `jevil-ensemble` | Prepared performance cels, character variants, stage backgrounds and local extraction notes. |
| `castle-checkpoint` | Gate scenery, desk and paper props, directional walking and speaking pairs, bitmap font, music and voice samples. |
| `dance-cast` | Prepared dance sequences, source poses, Frisk walk cels, guest and party expressions, and room plates. |
| `party-minigame-cast` | Lancer, Flowery, Noelle and other prepared actor cels, portraits, text sounds, and font map. |
| `party-boo-cast` | Prepared party cels, shared movements, reaction poses, text voices and font used in the Boo Tag episode. |
| `photo-booth` | Prepared photo cels, dialogue faces, font and voices used in the group portrait production. |
| `elastic-kris` | Poses, props, attachment landmarks and timing maps for the Kris short. |
| `pokemon-bw-starter` | School closet return, Kris and Susie walk cycles, Susie's portraits and laugh, Pokémon starter selection, Route 1, Berdly battle, Pokédex, fonts, music and sound effects. [Episode and rebuild instructions](../projects/pokemon-bw-starter/README.md) |
| `hollow-knight-crossover` | Chapter 5 platformer party cels (bareheaded Ch.2+ Ralsei, Kris, Susie), `obj_plat_targethelper` co-op `ACT` reticles and SFX, *From Now On* pursuit music, Knight cels (`wall_cling`/`wall_jump`), native Hollow Knight VFX atlases, 22-species Hallownest Bestiary sheet, and 56 scene-matched Team Cherry `.ogg` boss, spell and biome audio clips (*Mantis Lords*, *Gruz Mother*, *Shade Soul*, *Desolate Dive*, *Crystal Heart*, *Shade Cloak*, *Geo*). [Series and verification kit](../projects/hollow-knight-crossover/README.md) |

## Prepare a checkout

Use Python 3.8 or newer from the repository root. `--source` accepts the production directory identified by `sourcePack` or a local companion asset checkout. The importer reads files locally and verifies the entire requested pack before installing new files.

```sh
python3 asset-library/prepare.py --list
python3 asset-library/prepare.py --find "gerson laugh"
python3 asset-library/prepare.py --pack castle-town-maker --find battle
python3 asset-library/prepare.py --pack castle-town-maker \
  --source /path/to/deltarune-maker-xp-v12 \
  --output projects/castle-town-maker/assets
python3 asset-library/prepare.py --pack castle-town-maker \
  --output projects/castle-town-maker/assets --check
```

For the scarf renderer, use `--pack ralsei-scarf` and `--output projects/ralsei-scarf/assets`. A second install preserves files that already match. A mismatch reports the affected path before new files are installed. Use an empty destination to compare a different local asset set.

## Companion object stores

The original studio packs are available in local asset-store commit `dff5bcc`. From the studio root, a sibling checkout can supply the editor directly.

```sh
python3 asset-library/prepare.py --pack castle-town-maker --source ../deltarune-maker-assets --output projects/castle-town-maker/assets
```

The starter pack is available in local asset-store commit `5ebeef3`. These commands restore the 106 files used by the episode and verify each file. Set `--source` to the `pokemon-bw-starter-v3` production directory to restore from its `assets/` folder.

```sh
python3 asset-library/prepare.py --pack pokemon-bw-starter --source ../deltarune-maker-assets --output projects/pokemon-bw-starter/assets
python3 asset-library/prepare.py --pack pokemon-bw-starter --output projects/pokemon-bw-starter/assets --check
python3 asset-library/prepare.py --pack pokemon-bw-starter --find "susie laugh"
```

In the restored pack, `world/actors.json` maps cels to their atlas rectangles and foot positions. `world/susie-sources.json` identifies the Chapter 2 walking frames in their original order. Each scene folder includes its own `sources.json`, and `audio/sources.json` records the DS sequence IDs.

For the two-episode *Hollow Knight* crossover pack, set `--source` to the Episode 2 production workspace (or a local object store) to restore or verify all runtime-checked DELTARUNE Chapter 4/5 and Team Cherry assets:

```sh
python3 asset-library/prepare.py --pack hollow-knight-crossover --find "mantis lord"
python3 asset-library/prepare.py --pack hollow-knight-crossover --find "from-now-on"
python3 asset-library/prepare.py --pack hollow-knight-crossover \
  --source /path/to/hollow-knight-ep2-v1 \
  --output /tmp/hk-crossover-assets
python3 asset-library/prepare.py --pack hollow-knight-crossover \
  --output /tmp/hk-crossover-assets --check
```

For a shared sprite shelf, choose `--pack chapter-sprites` and set `--output` to your project’s local asset directory. GameMaker sprite metadata supplies the animation frame order and origin.

The importer accepts this directory layout under `--source`.

```text
objects/sha256/<first two hex characters>/<remaining 62 hex characters>
```

Store the original file bytes at that path with any extension omitted. The same object can satisfy multiple records and packs. If the object is absent, the importer looks for the entry’s `sourcePath` relative to the selected source directory. The `path` field is relative to `--output` and preserves the application’s asset slots. Every source and installed file is checked against the same manifest bytes.

## Provenance and sharing

`local-only` means the studio has no redistribution permission recorded for the asset package. Keep game audio, artwork, fonts, and platform wallpaper in access-controlled local storage. A provenance link identifies the upstream game resource or capture used for the project. See the [studio asset policy](../AGENTS.md#assets-and-crossovers) before sharing assets outside the local production environment.
