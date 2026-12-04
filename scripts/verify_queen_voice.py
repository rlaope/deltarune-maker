"""Verify the original Chapter 2 Queen sample and actual per-line playback schedule."""
from hashlib import sha256
from pathlib import Path
from math import isclose

SOURCE_SHA = '5b22bcfc248115d409f18c20042600290b7c98ec6407eac1e2c5c0bfe9e3d837'
SOURCE_SECONDS = 6866 / 44100


def verify(sample, text, reveal_ticks, blips):
    if sha256(Path(sample).read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError('Queen dialogue requires the original snd_txtq_2 WAV')
    ticks = []
    if len(text) != len(reveal_ticks):
        raise ValueError("Queen dialogue has missing glyph timestamps")
    for letter, tick in zip(text, reveal_ticks):
        if letter not in " ^!.,?:/\\|*\n&" and (not ticks or tick - ticks[-1] >= 2):
            ticks.append(tick)
    if len(ticks) != len(blips):
        raise ValueError('Queen dialogue trigger count differs from the native writer')
    for index, (tick, blip) in enumerate(zip(ticks, blips)):
        rate = blip['rate']
        max_seconds = blip['max'] or SOURCE_SECONDS / rate
        if not 0.90 <= rate < 1.05 or not isclose(blip['at'], tick / 30, abs_tol=1e-6):
            raise ValueError('Queen dialogue pitch or glyph timing mismatch')
        expected = SOURCE_SECONDS / rate
        if index + 1 < len(ticks):
            expected = min(expected, (ticks[index + 1] - tick) / 30)
        if not isclose(min(max_seconds, SOURCE_SECONDS / rate), expected, abs_tol=1e-6):
            raise ValueError('Queen blip must end naturally or stop at the next utterance')
    if len(blips) >= 3 and len({b['rate'] for b in blips}) == 1:
        raise ValueError('Queen dialogue pitch variation missing')


if __name__ == '__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sample',type=Path)
    parser.add_argument('schedule',type=Path,help='JSON array of actual Queen lines with text, reveal_ticks and blips')
    args=parser.parse_args()
    lines=json.loads(args.schedule.read_text())
    if not lines:
        raise SystemExit('Missing Queen dialogue schedule')
    for line in lines:
        verify(args.sample,line['text'],line['reveal_ticks'],line['blips'])
    print(f'Verified Queen source and {len(lines)} dialogue schedule(s).')
