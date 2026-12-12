"""Cross-check the approved pursuit's cue sheet against the scene measurements."""

import argparse
import json
from math import isclose
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parent / "evidence"
FPS = 30
RELAY = 1352 / FPS
CASTS = (
    ("flower puzzle confirm", "flower puzzle Susie release", 0.30),
    ("confirm S-Action", "spell release", 0.45),
    ("relay 1 ACT release", "relay gate blast", 0),
    ("relay 6 ACT release", "relay high lock blast", 0),
    ("chain ACT release", "chain launch", 0),
    ("lift ACT release", "lift spell release", 0),
)


def read_reports(folder):
    return {name: json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
            for name in ("teaser", "relay-check", "relay-sync", "field-acts", "audio-cues")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def match(actual, expected, label):
    # Cue times are written to four decimal places.
    require(isclose(actual, expected, abs_tol=0.000051),
            f"{label} expected {expected:.4f}s, got {actual:.4f}s")


def check(reports):
    cues = reports["audio-cues"]["cues"]
    teaser, field = reports["teaser"], reports["field-acts"]
    relay, sync = reports["relay-check"], reports["relay-sync"]

    def cue(role):
        hits = [row["time"] for row in cues if row["role"] == role]
        require(len(hits) == 1, f"Expected one {role} cue, found {len(hits)}")
        return hits[0]

    for release, shot, gap in CASTS:
        match(cue(shot) - cue(release), gap, shot)
        match(teaser["lag_seconds"][shot], gap, f"Reported {shot}")
    for role in ("chain ACT release", "chain launch", "lift ACT release"):
        match(field[role], cue(role), role)

    match(cue("Opening chase excerpt"), 0, "Opening")
    require(teaser["teaser_frames"] == 110, "Opening must last 110 frames")
    match(teaser["school_at"], 110 / FPS, "School cut")
    match(cue("School • Toby Fox"), teaser["school_at"], "School music")
    start = teaser["source_frame"] / FPS
    match(teaser["first_shot"], 0.6, "Opening shot")
    match(cue("relay high lock blast") - start, teaser["first_shot"], "Source shot")
    match(relay["duration"], 10, "Relay duration")
    require(RELAY <= start < start + teaser["school_at"] <= RELAY + relay["duration"],
            "Opening must stay inside the relay")

    require(len(relay["holds"]) == len(sync) == 8, "Expected eight ACT holds")
    require(relay["supports"] == [["kris", "susie"]] * 6, "Both jumpers need six supports")
    require(len(relay["catches"]) == 6 and len(relay["breaks"]) == 5 and relay["jumps"] == 25,
            "Expected six catches, five broken decks and 25 jumps")
    require(len(relay["shots"]) == len(relay["hits"]) == 2, "Expected two relay hits")
    targets = ["Gate"] + ["Hook"] * 4 + ["Lock", "Hook", "Hook"]
    last = 0
    hook = shot = 0
    for i, (hold, row, target) in enumerate(zip(relay["holds"], sync, targets), 1):
        begin, end, who, _, name, _ = hold
        label = f"ACT {i} {target}"
        require(name == target and who == row["who"] == ("ralsei" if target == "Hook" else "susie"),
                f"{label} has the wrong caster or target")
        require(last < begin and len(row["events"]) == 3, f"{label} out of order")
        match(end - begin, 8 / FPS, label)
        for phase, local, actual in zip(("open", "lock", "release"),
                                        (begin, begin + 0.1, end), row["events"]):
            match(actual, RELAY + local, f"{label} {phase}")
            match(cue(f"relay {i} ACT {phase}"), actual, f"{label} {phase} sound")
        if target == "Hook":
            last = relay["catches"][hook]
            require(end < last, f"{label} caught before release")
            if hook:
                broken = relay["breaks"][hook - 1]
                require(last < broken <= last + 3 / FPS, f"{label} deck timing")
                last = broken
            hook += 1
        else:
            match(relay["shots"][shot], end, f"{label} launch")
            last = relay["hits"][shot]
            require(end < last, f"{label} hit before launch")
            shot += 1
    require(last < relay["duration"], "Relay ends before the final deck breaks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, nargs="?", help="Episode root with a qa folder")
    args = parser.parse_args()
    folder = args.workspace / "qa" if args.workspace else EVIDENCE
    try:
        check(read_reports(folder))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print("PASS opening, six spell delays, eight ACTs, six catches and five deck breaks")
