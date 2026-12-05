"""BW registration, continuing the same captured sprite across the cut."""

from pathlib import Path
from PIL import Image, ImageEnhance
import bwfont

PLATE = Image.open(Path(__file__).parent / "assets/dex/registration.png").convert("RGB")
for x, y, value in (
    (136, 34, "404"),
    (174, 34, "Berdly"),
    (149, 51, "Genius Pokémon"),
    (226, 98, "???"),
    (226, 114, "???"),
):
    bwfont.draw(PLATE, value, x, y, light=False)


def ramp(value):
    return min(1, max(0, value))


def frame(t, sprite):
    image = PLATE.copy()
    # The entry initially shows the captured silhouette, then plays the cry.
    light = ramp((t - 53.04) / 0.19)
    sprite = sprite.resize(
        (round(sprite.width * 1.32), round(sprite.height * 1.32)),
        Image.Resampling.NEAREST,
    )
    sprite = ImageEnhance.Brightness(sprite).enhance(light)
    image.paste(sprite, (49 - sprite.width // 2, 72 - sprite.height // 2), sprite)
    blurb = "The smartest and most handsome\nPokémon in all of Unova."
    bwfont.draw(image, blurb[: int(max(0, t - 52.47) * 38)], 18, 139)
    byline = "Entry written by Berdly."
    bwfont.draw(image, byline[: int(max(0, t - 56.05) * 32)], 18, 171)
    # Registration opens from black, as in the DS capture sequence.
    brightness = min(ramp((t - 52.0) / 0.33), ramp((58.82 - t) / 0.17))
    if brightness < 1:
        image = ImageEnhance.Brightness(image).enhance(brightness)
    return image
