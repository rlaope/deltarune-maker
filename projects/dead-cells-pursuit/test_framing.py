"""Exercise the crop measurement with a deterministic texture and no game assets."""
import unittest

import numpy as np
from PIL import Image

from check_framing import GATE, register


class FramingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = np.random.default_rng(13).integers(25, 225, (360, 640), dtype=np.uint8)
        cls.source = Image.fromarray(data)
        cls.game = np.array(cls.source.resize((1280, 720), Image.Resampling.NEAREST))

    def portrait(self, x=60, width=533, top=596, height=730):
        frame = np.zeros((1920, 1080), np.uint8)
        crop = self.source.crop((x, 0, x + width, 360))
        frame[top:top + height] = crop.resize((1080, height), Image.Resampling.NEAREST)
        return frame

    def test_gate(self):
        result = register(self.portrait(), self.game, GATE)
        self.assertEqual((result["estimated_source_left"], result["estimated_source_width"]), (60, 533))

    def test_old_matte(self):
        with self.assertRaisesRegex(ValueError, "height=608"):
            register(self.portrait(0, 640, 656, 608), self.game, GATE)

    def test_stretched_picture(self):
        with self.assertRaisesRegex(ValueError, "source width"):
            register(self.portrait(0, 640), self.game, GATE)

    def test_center_crop(self):
        with self.assertRaisesRegex(ValueError, "right margin"):
            register(self.portrait(53), self.game, GATE)


if __name__ == "__main__":
    unittest.main()
