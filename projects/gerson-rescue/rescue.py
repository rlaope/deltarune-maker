"""Hold the native standing poses through the post-strike reveal."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageSequence

from story import BRANCH_FRAMES, CAMERA_END, CAMERA_START, GREETING, LAUGH_FRAME

NEAREST=Image.Resampling.NEAREST
SCALE=3
GERSON_FOOT=(203,121)
NATIVE_TO_VIDEO=5
WIDE_SHOT=(0,0,320)
CLOSE_SHOT=(160,34,80)
LAUGH_SHOT=(163,36,72)


def clean_battle_stage(frame):
    image=Image.fromarray(frame)
    ImageDraw.Draw(image).rectangle((0,0,959,124*SCALE),fill='black')
    return image


def kid_cutout(frame):
    left,top=126*SCALE,51*SCALE
    pixels=frame[top:124*SCALE,left:186*SCALE,:]
    intensity=pixels.min(axis=2)
    alpha=Image.fromarray(
        np.where((intensity>27)&(pixels.max(axis=2)-intensity<=32),255,0).astype(np.uint8)
    )
    box=alpha.getbbox()
    if not box or box[2]-box[0]>=47*SCALE:
        raise ValueError("Monster Kid must be the narrow white sprite in the expected battle crop")
    sprite=Image.fromarray(intensity).convert('RGBA')
    sprite.putalpha(alpha)
    return sprite.crop(box),(left+box[0],top+box[1])


def actor_stamp(native,pivot):
    # A source texel occupies an exact square. Both axes use the same scale.
    sprite=native.resize((native.width*NATIVE_TO_VIDEO,native.height*NATIVE_TO_VIDEO),NEAREST)
    xy=tuple(world*SCALE-local*NATIVE_TO_VIDEO for world,local in zip(GERSON_FOOT,pivot))
    return sprite,xy


def camera_view(scene,frame):
    if frame<CAMERA_START:
        return scene
    if frame>=GREETING.end_frame:
        start,end=CLOSE_SHOT,LAUGH_SHOT
        progress=min(1,(frame-GREETING.end_frame)/(LAUGH_FRAME+7-GREETING.end_frame))
    else:
        start,end=WIDE_SHOT,CLOSE_SHOT
        progress=min(1,(frame-CAMERA_START)/(CAMERA_END-CAMERA_START))
    weight=progress*progress*(3-2*progress)
    left,top,width=(SCALE*(a+(b-a)*weight) for a,b in zip(start,end))
    left,top=round(left),round(top)
    width=4*round(width/4)
    height=width*3//4
    return scene.crop((left,top,left+width,top+height)).resize(scene.size,NEAREST)


class Reveal:
    def __init__(self,assets,plate,kid_source):
        scene=clean_battle_stage(plate)
        kid,xy=kid_cutout(kid_source)
        scene.paste(kid,xy,kid)
        with Image.open(assets/'gerson-pose.gif') as image:
            native_pose=ImageOps.mirror(image.convert('RGBA').resize((75,75),NEAREST))
        with Image.open(assets/'gerson-laugh.gif') as image:
            native_laugh=[f.convert('RGBA').resize((73,61),NEAREST) for f in ImageSequence.Iterator(image)]
        self.stand=actor_stamp(native_pose,(44,75))
        self.laugh=[actor_stamp(frame,(41,61)) for frame in native_laugh]
        self.scene=scene

    def frame(self,frame):
        image=self.scene.copy()
        stamp,xy=self.stand if frame<LAUGH_FRAME else self.laugh[((frame-LAUGH_FRAME)//3)%len(self.laugh)]
        image.paste(stamp,xy,stamp)
        return camera_view(image,frame)


def main():
    parser = argparse.ArgumentParser(description="Render one silent 960×720 Gerson reveal frame.")
    parser.add_argument("plate", type=Path, help="960×720 RGB battle plate PNG")
    parser.add_argument("kid", type=Path, help="960×720 battle screenshot containing Monster Kid")
    parser.add_argument("--frame", type=int, default=0, help="Reveal-local 30 fps frame, 0–156 (default: 0)")
    parser.add_argument("--assets", type=Path, default=Path(__file__).resolve().parent / "assets" / "deltarune-assets",
                        help="Directory containing gerson-pose.gif and gerson-laugh.gif")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "out" / "reveal.png")
    args = parser.parse_args()
    if not 0 <= args.frame < BRANCH_FRAMES:
        parser.error(f"--frame must be between 0 and {BRANCH_FRAMES - 1}")
    if args.output.suffix.lower() != ".png":
        parser.error("--output must use the .png extension")
    try:
        inputs = []
        for path in (args.plate, args.kid):
            with Image.open(path) as image:
                if image.format != "PNG" or image.size != (960, 720):
                    raise ValueError(f"{path}: expected a 960×720 PNG")
                inputs.append(np.array(image.convert("RGB")))
        image = Reveal(args.assets, *inputs).frame(args.frame)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        image.save(args.output, format="PNG")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Rendered reveal frame {args.frame} to {args.output}")


if __name__ == "__main__":
    main()
