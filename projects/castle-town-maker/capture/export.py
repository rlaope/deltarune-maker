"""Export the recorded controls and runtime to desktop and short masters."""
import json
from bisect import bisect_right
from os import environ
from pathlib import Path
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'out'
TITLE = "What If DELTARUNE Had an RPG Maker?"
RATE = 48000
FPS = 60
SOURCE_SIZE = (2277, 1242)
WIDE_SIZE = (1980, 1080)
SHORT_SIZE = (1980, 3520)
CROP_LEFT = (SOURCE_SIZE[0] - SHORT_SIZE[0]) // 2
SHORT_TOP = 1138
BATTLE_READY_DELAY = 10 / 30
BATTLE_READY_SOUNDS = (('snd_impact', .70), ('snd_weaponpull_fast', .80))


def decode(path,ch):
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-ar',str(RATE),'-ac',str(ch),'-f','f32le','-'])
    return np.frombuffer(raw,np.float32).reshape(-1,ch)

def mix_audio(take,folder):
    # Time each native blip to the event recorded by the real browser runtime.
    events=take['events']
    def at(event):
        return (event['stamp']-take['epoch'])/1000
    opens=[e['speaker'] for e in events if e['kind']=='line-open']
    if opens!=['ralsei','susie']:
        raise ValueError(f'Unexpected dialogue sequence {opens}')
    data=ROOT/'assets/audio'
    length=take['duration']*RATE
    t=np.arange(length)/RATE
    music=decode(data/'castletown.ogg',2)
    if len(music)<length:
        raise ValueError('Incomplete Castle Town soundtrack')
    gain=np.full(length,.27)
    for e in events:
        if e['kind']=='play':
            start=at(e)
            stop=next((at(s) for s in events if s['kind']=='stop' and at(s)>start),take['duration'])
            ramp=np.clip((t-start)/.30,0,1)*np.clip((stop+.22-t)/.22,0,1)
            gain+=.23*ramp
        elif e['kind']=='line-open':
            start=at(e)
            duck=np.minimum(np.clip((t-start+.06)/.08,0,1),np.clip((start+2.0-t)/.20,0,1))
            gain*=1-.24*duck
    gain*=np.minimum(np.clip(t/.38,0,1),np.clip((take['duration']-t)/.8,0,1))
    base=music[:length]*gain[:,None]
    intro, = (at(e) for e in events if e['kind']=='battle-intro')
    entry, = (at(e) for e in events if e['kind']=='battle-music')
    if not 0 < intro < entry < take['duration'] - 1:
        raise ValueError('Missing usable battle music cue at the ending')
    # Keep both native sword-ready transients aligned to the same game step.
    ready = round((intro + BATTLE_READY_DELAY) * RATE)
    hit = round(entry * RATE)
    battle_end = min((at(e) for e in events if e['kind']=='battle-stop' and at(e)>intro), default=take['duration'])
    end = min(length, round(battle_end * RATE))
    base *= np.clip((intro - t) / .050, 0, 1)[:,None]
    if hit < end:
        track = decode(data/'rude-buster.mp3', 2)[:end-hit].copy()
        # Brief click-free cut to end the film on the battle screen.
        tail = min(len(track), round(.035 * RATE))
        if tail:
            track[-tail:] *= np.linspace(1, 0, tail)[:,None]
        base[hit:hit+len(track)] += .53 * track
    if ready < end:
        for key, level in BATTLE_READY_SOUNDS:
            sample = decode(data/(key+'.wav'), 2)[:end-ready]
            base[ready:ready+len(sample)] += level * sample
    tones={k:decode(data/(k+'.wav'),1)[:,0] for k in ('snd_select','snd_txtral','snd_txtsus')}
    for e in events:
        if e['kind'] not in ('voice','click'):
            continue
        select=e['kind']=='click'
        sample=tones['snd_select' if select else e['key']]
        start=max(0,round(at(e)*RATE))
        if start>=length:continue
        sample=sample[:min(length-start,round(RATE*(.06 if select else .045)))].copy()
        fade=min(130,len(sample))
        sample[-fade:]*=np.linspace(1,0,fade)
        base[start:start+len(sample)]+=sample[:,None]*(.135 if select else (.47 if e['speaker']=='ralsei' else .37))
    base*=min(1.4,.88/abs(base).max())
    with wave.open(str(folder/'mix.wav'),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes(np.rint(base*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(folder/'mix.wav'),'-af','loudnorm=I=-16:LRA=8:TP=-1.7','-ar','48000','-c:a','aac','-b:a','256k',str(folder/'mix.m4a')],check=True)


def encode_take(take, folder, wide, short):
    sw, sh = SOURCE_SIZE
    ww, wh = WIDE_SIZE
    pw, ph = SHORT_SIZE
    if sw * wh != sh * ww:
        raise ValueError("Desktop aspect ratio must match the capture")

    header = folder/'shorts-heading.png'
    heading = Image.new('RGB', (pw, SHORT_TOP), 'black')
    lettering = ImageDraw.Draw(heading)
    title_font = environ.get('MAKER_TITLE_FONT')
    font = ImageFont.truetype(title_font, 128) if title_font else ImageFont.load_default(size=128)
    for line, y in [('What If DELTARUNE', 786), ('Had an RPG Maker?', 932)]:
        lettering.text((pw // 2, y), line, font=font, anchor='mm', fill='white',
                       stroke_width=0 if title_font else 2)
    heading.save(header)

    filters = ';'.join((
        '[0:v]split=2[desktop][portrait]',
        f'[desktop]scale={ww}:{wh}:flags=lanczos:out_color_matrix=bt709,format=yuv420p,setsar=1[wide]',
        f'[portrait]crop={pw}:{sh}:{CROP_LEFT}:0:exact=1,'
        f'scale=iw:ih:out_color_matrix=bt709,format=yuv420p,pad={pw}:{ph}:0:{SHORT_TOP}:black[body]',
        '[body][2:v]overlay=0:0:eof_action=repeat:format=yuv420,setsar=1[short]',
    ))
    options = [
        '-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-threads','6','-c:a','copy',
        '-colorspace','bt709','-color_range','tv','-color_trc','bt709','-color_primaries','bt709',
        '-metadata','title='+TITLE,'-movflags','+faststart',
    ]
    wide_temp = wide.with_suffix('.partial.mp4')
    short_temp = short.with_suffix('.partial.mp4')
    cmd = [
        'ffmpeg','-nostdin','-v','error','-y','-filter_complex_threads','4',
        '-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{sw}x{sh}','-framerate',str(FPS),
        '-i','pipe:0','-i',str(folder/'mix.m4a'),'-i',str(header),
        '-filter_complex',filters,
        '-map','[wide]','-map','1:a','-crf','14',*options,str(wide_temp),
        '-map','[short]','-map','1:a','-crf','12',*options,str(short_temp),
    ]
    frames = sorted(take['frames'], key=lambda frame: frame['stamp'])
    times = [(frame['stamp']-take['epoch'])/1000 for frame in frames]
    if not times or times[0] > .15 or times[-1] < take['duration'] - 3:
        raise ValueError('Recording clock does not cover the editing session')
    previous = -1
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for tick in range(take['duration']*FPS):
            index = max(0,bisect_right(times,tick/FPS)-1)
            if index != previous:
                with Image.open(folder/frames[index]['file']) as shot:
                    if shot.size != SOURCE_SIZE:
                        raise ValueError(f'Unexpected desktop source size {shot.size}')
                    pixels = shot.convert('RGB').tobytes()
                previous = index
            enc.stdin.write(pixels)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError('Common wide and Shorts encoder failed')
    wide_temp.replace(wide)
    short_temp.replace(short)


def export():
    folder = OUT/'desktop'
    take = json.loads((folder/'take.json').read_text())
    mix_audio(take, folder)
    wide = OUT/'gameplay.mp4'
    short = OUT/'shorts.mp4'
    encode_take(take, folder, wide, short)
    print(wide,short,sep='\n',flush=True)

if __name__ == '__main__':
    export()
