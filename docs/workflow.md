# Working in the studio

Start with [AGENTS.md](../AGENTS.md), the shared creative and asset policy, the [showcase catalog](../examples/catalog.json), and the [production lessons](production-lessons.md) learned from rejected cuts. The published examples document finished videos; their pages identify the available artifacts. The studio image is a visual concept.

## Use your preferred agent

Open the repository as the agent's working directory. Its root instructions direct DELTARUNE tasks to the versioned Maker skill. Agents that load instructions from files can read the skill there. [Studio instructions](../AGENTS.md) · [Maker skill](../.agents/skills/deltarune-maker/SKILL.md)

| Agent | How project instructions load |
| --- | --- |
| Codex | Reads root `AGENTS.md` through its project instruction discovery. [Official documentation](https://developers.openai.com/codex/guides/agents-md). |
| Claude Code | Root `CLAUDE.md` imports `AGENTS.md` using `@AGENTS.md`. [Official documentation](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools). |
| Hermes Agent | Reads root `AGENTS.md` as project context. A local `.hermes.md`, `HERMES.md`, or `AGENTS.override.md` can take priority; check local overrides if instructions appear missing. [Official documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files). |
| Other tools | Explicitly attach or ask the agent to read `AGENTS.md` and this workflow before starting. |

A portable starting prompt for a new crossover

> Read AGENTS.md and the deltarune-maker skill. Review the existing projects. Propose a DELTARUNE crossover with an English posting title, a clear setup, escalation and payoff, and a source plan for the original assets from both games. Identify the project whose mechanics fit the premise.

### Use the skill from other Codex workspaces

For a user-level installation, run the installer once from the root of a permanent studio checkout. It links the versioned skill into `~/.codex/skills/deltarune-maker` by default and sets the user-level instruction to select it for DELTARUNE work. The link follows updates to the checkout. [Installer](../scripts/install_maker_skill.py)

```sh
python3 scripts/install_maker_skill.py
python3 scripts/install_maker_skill.py --check
```

The installer uses `CODEX_HOME` when set. Pass `--codex-home PATH` to select a specific Codex profile for either command. When the profile includes the game video feedback skill, its DELTARUNE route also points to the Maker workflow. The read-only `--check` verifies the installation and routing. Start a new chat to discover the installed skill.

## From premise to finished scene

1. **Write the beat sheet.** Name the title, premise, cast, recognizable player interaction, escalation, and ending. Choose the duration from the story and allow time for dialogue, reactions, and suspense.
2. **Prepare the source inventory.** Apply the asset policy in `AGENTS.md` to both sides of the crossover. Record source identifiers and credits before editing. Preserve original files, then work from copies.
3. **Build a readable first pass.** Establish the scene and interaction before speeding up. Give movement room, maintain camera continuity, and check collision behavior wherever the scene represents gameplay.
4. **Review picture and sound together.** Play the entire sequence. Check character voices, sound timing, dialogue readability, camera transitions, pacing, and the payoff. Preview the social crop with platform overlays in mind.
   For a project with a `story.py` clock, record the requested lines as `SPEC`, cause-before-reaction pairs as `ORDER`, and requested silences as `SILENT`, then run `python3 scripts/preflight_short.py <workspace>` before each preview and export. It fails on a missing or reordered line, a reaction before its cause, music inside a silence, a missing sound file, and a dialogue box under the platform caption area. Fix every failure before rendering.
5. **Approve and measure the final export.** Record its filename, SHA-256, dimensions, frame rate, duration, frame count, byte size and audio stream details. Play the saved file through the ending. Use muted playback and signal checks during automated review, and record separately whether someone listened. Verify each requested edition against its approved export. Keep the results with the production records.

## Turn feedback into a regression check

1. **Locate the failure.** Open the latest delivered cut and the original gameplay reference. Record the version, time range and action the viewer expected. For a discontinuity, step from the last frame of one shot into the first frame of the next. For a missing sound, find the corresponding visible event and locate the onset in the decoded audio.
2. **Give the edit a testable outcome.** Describe what should be visible or audible and what the viewer already accepted. In the starter episode the failure happened when the recorded landing switched to a walking sprite. The target was the same eye pattern on both sides of that cut and throughout the front and profile walk cycles. The recorded fall itself was already approved.
3. **Change the source and test the failure.** Fix the asset family, pose, action or cue at its source. When the defect is measurable, make the check fail on the rejected input and pass on the correction. Inspect the motion at normal speed too. Give a reviewer the relevant reference, times and candidate MP4s. Record their findings against the hashes of the actual files. After another edit, repeat the affected checks on the new files.
4. **Decide where the lesson belongs.** Keep the feedback, before/after times, acceptance criterion, check and outcome in the episode record. Put a reusable check beside the renderer that owns the behaviour. Add the transferable principle and a link to its evidence in the production lessons. Update the Maker skill when the lesson changes *how to choose or verify a scene*, then run `python3 scripts/check_studio_rules.py` so skill routes, internal relative links, and `asset-library/manifest.json` packs remain deduplicated and single-sourced. Record the asset family and frame order in the pack when they matter to a later restoration. A particular cast, cut length or cue offset belongs with the episode that established it.

For a camera-only edit, distinguish scene motion from screen-space dialogue. Compare the visible band and the actor and target positions in the encoded cut. Verify any unchanged master by SHA-256 and compare decoded sound with the approved audio. The [pursuit example](../projects/dead-cells-pursuit/README.md) shows how to keep portable measurements and test a deliberately broken crop. Keep private paths, raw captures and draft renders out of the shared example.

For a new record, use a row per correction with these fields. The starter episode provides a worked example. [Revision record](../projects/pokemon-bw-starter/README.md#revision-record) · [Production lessons](production-lessons.md)

| Feedback and previous version/time | Expected result and accepted behaviour | Source change | Evidence and candidate version | Status |
| --- | --- | --- | --- | --- |
| What looked or sounded wrong? | What should happen at the join? | Which asset, event or line changed? | Which reference, time, check and export hash support the result? | Verified or pending, with reason |

## Publish an example

Create `examples/<slug>/README.md` with its English title, premise, short scene description, source credits, and links to the finished videos. Use a frame from the approved video for the poster and record the source video and frame time in production records. Keep exact export metadata in [catalog.json](../examples/catalog.json), following its existing structure.

Upload approved MP4 files to the project's GitHub Releases and link those assets from the example page and catalog. Copy the approved files without transcoding. Download the uploaded assets and compare their SHA-256 values with the approved exports; matching hashes establish that publication preserved the bytes. Verify the published links and open each downloaded file for playback.

Commit documentation, catalog updates, and posters. Keep large production caches and original game asset bundles out of the showcase commit. A concept, a finished video, and reproducible production source are distinct artifacts; describe only what is actually included. If source is added later, record its tool versions, source inventory, actual regeneration command, and export verification procedure alongside it.

For an update to an existing work, point the showcase to the latest approved version after its upload, download, hash comparison, and playback succeed. Preserve the source needed to reproduce that version before cleaning up superseded delivery files. Leave other works untouched.
