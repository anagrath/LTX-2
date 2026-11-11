"""Place exact counting visuals on the landscape board using vocal word timings."""
import json
from pathlib import Path
import re
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).parent
JOB=json.loads((ROOT/'render-job.json').read_text())
SOURCE=Path(JOB['output_dir'])/'video.mp4'
DEST=ROOT/'composed.mp4'
REFERENCE=[s['lyrics'] for s in json.loads((ROOT/'script.json').read_text())['sections']]
ASR=json.loads((ROOT/'word-timings.json').read_text())
NAMES=['one','two','three','four','five']
TOTALS=[1,2,3,3,4,5,5]
FPS,FRAMES=24,JOB['num_frames']
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SMALL=ImageFont.truetype(FONT,29);BIG=ImageFont.truetype(BOLD,48)
INK=(45,68,83,255)


def words(text):
    """Normalize punctuation and numerical ASR output for lyric alignment."""
    return [NAMES[int(token)-1] if token in {'1','2','3','4','5'} else token
            for token in re.findall(r"[a-z0-9']+",text.lower())]


observed=[]
for chunk in ASR['chunks']:
    start,end=chunk['timestamp']
    tokens=words(chunk['text'])
    if start is None or end is None:
        continue
    for index,token in enumerate(tokens):
        observed.append({'word':token,'start':start+(end-start)*index/max(1,len(tokens)),
                         'end':start+(end-start)*(index+1)/max(1,len(tokens))})
expected=[];ranges=[]
for text in REFERENCE:
    first=len(expected);expected.extend(words(text));ranges.append((first,len(expected)))
m,n=len(expected),len(observed)
cost=[[0.0]*(n+1) for _ in range(m+1)]
for i in range(m+1):cost[i][0]=float(i)
for j in range(n+1):cost[0][j]=float(j)
for i in range(1,m+1):
    for j in range(1,n+1):
        penalty=0 if expected[i-1]==observed[j-1]['word'] else 1.2
        cost[i][j]=min(cost[i-1][j-1]+penalty,cost[i-1][j]+1,cost[i][j-1]+1)
i,j=m,n;matched={}
while i and j:
    penalty=0 if expected[i-1]==observed[j-1]['word'] else 1.2
    if abs(cost[i][j]-(cost[i-1][j-1]+penalty))<1e-6:
        if penalty==0:matched[i-1]=observed[j-1]
        i-=1;j-=1
    elif abs(cost[i][j]-(cost[i-1][j]+1))<1e-6:i-=1
    else:j-=1
sections=[]
for index,((first,end),total) in enumerate(zip(ranges,TOTALS)):
    prefix=[matched[k]['start'] for k in range(first,min(first+12,end)) if k in matched]
    if not prefix: raise ValueError(f'No observed lyric boundary for section {index+1}')
    start=min(prefix)
    tokens=expected[first:end];count_start=tokens.index('one')+first
    events=[]
    for value in range(1,total+1):
        k=count_start+value-1
        if k in matched and expected[k]==NAMES[value-1]:
            events.append({'value':value,'start':matched[k]['start'],'end':matched[k]['end']})
    total_times=[matched[k]['end'] for k in range(count_start,end)
                 if k in matched and expected[k]==NAMES[total-1]]
    sections.append({'start':start,'total':total,'events':events,
                     'total_spoken_end':min(total_times) if total_times else None,
                     'all_count_words_aligned':len(events)==total})
for index,section in enumerate(sections):
    section['end']=sections[index+1]['start'] if index<6 else FRAMES/FPS
    # Repeated count/total words may be merged by ASR. Prefer an actually
    # observed ascending run within this verse over a deleted duplicate token.
    candidates=[word for word in observed if section['start']<=word['start']<section['end']
                and word['word'] in NAMES]
    for offset,word in enumerate(candidates):
        run=candidates[offset:offset+section['total']]
        if [item['word'] for item in run]==NAMES[:section['total']]:
            section['events']=[{'value':value,'start':item['start'],'end':item['end']}
                               for value,item in enumerate(run,1)]
            section['all_count_words_aligned']=True
            section['total_spoken_end']=run[-1]['end']
            break
if any(not s['all_count_words_aligned'] for s in sections):
    raise ValueError('A counting section lacks its full observed ascending count; review audio/timings')
