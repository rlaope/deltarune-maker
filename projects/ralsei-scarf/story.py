"""Shared 30 fps picture and audio clock for the Castle Town tow."""

FPS = 30
TOTAL_FRAMES = 2490
DURATION = TOTAL_FRAMES / FPS

EVENT_FRAMES = {
    'bike_start': 257,
    'bike_bell': 271,
    'brake': 322,
    'stall': 331,
    'cast': 672,
    'handle_catch': 709,
    'handle_tie': 720,
    'brace': 838,
    'queen_arrive': 1042,
    'queen_near': 1096,
    'queen_look': 1190,
    'queen_sip': 1212,
    'tow': 1228,
    'tow_end': 1520,
    'dismount': 1535,
    'unhook': 1551,
    'queen_return': 2080,
    'queen_wrap': 2348,
    'queen_peek': 2366,
}
T = {name: frame / FPS for name, frame in EVENT_FRAMES.items()}

# These are the actual planted foot frames, used by the cloth and sound cues.
STEP_FRAMES = (110, 642, 899, 1011, 1218, 1404, 1578, 1767, 1941, 2124, 2334)
DOUBLES = tuple((f / FPS, 2 ** (i + 1)) for i, f in enumerate(STEP_FRAMES))
TOW_PULL_FRAMES = (1228, 1274, 1320, 1394, 1479)
TOW_PULLS = tuple(f / FPS for f in TOW_PULL_FRAMES)


def cue(speaker, first, last, *rows):
    return dict(start=first / FPS, end=last / FPS, speaker=speaker,
                text=' '.join(rows), rows=rows, rate=30)


CUES = (
    cue('intro', 3, 84, "What if Ralsei's scarf", 'doubled with every step?'),
    cue('susie', 132, 196, 'Did your scarf', 'just grow?'),
    cue('ralsei', 202, 252, 'I only took one step!'),
    cue('lancer', 339, 404, 'Uh-oh. My chain', 'came off!'),
    cue('lancer', 410, 478, "And I didn't", 'even jump.'),
    cue('susie', 484, 552, "My kit's at the Dojo.", 'Tie it to the bike.'),
    cue('ralsei', 558, 622, 'One more step.', 'I can reach it.'),
    cue('lancer', 735, 793, "It's on! Pull me", 'to the Dojo!'),
    cue('susie', 798, 866, "I'll take the weight.", 'Walk back.'),
    cue('ralsei', 918, 981, 'Oh! Backwards', 'counts too.'),
    cue('queen', 1097, 1133, 'Oh Damn.'),
    cue('queen', 1137, 1188, 'That Is A Long Scarf.'),
    cue('ralsei', 1247, 1318, 'I can move you', 'out of the way!'),
    cue('lancer', 1322, 1383, 'The Dojo is the', 'OTHER way!'),
    cue('susie', 1442, 1518, "Lancer, hold on.", "We're almost there."),
    cue('lancer', 1630, 1697, 'Hey! It goes past', 'the Bakery!'),
    cue('queen', 1818, 1893, 'Who Put A Carpet', 'Outside The Cafe'),
    cue('ralsei', 1990, 2065, "I'm just trying", 'to find the end.'),
    cue('queen', 2175, 2239, 'That Is My Entrance.'),
    cue('lancer', 2264, 2324, 'One tiny step!', 'What could happen?'),
    cue('queen', 2386, 2463, 'Very Cozy.', 'Still My Entrance.'),
)
