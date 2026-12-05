"""Compare Susie's native walking eyes to the final recorded landing pose."""

from PIL import Image
import dialogue
import world

EYE_COLUMNS = {"down": (8, 13, 15), "left": (8, 9), "right": (15, 16)}


def eye_pixels(im):
    pixels = im.convert("RGBA").load()
    points = []
    for x in range(im.width):
        for y in range(min(im.height, 17)):
            red, green, blue, alpha = pixels[x, y]
            if alpha and red > 120 and green > 85 and blue < 0.65 * green:
                points.append((x, y))
    return points


def verify():
    count = 0
    for costume in ("lw", "dw"):
        for direction, columns in EYE_COLUMNS.items():
            name = f"{costume}_susie_{direction}"
            expected = f"spr_susie_walk_{direction}_{costume}"
            for cel in range(4):
                sprite, _ = world.body("susie", direction, cel, costume == "lw")
                # Extended-leg frames lower the entire head by one pixel.
                points = [(x, 8 + cel % 2) for x in columns]
                if eye_pixels(sprite) != points:
                    raise ValueError(f"{name} cel {cel} lost its original eye pattern")
                count += 1
            if world.ACTORS[name]["sprite"] != expected:
                raise ValueError(f"{name} must use chapter 2 family {expected}")

    with Image.open(world.ASSETS / "return.gif") as clip:
        clip.seek(clip.n_frames - 1)
        final = clip.convert("RGB").resize((320, 240), Image.Resampling.NEAREST)
    # The landing pose is two pixels wider than the walk cel. Align head centres.
    landing = final.crop((105, 142, 131, 159))
    idle, _ = world.body("susie", "down", 0, False)
    if eye_pixels(landing) != eye_pixels(idle):
        raise ValueError("Recorded landing and first standing pose have different eyes")
    # The top 23 rows include the eyes and end just above the mouth.
    # Talking should only change the lower part of each expression.
    for pose in ("neutral", "surprise", "grin"):
        rest = dialogue.art(f"{pose}-rest")
        talk = dialogue.art(f"{pose}-talk")
        region = (0, 0, rest.width, 23)
        if rest.crop(region).tobytes() != talk.crop(region).tobytes():
            raise ValueError(f"{pose} changes Susie's eyes when the mouth opens")
    return {"walk_cels": count, "landing_matches_idle": True, "portrait_pairs": 3}


if __name__ == "__main__":
    print(verify())
