"""Shared 30 fps scene and sound clock for the scarf experiment."""

FPS = 30
TOTAL_FRAMES = 810
DURATION = TOTAL_FRAMES / FPS

EVENT_FRAMES = {
    'pin': 108,
    'bike_bell': 366,
    'catch': 445,
    'wind': 453,
    'tug': 513,
    'return_shot': 576,
    'release': 636,
    'drag': 662,
    'drag_end': 732,
    'end_bell': 758,
}
T = {name: frame / FPS for name, frame in EVENT_FRAMES.items()}

# The time here is the planted foot, shared by the walk cel, scarf and audio.
STEP_FRAMES = (138, 171, 211, 259)
DOUBLES = tuple((f / FPS, 2 ** (i + 1)) for i, f in enumerate(STEP_FRAMES))


def cue(speaker, first, last, *rows):
    return dict(start=first / FPS, end=last / FPS, speaker=speaker,
                text=' '.join(rows), rows=rows, rate=30)


CUES = (
    cue('intro', 3, 84, "What if Ralsei's scarf", 'doubled with every step?'),
    cue('ralsei', 284, 326, 'Uh... Susie?'),
    cue('ralsei', 600, 631, 'H-hang on!'),
)
