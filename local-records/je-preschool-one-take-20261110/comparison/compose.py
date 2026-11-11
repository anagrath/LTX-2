"""Draw exact planar shapes and labels on JE's board after video generation."""
from pathlib import Path
import json,math,re,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).parent
ASR=json.loads((ROOT/'word-timings.json').read_text())
SCRIPT=json.loads((ROOT/'script.json').read_text())
JOB=json.loads((ROOT/'render-job.json').read_text())
FPS=24;FRAMES=JOB['num_frames']
SOURCE=Path(JOB['output_dir'])/'video.mp4'
DEST=ROOT/'composed.mp4'
NAMES=['Circle','Square','Triangle','Rectangle']
COLORS=[(56,143,218,255),(83,173,104,255),(239,164,49,255),(156,105,200,255)]
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TITLE=ImageFont.truetype(BOLD,29);BODY=ImageFont.truetype(FONT,25);SMALL=ImageFont.truetype(BOLD,23)
INK=(45,68,83,255)
def tokens(text):
    return [{'0':'zero','1':'one','2':'two','3':'three','4':'four'}.get(w,w) for w in re.findall(r"[a-z0-9']+",text.lower())]
observed=[]
for c in ASR['chunks']:
    a,b=c['timestamp']
    if a is None or b is None:continue
    ws=tokens(c['text'])
    for k,w in enumerate(ws):observed.append({'word':w,'start':a+(b-a)*k/len(ws),'end':a+(b-a)*(k+1)/len(ws)})
expected=[];ranges=[]
for section in SCRIPT['sections']:
    first=len(expected);expected+=tokens(section['lyrics']);ranges.append((first,len(expected)))
m,n=len(expected),len(observed);cost=[[0.]*(n+1) for _ in range(m+1)]
for i in range(m+1):cost[i][0]=i
for j in range(n+1):cost[0][j]=j
for i in range(1,m+1):
    for j in range(1,n+1):
        p=0 if expected[i-1]==observed[j-1]['word'] else 1.2
        cost[i][j]=min(cost[i-1][j-1]+p,cost[i-1][j]+1,cost[i][j-1]+1)
i,j=m,n;matched={}
while i and j:
    p=0 if expected[i-1]==observed[j-1]['word'] else 1.2
    if abs(cost[i][j]-cost[i-1][j-1]-p)<1e-6:
        if p==0:matched[i-1]=observed[j-1]
        i-=1;j-=1
    elif abs(cost[i][j]-cost[i-1][j]-1)<1e-6:i-=1
    else:j-=1
sections=[]
for index,(first,end) in enumerate(ranges):
    prefix=[matched[k]['start'] for k in range(first,min(end,first+8)) if k in matched]
    if not prefix:raise ValueError(f'No observed boundary for section {index+1}')
    events=[dict(matched[k]) for k in range(first,end) if k in matched]
    sections.append({'index':index,'start':min(prefix),'events':events,'name':SCRIPT['sections'][index]['name']})
for k,s in enumerate(sections):s['end']=sections[k+1]['start'] if k+1<len(sections) else FRAMES/FPS
if any(a['start']>=b['start'] for a,b in zip(sections,sections[1:])):raise ValueError('Section boundaries are not in order')
(ROOT/'graphics-timeline.json').write_text(json.dumps({'sections':sections,'basis':'Ordered matching of supplied lyrics to observed CPU Whisper words; graphical geometry is deterministic.'},indent=2)+'\n')
if '--timeline-only' in sys.argv:
    print(json.dumps([(s['name'],s['start'],s['end']) for s in sections],indent=2));raise SystemExit

def centered(d,text,y,font=BODY):
    b=d.textbbox((0,0),text,font=font);d.text(((438-b[2]+b[0])/2,y-b[1]),text,fill=INK,font=font)
TOTALS=[(2,4),(4,2),(3,4),(3,4),(2,4),(2,4),(2,4)]
NUM=['one','two','three','four']
GOLD=(236,171,35,255)
def ball(d,x,y,r=16,active=False,paired=False):
    d.ellipse((x-r,y+r-2,x+r,y+r+4),fill=(222,210,186,255))
    for radius in range(r,0,-1):
        shade=1-radius/r
        d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(int(44+22*shade),int(120+44*shade),int(193+43*shade),255))
    d.ellipse((x-r*.55,y-r*.65,x-r*.1,y-r*.25),fill=(169,215,250,255))
    if active or paired:d.ellipse((x-r-5,y-r-5,x+r+5,y+r+5),outline=GOLD if active else (79,162,112,255),width=3)
def group_positions(total,cx,index):
    if index in (2,3):return [(cx,102+43*k) for k in range(total)]
    if total==2:return [(cx,125),(cx,204)]
    return [(cx-24,125),(cx+24,125),(cx-24,204),(cx+24,204)]
def ascending(events,wanted,start=0):
    numbers=[e for e in events if e['word'] in NUM and e['start']>=start]
    for k in range(len(numbers)):
        run=numbers[k:k+wanted]
        if [e['word'] for e in run]==NUM[:wanted]:return run
    return []
