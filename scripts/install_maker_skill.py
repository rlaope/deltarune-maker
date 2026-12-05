"""Install the Maker skill from this persistent studio checkout into a Codex home."""

import argparse
import os
import re
import stat
from pathlib import Path
from tempfile import NamedTemporaryFile

NAME = "deltarune-maker"
SOURCE = Path(__file__).resolve().parents[1] / ".agents" / "skills" / NAME
BEGIN = "<!-- deltarune-maker:begin -->"
END = "<!-- deltarune-maker:end -->"


def default_route(skill):
    return (
        "## DELTARUNE fan projects\n\n"
        "Use $deltarune-maker by default for DELTARUNE (델타룬) fan ideas, game and "
        "video production, crossover templates and revisions, including follow-ups "
        "that refer to the current scene or character. Load it before choosing the "
        "template, and again when resuming after context compaction. Apply the "
        "checks for the selected scene and the user's latest request. "
        f"[Installed Maker skill](<{skill / 'SKILL.md'}>)"
    )


def route_change(path, content, *, feedback=False):
    """Compute an edit without touching any bytes outside the managed section."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Expected a regular instruction file at {path}")
    before = path.read_bytes() if path.exists() else None
    text = (before or b"").decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    section = f"{BEGIN}\n{content.strip()}\n{END}".replace("\n", newline)
    if BEGIN in text or END in text:
        marker = re.compile(
            rf"^{re.escape(BEGIN)}\r?$.*?^{re.escape(END)}(?=\r?$)",
            re.MULTILINE | re.DOTALL,
        )
        match = marker.search(text)
        if not match or text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError(f"Ambiguous or incomplete Maker markers in {path}")
        result = text[: match.start()] + section + text[match.end() :]
    else:
        # Keep the feedback route near the opening so revisions encounter it
        # before the numbered workflow. Preserve the skill's frontmatter.
        heading = re.search(r"^## ", text, re.MULTILINE) if feedback else None
        if heading:
            split = heading.start()
            result = text[:split] + section + newline * 2 + text[split:]
        else:
            gap = "" if not text else newline if text.endswith(newline) else newline * 2
            result = text + gap + section + newline
    return before, result.encode("utf-8")


def write_file(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as output:
        tmp = Path(output.name)
        try:
            if path.exists():
                tmp.chmod(stat.S_IMODE(path.stat().st_mode))
            output.write(data)
            output.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def install(codex_dir, check=False):
    source = SOURCE.resolve(strict=True)
    if not (source / "SKILL.md").is_file():
        raise ValueError(f"Missing skill at {source}")
    codex_dir = codex_dir.expanduser().resolve()
    link = codex_dir / "skills" / NAME
    present = link.exists() or link.is_symlink()
    if present and link.resolve() != source:
        raise ValueError(f"Skill path already belongs to another installation: {link}")

    override = codex_dir / "AGENTS.override.md"
    instructions = codex_dir / "AGENTS.md"
    if override.is_file() and override.read_text(encoding="utf-8").strip():
        instructions = override
    edits = {instructions: route_change(instructions, default_route(link))}
    feedback = link.parent / "game-video-feedback-loop" / "SKILL.md"
    if feedback.exists() or feedback.is_symlink():
        route = (source / "references" / "feedback-route.md").read_text(
            encoding="utf-8"
        )
        edits[feedback] = route_change(feedback, route, feedback=True)
    edits = {p: change for p, change in edits.items() if change[0] != change[1]}
    if check:
        pending = list(edits) if present else [link, *edits]
        if pending:
            raise ValueError(
                "Missing or outdated installation: " + ", ".join(map(str, pending))
            )
        return link

    if not present:
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(source, target_is_directory=True)
    applied = []
    try:
        for path, (before, after) in edits.items():
            if (
                path.is_symlink()
                or (path.read_bytes() if path.exists() else None) != before
            ):
                raise ValueError(
                    f"Instruction file changed during installation: {path}"
                )
            write_file(path, after)
            applied.append(path)
    except (OSError, ValueError):
        for path in reversed(applied):
            before, after = edits[path]
            if path.read_bytes() == after:
                if before is None:
                    path.unlink()
                else:
                    write_file(path, before)
        if not present and link.is_symlink() and link.resolve() == source:
            link.unlink()
        raise
    return link


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path(os.getenv("CODEX_HOME") or Path.home() / ".codex"),
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify the installation without editing it",
    )
    args = parser.parse_args()
    try:
        link = install(args.codex_home, args.check)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Maker skill ready at {link}")


if __name__ == "__main__":
    main()
