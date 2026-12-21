#!/usr/bin/env python3
"""Verify single-source-of-truth (SSOT) rule deduplication, relative Markdown links, and asset pack purity."""

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys

STUDIO_ROOT = Path(__file__).resolve().parents[1]
BEGIN_MARKER = "<!-- deltarune-maker:begin -->"
END_MARKER = "<!-- deltarune-maker:end -->"

# DELTARUNE-specific internal asset/module tokens that belong ONLY inside Maker or its managed feedback-route block:
DELTARUNE_INTERNAL_TOKENS = (
    "spr_krisb_",
    "spr_susieb_",
    "spr_ralsei_battle_",
    "spr_ralseib_",
    "spr_headralsei",
    "spr_tensionbar",
    "spr_rechargebar",
    "cast.platform_bolt",
    "party_gait.py",
    "snd_txtsus",
    "snd_txtral",
    "fnt_mainbig",
)

# Banned assets that must never enter the canon `hollow-knight-crossover` platformer pack:
HK_PACK_BANNED_SUBSTRINGS = (
    "spr_krisb_",
    "spr_susieb_",
    "spr_ralsei_battle_",
    "spr_ralseib_",
    "spr_headralsei.",
    "spr_headralsei/",
    "spr_tpbar",
    "spr_tensionbar",
    "ruder_buster.mp3",
    "rude-buster.mp3",
    "snd_criticalswing.wav",
    "hornet_fight_",
    "hornet_ground_land",
    "hornet_wall_land",
    "false_knight_",
    "deadcells/",
    "acnh-logo",
)

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)


def slugify_heading(title: str) -> str:
    clean = re.sub(r"`([^`]*)`", r"\1", title)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    clean = re.sub(r"[^\w\s-]", "", clean.lower())
    return re.sub(r"[\s]+", "-", clean.strip())


def norm_rule_line(line: str) -> str:
    s = re.sub(r"`([^`]*)`", r"\1", line)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def check_markdown_files(root: Path):
    md_files = sorted(
        p for p in root.rglob("*.md")
        if ".git" not in p.parts and "node_modules" not in p.parts
    )
    if not md_files:
        raise ValueError(f"No Markdown files found under {root}")

    # 1. Check every internal relative link and optional #heading anchor across all studio Markdown files
    heading_cache = {}
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        heading_cache[md.resolve()] = {slugify_heading(m.group(2)) for m in HEADING_RE.finditer(text)}

    for md in md_files:
        # Ignore fenced code blocks when scanning links
        stripped = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.DOTALL)
        for raw_target in LINK_RE.findall(stripped):
            target = raw_target.strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            path_part, _, anchor = target.partition("#")
            target_file = md.resolve() if not path_part else (md.parent / path_part).resolve()
            if not target_file.exists():
                raise ValueError(f"Broken relative link in {md.relative_to(root)}: {raw_target!r} -> {target_file}")
            if anchor and target_file.is_file() and target_file.suffix.lower() == ".md":
                slugs = heading_cache.get(target_file)
                if slugs is None:
                    slugs = {slugify_heading(m.group(2)) for m in HEADING_RE.finditer(target_file.read_text(encoding="utf-8"))}
                    heading_cache[target_file] = slugs
                if anchor.lower() not in slugs:
                    raise ValueError(
                        f"Broken heading anchor in {md.relative_to(root)}: {raw_target!r} (#{anchor} not in {target_file.relative_to(root)})"
                    )

    # 2. Check for duplicate rule bullets/paragraphs (>= 90 chars) within or across core rule & lesson docs
    core_docs = [
        root / "AGENTS.md",
        root / "README.md",
        root / "docs" / "workflow.md",
        root / "docs" / "production-lessons.md",
        root / "asset-library" / "README.md",
        root / ".agents" / "skills" / "deltarune-maker" / "SKILL.md",
    ]
    seen_paragraphs = {}
    for doc in core_docs:
        if not doc.is_file():
            continue
        rel = doc.relative_to(root).as_posix()
        seen_headings = set()
        for m in HEADING_RE.finditer(doc.read_text(encoding="utf-8")):
            h_key = (len(m.group(1)), m.group(2).strip().lower())
            if h_key in seen_headings:
                raise ValueError(f"Duplicate heading {m.group(2)!r} inside {rel}")
            seen_headings.add(h_key)

        for raw_line in doc.read_text(encoding="utf-8").splitlines():
            stripped_l = raw_line.strip()
            if not stripped_l or stripped_l.startswith(("#", "|", "```", "<!--", ">")):
                continue
            normed = norm_rule_line(stripped_l)
            if len(normed) >= 90:
                prev_loc = seen_paragraphs.get(normed)
                if prev_loc is not None:
                    raise ValueError(f"Duplicate rule paragraph across {prev_loc} and {rel}: {stripped_l[:100]!r}...")
                seen_paragraphs[normed] = rel

    # 3. Verify no orphan/unreferenced rule files sit under .agents/skills/deltarune-maker/references/
    ref_dir = root / ".agents" / "skills" / "deltarune-maker" / "references"
    if ref_dir.is_dir():
        skill_txt = (root / ".agents" / "skills" / "deltarune-maker" / "SKILL.md").read_text(encoding="utf-8")
        inst_txt = (root / "scripts" / "install_maker_skill.py").read_text(encoding="utf-8")
        for ref_file in sorted(ref_dir.iterdir()):
            if ref_file.is_file() and not ref_file.name.startswith("."):
                if ref_file.name not in skill_txt and ref_file.name not in inst_txt:
                    raise ValueError(
                        f"Orphan duplicate rule file in references/: {ref_file.relative_to(root)} (not linked by SKILL.md or installer)"
                    )


