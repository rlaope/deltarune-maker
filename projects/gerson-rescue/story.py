"""Timing for the original UNDERTALE attack and Gerson's body block."""
from dataclasses import dataclass

FPS = 30
PLAYER_SPANS = ((1574.333333333,47), (1586.200,114))
BATTLE_PLATE_SOURCE = 1593.400
KID_POSE_SOURCE = 1574.500
# Recorded source indices in the second span. The strike remains unedited.
FIRST_BODY_HIT = 61
FIRST_HIT_STAR = 67
LAST_BODY_HIT = 72
REVEAL_COMPLETE = 18
CAMERA_START = 38
CAMERA_END = 62
BRANCH_FRAMES = 157
LAUGH_FRAME = 147
LAUGH_GAIN = .84
WHITE_START_FRAME = LAUGH_FRAME
FULL_WHITE_FRAME = 156
GLYPHS_PER_SECOND = 17


@dataclass(frozen=True)
class Line:
    start_frame: int
    end_frame: int
    rows: tuple[str, ...]

    @property
    def text(self):
        return ' '.join(self.rows)

    @property
    def character_count(self):
        return sum(map(len,self.rows))

    @property
    def typed_frame(self):
        return self.start_frame + int((self.character_count-1)*FPS/GLYPHS_PER_SECOND)+1


GREETING = Line(63, 144, ("Hi there,", "young'un."))
assert FIRST_BODY_HIT < FIRST_HIT_STAR < LAST_BODY_HIT < PLAYER_SPANS[-1][1]
assert REVEAL_COMPLETE < CAMERA_START < CAMERA_END < GREETING.start_frame < GREETING.typed_frame
assert (GREETING.end_frame-GREETING.typed_frame)/FPS > 1.6
assert GREETING.end_frame < LAUGH_FRAME
assert WHITE_START_FRAME == LAUGH_FRAME < FULL_WHITE_FRAME == BRANCH_FRAMES-1
assert BRANCH_FRAMES-LAUGH_FRAME == 10
