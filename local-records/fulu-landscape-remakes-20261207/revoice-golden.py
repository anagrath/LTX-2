"""Give the visible golden-hour chorus performance its exact lead-vocal windows."""
from pathlib import Path
import json
import sys
import time
import uuid

from production import ROOT, TRACKS, ripper3, folder, verify_render, write, read
from prepare import digest
import numpy as np
import soundfile as sf

def prepare():
    p=ROOT/'02'
    audio,rate=sf.read(p/'lead-vocal.wav',dtype='float32',always_2d=True)
    assert rate==48000
    shots=read(p/'shots.json')
    a=read(p/'audio.json')
    pointer=read(ROOT/'ripper3-wave.json')
    assert pointer.get('album')==2
    redo=[]
    for shot in shots:
        if shot['scene']!='golden':
            continue
        i=shot['index']
        assert i!=pointer.get('shot')
        loc=folder(shot)
        story=read(loc/'story.json')
        text=story['prompts'][0].split('Native widescreen',1)[-1]
        performer='Fu is the sole visible singer. Her natural canine jaw follows the sung syllables in the supplied lead vocal, with a relaxed mouth during rests. The driver remains silent. Native widescreen'
        start=shot['start_frame']*2000
        count=shot['native_frames']*2000
        clip=audio[start:start+count]
        if len(clip)<count: clip=np.pad(clip,((0,count-len(clip)),(0,0)))
        if (loc/'completed.json').exists():
            (loc/'completed.json').rename(loc/'completed-silent-alternate.json')
            (loc/'render').rename(loc/'silent-alternate')
            redo.append(i)
        (loc/'audio.wav').rename(loc/'previous-silent.wav')
        sf.write(loc/'audio.tmp.wav',clip,rate,subtype='PCM_16')
        (loc/'audio.tmp.wav').rename(loc/'audio.wav')
        story.update(prompts=[performer+text],active_singer='Fu Lu')
        write(loc/'story.json',story)
        shot['sings']=True
        a['shots'][i].update(method='isolated vocal',sha256=digest(loc/'audio.wav'))
    write(p/'shots.json',shots)
    write(p/'audio.json',a)
    write(p/'audio-assigned.json',a)
    write(p/'golden-regeneration.json',{'shots':redo})
    print('Redo golden-hour shots',redo,flush=True)

def render():
    p=ROOT/'02'
    for i in read(p/'golden-regeneration.json')['shots']:
        shot=TRACKS[2][i]
        loc=folder(shot)
        start=time.monotonic()
        ripper3(shot)
        verify_render(shot)
        write(loc/'completed.json',{'host':'ripper3','elapsed_seconds':round(time.monotonic()-start,2)})
        print(f'RENDERED ripper3 02/{i:03d} exact isolated vocal',flush=True)

if sys.argv[1]=='prepare': prepare()
else: render()
