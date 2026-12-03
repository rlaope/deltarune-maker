"""One small tracked reaction at the source clip's first shoulder contact."""
from pathlib import Path
import subprocess
from PIL import Image

HERE=Path(__file__).resolve().parent
FIRST, LAST = 25, 60
# Four colors including transparency, drawn in the same stepped style as the face.
COLORS = {'.':(0,0,0,0),'x':(35,59,84,255),'b':(99,180,216,255),'w':(219,247,252,255)}
PIXELS = ['..x..','..bx.','.xwb.','.xwbx','xwwbx','xbbbx','.xxx.']


def render():
    bead=Image.new('RGBA',(5,7))
    bead.putdata([COLORS[c] for row in PIXELS for c in row])
    raw=bytearray()
    for frame in range(FIRST,LAST+1):
        local=frame-FIRST
        unit=min(8,4+2*local)
        dy=0 if local<9 else min(20,((local-9)//3)*3)
        drop=bead.resize((5*unit,7*unit),Image.Resampling.NEAREST)
        if frame>55:
            drop.putalpha(drop.getchannel('A').point(lambda a:round(a*(61-frame)/6)))
        sprite=Image.new('RGBA',(48,84))
        sprite.paste(drop,((48-drop.width)//2,dy))
        raw.extend(sprite.tobytes())
    output=HERE/'out'/'sweat.mov'
    output.parent.mkdir(parents=True,exist_ok=True)
    command=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','48x84',
             '-r','30','-i','-','-c:v','qtrle','-pix_fmt','argb',str(output)]
    subprocess.run(command,input=raw,check=True)


if __name__=='__main__':
    render()
