# Deltarune Maker

A fan studio for DELTARUNE game experiments and short films.

[Showcase](#showcase) · [Maker skill](.agents/skills/deltarune-maker/SKILL.md) · [Production workflow](docs/workflow.md) · [Agent instructions](AGENTS.md)

![A black desktop room editor with Castle Town, a sprite grid, and an animation timeline](docs/studio-concept.png)

*Studio concept using original DELTARUNE sprites and Castle Town tiles from a [pinned game asset extraction](https://github.com/TeamBlossomDevs/DeltaruneDecomp_beta/tree/154f9a97b8f18fa6974e917c4c4e774bde6b7eba).*

## Showcase

| Example | Frame from the video | Original MP4 |
| --- | --- | --- |
| [Jevil in Geometry Dash](examples/jevil-dash/) | <img src="examples/jevil-dash/poster.jpg" width="120" alt="Jevil Geometry Dash gameplay"> | [Vertical](https://github.com/rlaope/deltarune-maker/releases/download/showcase-v1/jevil-dash-short-v2.mp4) · [Gameplay](https://github.com/rlaope/deltarune-maker/releases/download/showcase-v1/jevil-dash-gameplay-v2.mp4) |
| [Five Nights at Spamton's](examples/five-nights-at-spamtons/) | <img src="examples/five-nights-at-spamtons/poster.jpg" width="120" alt="Five Nights at Spamton's security camera"> | [Download](https://github.com/rlaope/deltarune-maker/releases/download/showcase-v1/five-nights-at-spamtons-v4.mp4) |
| [What If Ralsei Kept Doubling in Size?](examples/ralsei-doubles/) | <img src="examples/ralsei-doubles/poster.jpg" width="120" alt="Ralsei growing in Castle Town"> | [Download](https://github.com/rlaope/deltarune-maker/releases/download/showcase-v1/ralsei-doubles-v2.mp4) |

The [showcase release](https://github.com/rlaope/deltarune-maker/releases/tag/showcase-v1) holds the original delivery files. The [video catalog](examples/catalog.json) records each export's format and SHA-256.

Download the four MP4s to one folder, then run `python3 scripts/verify_showcase.py /path/to/downloads` from the repository root to check that they match the catalog.

## Work on a project

Open the repository root in Claude Code, Codex or Hermes Agent. The studio instructions select `deltarune-maker` by default for DELTARUNE work. Choose a project below by the interaction you want to stage. When revising a film, start from its approved export and record the change against the affected shot. [Agent setup](docs/workflow.md#use-your-preferred-agent) · [Feedback loop](docs/workflow.md#turn-feedback-into-a-regression-check)

| Studio project | What you can reuse |
| --- | --- |
| [Hollow Knight 2D Metroidvania & Co-Op ACT](projects/hollow-knight-crossover/) | Stage a two-episode side-view platformer and 2D Metroidvania descent with a 3-second Cold-Open `K-Action` hook, Pinch-First Silver-Gray partner `ACT`, `2.15 s` mutual-gaze reaction beat, `From Now On` pursuit score, canon boss `.ogg` voices, and diegetic storytelling checks. |
| [Dead Cells pursuit](projects/dead-cells-pursuit/) | Check hook and spell timing, a cold open and a portrait camera change against approved measurements. |
| [Susie Chose Kris as Her Starter Pokémon](projects/pokemon-bw-starter/) | Reuse the school closet entrance, synchronized portrait dialogue, starter recall and DS battle in a two-edition film renderer. |
| [Castle Town Maker](projects/castle-town-maker/) | Place Ralsei and Susie on the tile grid, edit dialogue, play as Kris, and trigger Susie's battle. Includes the recorded input sequence and export tools. |
| [Gerson's rescue](projects/gerson-rescue/) | Stage the post-strike reveal, frame Gerson's laugh, and track Frisk's original face cels onto a supplied moving shot. |
| [Ralsei's scarf](projects/ralsei-scarf/) | Render the 83-second film, edit its character and sound cues, or reuse the 27-second blooper timeline. |

The [asset library](asset-library/) lists the local packs and shows how to restore the verified sprite frames, fonts, dialogue sounds and music into a fresh checkout.

[Deltarune Party](projects/deltarune-party/README.md) includes the shared Mario Party DS Shorts renderer and the Boo Tag, Soap Surfers, and [Fast Food Frenzy](projects/deltarune-party/episodes/fast-food-frenzy/README.md) production episodes.

[Kris & Susie: Queen’s Inside Story](projects/queens-inside-story/README.md) is a playable Nintendo DS-style boss encounter with editable scene data and a Shorts renderer.

[What If Ralsei Kept Multiplying?](projects/ralsei-multiplication/README.md) contains the 118-second fan film's story clock, physical crowd simulation, native-voice mixer, and portrait/landscape renderer. Prepared original game assets stay in a private workspace; the project records the approved exports and commands for reproducing the film.

[Scene production case studies](docs/scene-production-case-studies.md) records the Gerson rescue, Ralsei scarf and blooper edits, and Castle Town Maker: native assets, readable causes and reactions, camera cuts, separate music cues, real editor interactions, and measured V12 verification.

For new crossovers, use original game assets from each franchise and credit their sources in the example page.

Each folder under `examples/` pairs a finished video with a frame and its project notes. Keep English titles, documentation, issues, and commits together with the work.

**What If Lancer Was in Mario Kart?** is a future experiment.

An unofficial fan project. DELTARUNE and its characters belong to Toby Fox and their respective creators.
