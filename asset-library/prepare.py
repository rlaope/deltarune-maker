#!/usr/bin/env python3
"""Install a studio asset pack from verified local files."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
from tempfile import TemporaryDirectory


MANIFEST = Path(__file__).with_name("manifest.json")


def contained_file(root, relative):
    parts = PurePosixPath(relative).parts
    if not parts or any(part in {"/", "//", ".."} for part in parts) or "\\" in relative or ":" in relative:
        raise ValueError(f"Unsafe asset path {relative!r}")
    path = root.joinpath(*parts)
    if root not in path.resolve().parents:
        raise ValueError(f"Asset path escapes its root: {relative}")
    return path


def verify_file(path, row):
    if not path.is_file():
        raise ValueError(f"Missing file: {path}")
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 16), b""):
            size += len(block)
            digest.update(block)
    if size != row["bytes"] or digest.hexdigest() != row["sha256"]:
        raise ValueError(f"File differs from the manifest: {path}")


def find_source(source, row):
    digest = row["sha256"]
    stored = contained_file(source, f"objects/sha256/{digest[:2]}/{digest[2:]}")
    if stored.is_file():
        return stored
    original = contained_file(source, row["sourcePath"])
    if original.is_file():
        return original
    raise ValueError(f"Missing source: {row['sourcePath']} or {stored.relative_to(source)}")


def load_manifest():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1:
        raise ValueError("Unsupported asset manifest version")
    for name, pack in data["packs"].items():
        destinations = set()
        for row in pack["assets"]:
            if not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) or type(row["bytes"]) is not int or row["bytes"] < 0:
                raise ValueError(f"Invalid digest or size in {name}: {row['path']}")
            path = PurePosixPath(row["path"])
            if path in destinations:
                raise ValueError(f"Duplicate asset path in {name}: {path}")
            destinations.add(path)
    return data["packs"]


def install(rows, source, output):
    if not source.is_dir():
        raise ValueError(f"Source directory does not exist: {source}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".asset-prepare-", dir=output.parent) as directory:
        staging = Path(directory)
        pending = []
        for index, row in enumerate(rows):
            destination = contained_file(output, row["path"])
            if destination.exists():
                verify_file(destination, row)
                continue
            candidate = find_source(source, row)
            staged = staging / str(index)
            shutil.copyfile(candidate, staged)
            verify_file(staged, row)
            pending.append((row, staged))

        for row, staged in pending:
            destination = contained_file(output, row["path"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(staged, destination)
            except FileExistsError:
                verify_file(destination, row)
    return len(pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List available pack IDs")
    parser.add_argument("--find", metavar="TEXT", help="Find assets by path, character, scene role or original resource")
    parser.add_argument("--pack", help="Pack ID from the manifest")
    parser.add_argument("--source", type=Path, help="Local production or content-addressed object root")
    parser.add_argument("--output", type=Path, help="Prepared application asset directory")
    parser.add_argument("--check", action="store_true", help="Verify an already prepared directory")
    args = parser.parse_args()
    try:
        packs = load_manifest()
        if args.list:
            if args.pack or args.source or args.output or args.check or args.find is not None:
                parser.error("--list is a standalone option")
            for name, pack in packs.items():
                print(f"{name}\t{len(pack['assets'])} files\t{pack['title']}")
            return 0
        if args.find is not None:
            terms = args.find.casefold().split()
            if not terms or args.source or args.output or args.check:
                parser.error("--find needs search terms and optionally --pack")
            if args.pack and args.pack not in packs:
                parser.error("Unknown pack")
            for name, pack in packs.items():
                if args.pack and name != args.pack:
                    continue
                for row in pack["assets"]:
                    fields = [row["path"], row["role"], row["game"], row["source"]["resource"],
                              row.get("actor", ""), row.get("facing", ""), row["kind"]]
                    haystack = " ".join(fields).casefold()
                    if all(term in haystack for term in terms):
                        print(f"{name}\t{row['path']}\t{row['role']}")
            return 0
        if args.pack not in packs or args.output is None:
            parser.error("Choose a pack from --list and specify --output")
        if not args.check and args.source is None:
            parser.error("Specify --source for installation")

        rows = packs[args.pack]["assets"]
        output = args.output.expanduser().resolve()
        if args.check:
            for row in rows:
                verify_file(contained_file(output, row["path"]), row)
            print(f"Verified {len(rows)} {args.pack} files in {output}")
        else:
            count = install(rows, args.source.expanduser().resolve(), output)
            print(f"Ready: {args.pack}, {len(rows)} verified files ({count} installed) in {output}")
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Asset preparation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
