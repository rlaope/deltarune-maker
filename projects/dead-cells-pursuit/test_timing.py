"""Exercise the recorded measurements and reject regressions in memory."""

import unittest

from check_timing import CASTS, EVIDENCE, check, read_reports


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.data = read_reports(EVIDENCE)

    def test_approved_cut(self):
        check(self.data)

    def test_one_frame_drift_in_each_cast(self):
        for _, shot, _ in CASTS:
            with self.subTest(shot=shot):
                cue = next(row for row in self.data["audio-cues"]["cues"] if row["role"] == shot)
                before = cue["time"]
                cue["time"] += 1 / 30
                with self.assertRaisesRegex(ValueError, shot):
                    check(self.data)
                cue["time"] = before

    def test_wrong_excerpt(self):
        self.data["teaser"]["source_frame"] -= 1
        with self.assertRaisesRegex(ValueError, "Source shot"):
            check(self.data)

    def test_missed_grip(self):
        self.data["relay-check"]["supports"][2].remove("susie")
        with self.assertRaisesRegex(ValueError, "six supports"):
            check(self.data)

    def test_early_break(self):
        relay = self.data["relay-check"]
        relay["breaks"][2] = relay["catches"][3] - 1 / 30
        with self.assertRaisesRegex(ValueError, "deck timing"):
            check(self.data)

    def test_late_lock(self):
        self.data["relay-sync"][3]["events"][1] += 1 / 30
        with self.assertRaisesRegex(ValueError, "ACT 4 Hook lock"):
            check(self.data)


if __name__ == "__main__":
    unittest.main()
