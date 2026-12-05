---
name: deltarune-maker
description: Default studio workflow for DELTARUNE fan shorts, crossover videos, game scenes, Maker prototypes and their revisions. Use for 델타룬 팬영상·쇼츠·메이커 work, including follow-ups about Kris, Susie or Ralsei in an active creation. Start from the matching approved template and its regression checks.
---

# DELTARUNE Maker

## Start from the studio

Resolve this SKILL.md to its physical path before following relative links, including when installed through a symlink. The studio root is three directories up from the skill folder. If the skill was copied alone, locate the [studio checkout](https://github.com/rlaope/deltarune-maker) using its `asset-library/prepare.py` and `docs/production-lessons.md`. Use the current production workspace for edits and the studio for reusable sources. After resuming a chat or a context summary, recover the active episode, latest approved version and outstanding correction from its records.

1. Read the [studio instructions](../../../AGENTS.md), [workflow](../../../docs/workflow.md) and the relevant [production lessons](../../../docs/production-lessons.md). Open the [project index](../../../README.md#work-on-a-project) and the closest template README before storyboarding or selecting assets. Match the game version, scene and interaction. For ideas, draw on existing episodes and give a standalone English posting title. Begin production when requested.
2. Locate the approved export and source. In a revision inspect the reported moment and the frames immediately around it. Run the matching template check on the baseline. For new work reuse the specific scene module, native asset family and timing it already gets right. For a different game, establish its own interaction and timing from the requested reference. Use the [asset index](../../../asset-library/README.md) to find and verify the local pack.
3. Use the [feedback procedure](../../../docs/workflow.md#turn-feedback-into-a-regression-check) when a correction reveals a reusable failure. Record the failing moment, cause, change, and evidence. Add a check to the relevant render path when the failure is measurable. Demonstrate rejection of the old defect and acceptance of the fix. Put the episode result in its README and promote the transferable lesson to the studio. Retain scope, including the actor, chapter and moment it applies to.
4. For a film, use the installed `game-video-feedback-loop` for independent review and delivery when available. Continue at its review stage if the studio lookup is complete. Compare the encoded files at action boundaries, including dialogue, movement and audio. Follow the requested editions and local delivery instructions. Treat a request to push a reusable format separately from publication of the video.

## Find the closest working scene

- For the school closet return, a chapter 2 Susie walk or portrait, or a Black and White starter battle, open the [starter template and revision record](../../../projects/pokemon-bw-starter/README.md#revision-record). It contains the original return through impact, destination composite, synchronized dialogue, recall and laugh, and sequential DS screens. Restore the pack described there. Run `python3 projects/pokemon-bw-starter/check_eyes.py` for the actor check. After mixing run `python3 projects/pokemon-bw-starter/check_scene.py`. Use its return and actor modules independently in other crossovers. The Pokémon menu, duration and recall apply to that episode.
- For character placement, grid editing, dialogue events and playtesting, use [Castle Town Maker](../../../projects/castle-town-maker/README.md). For DS party boards and minigames, use [Deltarune Party](../../../projects/deltarune-party/README.md). The [case studies](../../../docs/scene-production-case-studies.md) cover rescue staging, scarf escalation and editor interactions.
- For a new premise, find the closest action in the studio index and sample the source game at the exact transition. Preserve native sprite origins, variant, facing and frame order across the cut. Pair each visible action with its own sound cue and verify the actual receiving screen at phone size.

The [feedback skill integration](references/feedback-route.md) is used by the installer to connect this workflow to an existing video feedback skill.
