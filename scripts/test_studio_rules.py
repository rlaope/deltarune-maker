#!/usr/bin/env python3
"""Unit tests for the studio SSOT rule deduplication, Markdown link, and asset manifest checker."""

import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from check_studio_rules import (
    BEGIN_MARKER,
    END_MARKER,
    STUDIO_ROOT,
    check_feedback_skill_deduplication,
    check_manifest_deduplication_and_purity,
    check_markdown_files,
    run_all_checks,
)


class StudioRuleDeduplicationTests(unittest.TestCase):
    def test_current_studio_passes(self):
        run_all_checks(STUDIO_ROOT)

    def test_rejects_duplicate_rule_paragraph_and_broken_link(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "asset-library").mkdir()
            (root / ".agents" / "skills" / "deltarune-maker" / "references").mkdir(parents=True)
            (root / "scripts").mkdir()

            dup_line = (
                "- Keep 100% of party rendering in Chapter 5 side-view platformer form and never mix turn-based RPG battle sprites into a boss fight."
            )
            (root / "AGENTS.md").write_text(f"# Policy\n\n{dup_line}\n", encoding="utf-8")
            (root / "README.md").write_text("# Studio\n\nSee [Policy](AGENTS.md#policy).\n", encoding="utf-8")
            (root / "docs" / "workflow.md").write_text("# Workflow\n", encoding="utf-8")
            (root / "docs" / "production-lessons.md").write_text(f"# Lessons\n\n{dup_line}\n", encoding="utf-8")
            (root / "asset-library" / "README.md").write_text("# Assets\n", encoding="utf-8")
            (root / ".agents" / "skills" / "deltarune-maker" / "SKILL.md").write_text("# Maker\n", encoding="utf-8")
            (root / "scripts" / "install_maker_skill.py").write_text("", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Duplicate rule paragraph"):
                check_markdown_files(root)

            (root / "docs" / "production-lessons.md").write_text(
                "# Lessons\n\nBroken [link](missing-file.md).\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "Broken relative link"):
                check_markdown_files(root)

    def test_rejects_orphan_reference_and_leaked_deltarune_tokens(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref = root / "feedback-route.md"
            ref.write_text("Managed Maker route block", encoding="utf-8")
            fb = root / "feedback-SKILL.md"
            fb.write_text(
                f"# Feedback\n\n{BEGIN_MARKER}\nManaged Maker route block\n{END_MARKER}\n\n"
                "- Duplicated rule mentioning spr_krisb_attack and snd_txtsus outside markers.\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicated outside managed Maker block"):
                check_feedback_skill_deduplication(fb, ref)

    def test_rejects_duplicate_or_banned_assets_in_crossover_pack(self):
        with TemporaryDirectory() as tmp:
            mf = Path(tmp) / "manifest.json"
            payload = {
                "schemaVersion": 1,
                "packs": {
                    "hollow-knight-crossover": {
                        "title": "Test",
                        "assets": [
                            {
                                "path": "sound/ruder_buster.mp3",
                                "sourcePath": "assets/sound/ruder_buster.mp3",
                                "sha256": "a" * 64,
                                "bytes": 123,
                            }
                        ],
                    }
                },
            }
            mf.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Banned/non-canon asset"):
                check_manifest_deduplication_and_purity(mf)

            payload["packs"]["hollow-knight-crossover"]["assets"] = [
                {"path": "sound/from-now-on.mp3", "sourcePath": "assets/sound/from-now-on.mp3", "sha256": "b" * 64, "bytes": 10},
                {"path": "sound/from-now-on.mp3", "sourcePath": "assets/sound/other.mp3", "sha256": "c" * 64, "bytes": 10},
            ]
            mf.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate destination path"):
                check_manifest_deduplication_and_purity(mf)


if __name__ == "__main__":
    unittest.main()
