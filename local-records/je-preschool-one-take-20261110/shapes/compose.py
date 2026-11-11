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
TITLE=ImageFont.truetype(BOLD,35);BODY=ImageFont.truetype(FONT,25);SMALL=ImageFont.truetype(BOLD,23)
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
for k,name in enumerate(NAMES):
    if not any(e['word']==name.lower() for e in sections[k]['events']):raise ValueError('Missing observed shape name: '+name)
(ROOT/'graphics-timeline.json').write_text(json.dumps({'sections':sections,'basis':'Ordered matching of supplied lyrics to observed CPU Whisper words; graphical geometry is deterministic.'},indent=2)+'\n')
if '--timeline-only' in sys.argv:
    print(json.dumps([(s['name'],s['start'],s['end']) for s in sections],indent=2));raise SystemExit

def centered(d,text,y,font=BODY):
    b=d.textbbox((0,0),text,font=font);d.text(((438-b[2]+b[0])/2,y-b[1]),text,fill=INK,font=font)
def geometry(kind,cx,cy,size,angle=0):
    if kind==1:pts=[(-1,-1),(1,-1),(1,1),(-1,1)]
    elif kind==2:pts=[(0,-1.15),(1,.58),(-1,.58)]
    else:pts=[(-1.45,-.75),(1.45,-.75),(1.45,.75),(-1.45,.75)]
    c,s=math.cos(angle),math.sin(angle)
    return [(cx+size*(x*c-y*s),cy+size*(x*s+y*c)) for x,y in pts]
def shape(d,kind,cx,cy,size,angle=0,corners=False,edge=None,active=False):
    color=COLORS[kind]
    if kind==0:
        box=(cx-size,cy-size,cx+size,cy+size);d.ellipse(box,fill=color,outline=INK,width=4)
        if active:d.ellipse((cx-size-8,cy-size-8,cx+size+8,cy+size+8),outline=(239,173,32,255),width=4)
        return
    pts=geometry(kind,cx,cy,size,angle);d.polygon(pts,fill=color)
    for k,a in enumerate(pts):d.line([a,pts[(k+1)%len(pts)]],fill=(239,173,32,255) if active or edge==k else INK,width=8 if edge==k else 4)
    if corners:
        for x,y in pts:d.ellipse((x-7,y-7,x+7,y+7),fill=(255,221,82,255),outline=INK,width=2)
def overlay(frame):
    t=frame/FPS;im=Image.new('RGBA',(438,392),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,437,391),radius=13,fill=(255,245,224,255))
    if t<sections[0]['start']:return im
    index=next((k for k,s in enumerate(sections) if t<s['end']),6);section=sections[index]
    elapsed=t-section['start'];events=section['events']
    if index<4:
        centered(d,NAMES[index],24,TITLE)
        corner_time=next((e['start'] for e in events if e['word']=='corners'),None)
        corner_visible=corner_time is not None and t>=corner_time
        edge=None
        if index==2:
            counts=[e for e in events if e['word'] in ('one','two','three')]
            for e in counts:
                if e['start']<=t<max(e['end'],e['start']+.4):edge=('one','two','three').index(e['word'])
        if index==3:
            longs=[e['start'] for e in events if e['word']=='long'];shorts=[e['start'] for e in events if e['word']=='short']
            if longs and t>=longs[0]:edge=0 if int(elapsed*2)%2==0 else 2
            if shorts and t>=shorts[0]:edge=1 if int(elapsed*2)%2==0 else 3
        shape(d,index,219,175,83 if index!=3 else 80,corners=corner_visible and index!=0,edge=edge)
        labels=['Curved edge · 0 corners','4 equal sides · 4 corners','3 sides · 3 corners','4 sides · 4 corners']
        if elapsed>=2:centered(d,labels[index],300)
    elif index==4:
        kind=1+int(elapsed/3)%3
        centered(d,NAMES[kind],24,TITLE)
        size=60+8*math.sin(elapsed*1.5)
        shape(d,kind,219,181,size,angle=elapsed*.42)
        centered(d,'Same shape!',305)
    else:
        centered(d,'Name the shapes',22,TITLE)
        active=None
        for e in events:
            if e['word'] in [n.lower() for n in NAMES] and e['start']<=t<=max(e['end'],e['start']+.5):active=[n.lower() for n in NAMES].index(e['word'])
        for kind,(x,y) in enumerate([(117,127),(321,127),(117,251),(321,251)]):
            shape(d,kind,x,y,38 if kind!=3 else 34,active=kind==active)
            name=NAMES[kind];b=d.textbbox((0,0),name,font=SMALL);d.text((x-(b[2]-b[0])/2,y+49),name,fill=INK,font=SMALL)
    return im
if '--preview' in sys.argv:
    preview=Image.new('RGB',(438*4,392*2),(255,245,224))
    for k,s in enumerate(sections):
        frame=round(min(s['end']-.2,s['start']+5)*FPS)
        preview.paste(overlay(frame).convert('RGB'),((k%4)*438,(k//4)*392))
    preview.save(ROOT/'board-preview.png')
    print(ROOT/'board-preview.png');raise SystemExit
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