def check_feedback_skill_deduplication(feedback_skill: Path, route_source: Path):
    if not feedback_skill.is_file():
        return
    text = feedback_skill.read_text(encoding="utf-8")
    if text.count(BEGIN_MARKER) != 1 or text.count(END_MARKER) != 1:
        raise ValueError(f"Expected exactly one managed Maker block in {feedback_skill}")
    b_idx = text.index(BEGIN_MARKER)
    e_idx = text.index(END_MARKER) + len(END_MARKER)
    managed = text[b_idx + len(BEGIN_MARKER) : text.index(END_MARKER)].strip()
    expected = route_source.read_text(encoding="utf-8").strip()
    if managed != expected:
        raise ValueError(
            f"Managed Maker block in {feedback_skill} drifted from {route_source}; run scripts/install_maker_skill.py"
        )
    outside = text[:b_idx] + text[e_idx:]
    for tok in DELTARUNE_INTERNAL_TOKENS:
        if tok in outside:
            raise ValueError(
                f"DELTARUNE-specific token {tok!r} duplicated outside managed Maker block in {feedback_skill}"
            )


def check_manifest_deduplication_and_purity(manifest_path: Path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1 or "packs" not in data:
        raise ValueError(f"Invalid manifest schema in {manifest_path}")

    for pack_name, pack in data["packs"].items():
        seen_paths = set()
        seen_source_paths = set()
        for row in pack["assets"]:
            rel_p = PurePosixPath(row["path"]).as_posix()
            src_p = PurePosixPath(row["sourcePath"]).as_posix()
            if rel_p in seen_paths:
                raise ValueError(f"Duplicate destination path in pack {pack_name!r}: {rel_p}")
            if src_p in seen_source_paths:
                raise ValueError(f"Duplicate sourcePath in pack {pack_name!r}: {src_p}")
            seen_paths.add(rel_p)
            seen_source_paths.add(src_p)
            if not re.fullmatch(r"[0-9a-f]{64}", row.get("sha256", "")):
                raise ValueError(f"Invalid SHA-256 in pack {pack_name!r} for {rel_p}")
            if not isinstance(row.get("bytes"), int) or row["bytes"] < 0:
                raise ValueError(f"Invalid byte size in pack {pack_name!r} for {rel_p}")

            if pack_name == "hollow-knight-crossover":
                low = rel_p.lower()
                for banned in HK_PACK_BANNED_SUBSTRINGS:
                    if banned in low:
                        raise ValueError(
                            f"Banned/non-canon asset {rel_p!r} (matched {banned!r}) registered in hollow-knight-crossover pack"
                        )


def run_all_checks(root: Path = STUDIO_ROOT, codex_home: Path = None):
    check_markdown_files(root)
    check_manifest_deduplication_and_purity(root / "asset-library" / "manifest.json")
    if codex_home is not None:
        fb = codex_home.expanduser().resolve() / "skills" / "game-video-feedback-loop" / "SKILL.md"
        route = root / ".agents" / "skills" / "deltarune-maker" / "references" / "feedback-route.md"
        check_feedback_skill_deduplication(fb, route)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio-root", type=Path, default=STUDIO_ROOT)
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path(os.getenv("CODEX_HOME") or Path.home() / ".codex"),
    )
    parser.add_argument("--skip-codex-home", action="store_true")
    args = parser.parse_args()
    try:
        run_all_checks(args.studio_root.resolve(), None if args.skip_codex_home else args.codex_home)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Studio rule deduplication check failed: {exc}", file=sys.stderr)
        return 1
    print("PASS studio SSOT rules, relative Markdown links/anchors, feedback-route sync, and asset manifest purity")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