if any(sections[i]['start'] >= sections[i+1]['start'] for i in range(6)):
    raise ValueError('Section timing is not ordered')
(ROOT/'graphics-timeline.json').write_text(json.dumps({'sections':sections,
    'basis':'Ordered lyric alignment to approximate Whisper word timestamps; missing count words are not invented.'},indent=2)+'\n')
if '--timeline-only' in sys.argv:
    print(json.dumps(sections,indent=2));raise SystemExit(0)


def centered(draw,text,y,font):
    """Draw a readable label centered on the counting board."""
    box=draw.textbbox((0,0),text,font=font)
    draw.text(((438-(box[2]-box[0]))/2,y-box[1]),text,font=font,fill=INK)


def ball(draw,x,y,active):
    """Draw exactly one shaded red ball and an optional count highlight."""
    draw.ellipse((x-22,y+23,x+24,y+32),fill=(221,209,186,255))
    for radius in range(25,0,-1):
        shade=1-radius/25
        draw.ellipse((x-radius,y-radius,x+radius,y+radius),
                     fill=(int(185+49*shade),int(48+31*shade),int(56+28*shade),255))
    draw.ellipse((x-14,y-18,x-4,y-10),fill=(255,166,162,255))
    if active:
        draw.ellipse((x-31,y-31,x+31,y+31),outline=(238,173,32,255),width=4)
        draw.polygon([(x-8,y-53),(x+8,y-53),(x,y-39)],fill=INK)


def overlay(frame):
    """Draw quantities, rearrangement and five-frame without generative counting errors."""
    t=frame/FPS
    image=Image.new('RGBA',(438,392),(0,0,0,0));draw=ImageDraw.Draw(image)
    draw.rounded_rectangle((0,0,437,391),radius=13,fill=(255,245,224,255))
    if t<sections[0]['start']:
        return image  # Spoken introduction has no added lettering.
    index=min(6,next((k for k,s in enumerate(sections) if t<s['end']),6))
    section=sections[index];total=section['total']
    centered(draw,'Spread them out' if index==3 else 'How many?',28,SMALL)
    positions=[(219+(k-(total-1)/2)*74,158) for k in range(total)]
    if index==3:
        progress=min(1,max(0,(t-section['start'])/1.5));progress=progress*progress*(3-2*progress)
        positions=[(x+(tx-x)*progress,y+(ty-y)*progress)
                   for (x,y),(tx,ty) in zip(positions,[(111,125),(219,206),(327,130)])]
    if index>=5:
        positions=[(69+75*k,159) for k in range(5)]
        for k in range(5):draw.rectangle((31+75*k,108,106+75*k,210),outline=(117,143,151,255),width=3)
    active=None
    if section['all_count_words_aligned']:
        for event in section['events']:
            if event['start']<=t<=max(event['end'],event['start']+.3):active=event['value']-1
    for k,(x,y) in enumerate(positions):ball(draw,x,y,k==active)
    ending=section['total_spoken_end']
    if ending is not None and t>=ending:centered(draw,f'{total} '+('ball' if total==1 else 'balls'),280,BIG)
    else:centered(draw,'Count with me',292,SMALL)
    return image


if DEST.exists():raise FileExistsError('Preserve the previous review; use a versioned destination')
DEST.parent.mkdir(parents=True,exist_ok=True)
command=['ffmpeg','-hide_banner','-loglevel','warning','-i',str(SOURCE),
    '-f','rawvideo','-pixel_format','rgba','-video_size','438x392','-framerate','24','-i','pipe:0',
    '-filter_complex','[0:v][1:v]overlay=515:110:shortest=1[v]','-map','[v]','-map','0:a:0',
    '-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','18','-threads','8',
    '-c:a','copy','-movflags','+faststart',str(DEST)]
(ROOT/'compose-command.json').write_text(json.dumps(command,indent=2)+'\n')
with (ROOT/'compose.log').open('w') as log:
    process=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=log)
    try:
        for frame in range(FRAMES):process.stdin.write(overlay(frame).tobytes())
    finally:process.stdin.close()
    if process.wait()!=0:raise RuntimeError((ROOT/'compose.log').read_text())
print(json.dumps({'output':str(DEST),'duration_s':FRAMES/FPS,'audio':'Native render AAC stream copied without tempo changes'}))
