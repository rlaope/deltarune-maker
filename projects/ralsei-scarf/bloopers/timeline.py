"""Edit points in the Castle Town source's 30 fps logical clock."""

from dataclasses import dataclass

FPS = 30
TOTAL_FRAMES = 810
TITLE = "What If Ralsei’s Scarf Doubled With Every Step? — Bloopers"


@dataclass(frozen=True)
class Shot:
    first: int
    last: int
    source_first: int
    source_last: int
    clean: bool = False

    def source_frame(self, frame):
        elapsed = frame - self.first
        return self.source_first + elapsed * (self.source_last - self.source_first) // (self.last - self.first)


SHOTS = (
    Shot(0, 158, 100, 284),
    Shot(158, 229, 326, 441),
    Shot(229, 325, 441, 537),
    Shot(325, 399, 576, 632, clean=True),
    Shot(399, 502, 632, 735),
    Shot(502, 578, 735, 792),
    Shot(578, 620, 90, 108),
    Shot(620, 695, 366, 441),
    Shot(695, 756, 441, 452),
    Shot(756, TOTAL_FRAMES, 662, 716),
)

SLATES = ((0, 93, "BLOOPERS - TAKE 1"), (578, 620, "TAKE 2"))


@dataclass(frozen=True)
class Line:
    first: int
    last: int
    speaker: str
    rows: tuple[str, ...]

    def writing(self):
        for row in self.rows:
            yield from row + " "


DIALOGUE = (
    Line(335, 399, "ralsei", ("Whatever you do,", "don't let go!")),
    Line(515, 578, "susie", ("Cut. Next take,", "no bike.")),
    Line(704, 756, "lancer", ("It's a motorcycle!",)),
)


def first_at(source_frame):
    for shot in SHOTS:
        if shot.source_first <= source_frame < shot.source_last:
            for frame in range(shot.first, shot.last):
                if shot.source_frame(frame) >= source_frame:
                    return frame
    raise ValueError(f"Source frame {source_frame} is absent")
