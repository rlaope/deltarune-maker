<!-- omh:agent-instructions:begin -->
# Studio instructions

This is an English-language DELTARUNE fan creation studio. Keep these instructions as the canonical project policy for every agent. Read [the workflow](docs/workflow.md) and [the production lessons](docs/production-lessons.md) before producing or publishing an example. The [scene case studies and Ralsei series history](docs/scene-production-case-studies.md) record decisions from the Gerson, scarf, and Castle Town Maker edits.

Use the repository's `deltarune-maker` skill by default for DELTARUNE ideas, production, revisions and template work. Read it directly when the agent loads instructions from files. Choose the project whose interaction fits the request, then apply the feedback loop when a cut needs revision. The scope of this default is DELTARUNE studio work. [Maker skill](.agents/skills/deltarune-maker/SKILL.md) · [Feedback loop](docs/workflow.md#turn-feedback-into-a-regression-check)

## Verification

Choose checks for the files you actually change. For documentation, check relative links and consistency with the release catalog. For media, follow the playback, metadata, and byte comparison gates in the workflow. Report the checks performed and any unavailable verification honestly. A concept image or finished video does not establish a runnable game or editor.

## Assets and crossovers

Search the [asset library](asset-library/README.md) by resource or scene role and verify the local pack before sourcing the same cel or sound again. Read its provenance and use the ordered frame sequence and native origin recorded for that sprite.

Use official, original game assets for DELTARUNE and for every other game represented in a crossover. Preserve the recognizable sprites, portraits, fonts, voice blips, music, and sound effects appropriate to the scene. Keep untouched source copies and record any deliberate edits separately. Verify that a voice or effect belongs to the intended character and moment before using it. For normal Queen dialogue, run the [native Queen voice check](scripts/verify_queen_voice.py) on the actual source WAV and exported cue schedule before recording or mixing. The sound identifier in the speaker table is a selector. The runtime plays the separate sample described in the [production lessons](docs/production-lessons.md).

Record each asset's source game, creator or rights holder, source URL or extraction provenance, and relevant file or asset identifier. Keep those credits with the example. Credit alone does not grant redistribution rights; record available permission or usage terms and keep original asset bundles outside this public repository unless their redistribution is permitted. Label any generated supporting art as generated.

## Creative direction

- Give every proposed game idea and every delivered video a standalone English posting title.
- Build a readable setup, escalation, and payoff. Show the crossover's recognizable interaction early and give the audience time to understand it.
- Give each episode its own setup, turning point, and payoff. Recurring characters, mechanics, and assets can return in a new sequence of events.
- Build Mario Party DS episodes with the shared board, HUD, rules, and framing modules. Keep the episode script and minigame implementation separate. [Deltarune Party](projects/deltarune-party/README.md)
- Use a varied cast and character-specific behavior, dialogue, and sounds. Let the chosen premise determine the cast.
- Keep dialogue large enough for a phone and away from social platform overlays. Use portraits and the original dialogue style to identify speakers.
- Preserve the original game's visual and audio identity while adapting the interaction to the premise.

## Delivery and maintenance

Keep public documentation and example text in English. Preserve unrelated work and make the smallest change that fulfills the request. Store showcase descriptions and posters in Git and approved video files on Releases. Preserve approved media bytes when publishing or downloading; update the catalog from measured files.

Keep this policy in `AGENTS.md`. `CLAUDE.md` imports it. Do not duplicate it into tool-specific files or depend on a contributor's private directories, installed skills, or personal agent configuration.
<!-- omh:agent-instructions:end -->
