"""Deterministic exact-quantity ball graphics; transparent overlay, no lettering."""
import json,math,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
TIMELINE=json.loads((P/'graphics-timeline.json').read_text())
W,H,S=430,360,2
COLORS=[(232,83,79),(57,146,226),(244,187,53),(65,177,128),(163,105,216)]

def sprite(color):
 r=27*S
 im=Image.new('RGBA',(r*2+4*S,r*2+4*S))
 d=ImageDraw.Draw(im)
 for y in range(2*r):
  yy=(y-r)/r
  for x in range(2*r):
   xx=(x-r)/r; rr=xx*xx+yy*yy
   if rr<=1:
    light=max(.48,min(1.2,1.04-.18*xx-.22*yy-.17*rr))
    rgb=tuple(min(255,int(c*light)) for c in color)
    im.putpixel((x+2*S,y+2*S),(*rgb,255))
 d.ellipse((13*S,9*S,25*S,16*S),fill=(255,255,255,125))
 return im
SPRITES=[sprite(c) for c in COLORS]

def frame(t):
 section=next(x for x in TIMELINE['sections'] if x['start_s']<=t<x['end_s'])
 n=section['quantity'];spacing=76
 if 50.74<=t<59.94:
  u=max(0,min(1,(t-50.74)/(53-50.74)))
  spacing=76+60*(u*u*(3-2*u))
 im=Image.new('RGBA',(W*S,H*S));d=ImageDraw.Draw(im)
 for i in range(n):
  x=W/2+(i-(n-1)/2)*spacing;y=170
  active=[c for c in TIMELINE['counts'] if c['ball']==i+1 and 0<=t-c['time_s']<.55]
  if active:
   u=(t-active[-1]['time_s'])/.55
   y-=15*math.sin(math.pi*u)
   rr=(33+2*math.sin(math.pi*u))*S
   d.ellipse((x*S-rr,y*S-rr,x*S+rr,y*S+rr),outline=(248,164,40,255),width=3*S)
  # A tiny static ground shadow keeps every ball visually separate.
  d.ellipse(((x-24)*S,204*S,(x+24)*S,211*S),fill=(112,85,64,40))
  im.alpha_composite(SPRITES[i],(round((x-29)*S),round((y-29)*S)))
 return im.resize((W,H),Image.Resampling.LANCZOS)

if __name__=='__main__':
 out=P/'ball-graphics.mov'
 if out.exists():raise SystemExit('Choose a new graphics output')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-f','rawvideo','-pixel_format','rgba','-video_size',f'{W}x{H}','-framerate','24','-i','pipe:0','-an','-c:v','qtrle','-pix_fmt','argb',str(out)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(3000):proc.stdin.write(frame(i/24).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Graphics encoding failed')
 for t in [18.4,31.95,46.2,53,70.25,83.4]:frame(t).save(P/f'graphics-{t:.2f}.png')
 print(out)