def overlay(frame):
    t=frame/FPS;im=Image.new('RGBA',(438,392),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,437,391),radius=13,fill=(255,245,224,255))
    intro=t<sections[0]['start']
    index=0 if intro else next((k for k,s in enumerate(sections) if t<s['end']),6)
    section=sections[index];events=section['events'];elapsed=t-section['start'];totals=TOTALS[index]
    titles=['Which group has more?','Which group has fewer?','Count to compare','Match them in pairs','Still 2 and 4','Big or small, count!','More or fewer?']
    centered(d,'More and fewer' if intro else titles[index],23,TITLE)
    comparisons=[e for e in events if e['word'] in ('more','fewer')]
    answers=comparisons[-2:] if index not in (3,4) else [e for e in comparisons if e['word']==('more' if index==3 else 'fewer')][-1:]
    active_group=None
    for e in answers:
        if e['start']<=t<=max(e['end'],e['start']+.6):active_group=totals.index(max(totals) if e['word']=='more' else min(totals))
    revealed=bool(answers) and t>=answers[0]['start']
    for k,(x0,x1,color) in enumerate([(22,207,(255,237,231,255)),(231,416,(233,246,236,255))]):
        d.rounded_rectangle((x0,78,x1,254),radius=12,fill=color,outline=GOLD if active_group==k else (158,173,173,255),width=5 if active_group==k else 2)
    positions=[group_positions(n,cx,index) for n,cx in zip(totals,[114.5,323.5])]
    if index==4:
        progress=min(1,max(0,elapsed/1.5));progress=progress*progress*(3-2*progress)
        positions[0]=[(114.5,125+(103-125)*progress),(114.5,204+(230-204)*progress)]
    pairs=0
    if index==3:
        match_time=next((e['start'] for e in events if e['word'] in ('match','pair')),section['start'])
        pairs=min(3,max(0,int((t-match_time)/.7)+1))
        for k in range(pairs):d.line([(positions[0][k][0]+16,positions[0][k][1]),(positions[1][k][0]-16,positions[1][k][1])],fill=(79,162,112,255),width=3)
    count_runs=[]
    if index==2:
        first=ascending(events,3);second=ascending(events,4,first[-1]['end'] if first else section['start']);count_runs=[first,second]
    no_partner_time=next((e['start'] for e in events if e['word'] in ('partner','no')),section['start']+3)
    for group,points in enumerate(positions):
        active_ball=None
        if count_runs:
            for k,e in enumerate(count_runs[group]):
                if e['start']<=t<=max(e['end'],e['start']+.35):active_ball=k
        for k,(x,y) in enumerate(points):
            radius=28 if index==5 and group==0 else (14 if index==5 else 16)
            leftover=index==3 and group==1 and k==3 and pairs==3 and t>=no_partner_time
            ball(d,x,y,radius,active=k==active_ball or leftover,paired=index==3 and k<pairs)
        show_number=not intro and (not count_runs or bool(count_runs[group]) and t>=count_runs[group][-1]['end'])
        if index in (0,1) and not intro:
            spoken_total=next((e for e in events if e['word']==NUM[totals[group]-1]),None)
            show_number=spoken_total is not None and t>=spoken_total['end']
        if show_number:
            label=f'{totals[group]} balls';b=d.textbbox((0,0),label,font=BODY);d.text((([114.5,323.5][group])-(b[2]-b[0])/2,267),label,fill=INK,font=BODY)
        if revealed:
            label='More' if totals[group]==max(totals) else 'Fewer';b=d.textbbox((0,0),label,font=SMALL);d.text((([114.5,323.5][group])-(b[2]-b[0])/2,305),label,fill=INK,font=SMALL)
    return im
if '--preview' in sys.argv:
    preview=Image.new('RGB',(438*4,392*2),(255,245,224))
    for k,s in enumerate(sections):preview.paste(overlay(round(min(s['end']-.2,s['start']+6)*FPS)).convert('RGB'),((k%4)*438,(k//4)*392))
    preview.save(ROOT/'board-preview.png');print(ROOT/'board-preview.png');raise SystemExit
if DEST.exists():raise FileExistsError(DEST)
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-i',str(SOURCE),'-f','rawvideo','-pixel_format','rgba','-video_size','438x392','-framerate','24','-i','pipe:0','-filter_complex','[0:v][1:v]overlay=515:110:shortest=1[v]','-map','[v]','-map','0:a:0','-c:v','libx264','-preset','fast','-crf','18','-threads','8','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(DEST)]
(ROOT/'compose-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
with (ROOT/'compose.log').open('w') as log:
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log)
    try:
        for frame in range(FRAMES):process.stdin.write(overlay(frame).tobytes())
    finally:process.stdin.close()
    if process.wait():raise RuntimeError((ROOT/'compose.log').read_text())
print(DEST,flush=True)
