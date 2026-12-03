# What If DELTARUNE Had an RPG Maker?

Castle Town Maker is a playable fan editor and the source for its 58-second showcase. Paint three map layers, place Ralsei and Susie, write dialogue, attach a Susie encounter, and run the saved map in the same window.

## Import the local assets

From the repository root, point the importer at a locally prepared Castle Town Maker asset source. The [asset manifest](../../asset-library/manifest.json) records the files and provenance. The importer verifies and copies the local files into the ignored `assets/` directory.

```bash
python3 asset-library/prepare.py --pack castle-town-maker \
  --source /path/to/local-maker-production \
  --output projects/castle-town-maker/assets
python3 asset-library/prepare.py --pack castle-town-maker \
  --output projects/castle-town-maker/assets --check
```

The editor uses DELTARUNE graphics, writing sounds, music, and sound effects by Toby Fox and the DELTARUNE team. The original asset bundle stays local.

## Run the editor

Node.js 22 or newer runs the local server. Open `http://127.0.0.1:18653/` in a current Chromium browser.

```bash
cd projects/castle-town-maker
npm start
```

- A fresh browser opens the starter map with Susie. Press **F8** to open the Events palette, drag Ralsei to an empty floor tile, and double-click an event to edit its dialogue. **Battle: Susie** appends the encounter after Show Text.
- **F5**, **F6**, and **F7** select the terrain layers. Use the toolbar or Edit menu to undo and redo. **Ctrl/⌘+S** saves to browser storage. File → Export Map saves a JSON copy.
- **F12** starts playtest. Use the arrow keys to move, **Z** to talk or advance text, and **Esc** to return. Use `/?demo=1` in a fresh browser context for a map with both dialogues and the encounter wired. Existing saves take precedence over the preset.
- In the demo, move left twice and up once from the starting tile, then press **Z** for Ralsei. Close that dialogue, walk down, right four times, then up. Press **Z** for Susie and again after her line finishes to enter battle.

## Record and export the showcase

Leave the server running. In a second terminal in this project directory, install the pinned Playwright dependency and its matching Chromium build. Install FFmpeg with H.264, AAC, and `loudnorm` support, and put it on `PATH`. [Playwright browser setup](https://playwright.dev/docs/browsers)

```bash
npm ci
export PLAYWRIGHT_BROWSERS_PATH="$PWD/.browsers"
npx playwright install chromium
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r capture/requirements.txt
npm run capture
python capture/export.py
```

The recording drives actual mouse and keyboard input in a fresh browser. It verifies Ralsei's tile placement, both dialogues, the saved battle command, the 640×480 encounter, and the two native effects at step 10 before Rude Buster at step 24. The export reconstructs audio from the captured cue clock and writes `out/gameplay.mp4` (1980×1080) and `out/shorts.mp4` (1980×3520), both at 60 fps with 48 kHz stereo AAC. The title uses a portable Pillow font by default. Set `MAKER_TITLE_FONT` to a local TrueType font file to choose the title face.

Set `MAKER_PORT` in both terminals to use a different local port. `MAKER_URL` can point the recorder at another local instance serving the same starter map. Fresh recordings and exports stay under the ignored `out/` directory.

The project was exercised with Node.js 26.7, Playwright 1.62.1 and its Chromium build, Python 3.14, and FFmpeg 9.0.2.

Inspect both finished files before publishing a new capture.

```bash
ffprobe -v error -show_streams -show_format out/gameplay.mp4
ffprobe -v error -show_streams -show_format out/shorts.mp4
ffmpeg -v error -i out/gameplay.mp4 -f null -
ffmpeg -v error -i out/shorts.mp4 -f null -
```
