"""Exact-quantity outdoor balls with ground shadows, rolls and counted bounces."""
import json,math,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent
OLD=P.parent/'je-counting-video-20261111'
TIMELINE=json.loads((OLD/'graphics-timeline.json').read_text())
W,H=570,240
ORIGIN=(430,305)
COLORS=[(232,83,79),(57,146,226),(244,187,53),(65,177,128),(163,105,216)]

def sprite(color):
 S=3;r=29*S
 im=Image.new('RGBA',(r*2+4*S,r*2+4*S));d=ImageDraw.Draw(im)
 for y in range(2*r):
  yy=(y-r)/r
  for x in range(2*r):
   xx=(x-r)/r;rr=xx*xx+yy*yy
   if rr<=1:
    light=max(.44,min(1.2,1.02-.22*xx-.27*yy-.16*rr))
    im.putpixel((x+2*S,y+2*S),tuple(min(255,int(c*light)) for c in color)+(255,))
 d.ellipse((12*S,10*S,24*S,17*S),fill=(255,255,255,145))
 return im.resize((62,62),Image.Resampling.LANCZOS)
SPRITES=[sprite(c) for c in COLORS]
SHADOW=Image.new('RGBA',(100,34));d=ImageDraw.Draw(SHADOW)
d.ellipse((9,8,90,25),fill=(38,48,16,105));SHADOW=SHADOW.filter(ImageFilter.GaussianBlur(3))

def frame(t):
 section=next(x for x in TIMELINE['sections'] if x['start_s']<=t<x['end_s'])
 n=section['quantity'];spacing=78
 if 50.74<=t<59.94:
  u=max(0,min(1,(t-50.74)/(53-50.74)));spacing+=62*(u*u*(3-2*u))
 im=Image.new('RGBA',(W,H))
 for i in range(n):
  x=740+(i-(n-1)/2)*spacing-ORIGIN[0]
  if n==1 and 19.4<=t<21.52:
   u=(t-19.4)/(21.52-19.4);x-=125*(u*u*(3-2*u))
  ground=470-ORIGIN[1];jump=0
  # Only the most recently counted ball bounces: adjacent words stay distinct.
  prior=[c for c in TIMELINE['counts'] if c['time_s']<=t]
  if prior:
   c=prior[-1];u=(t-c['time_s'])/.55
   if c['ball']==i+1 and 0<=u<1:jump=38*math.sin(math.pi*u)
  shadow=SHADOW.copy()
  if jump:shadow.putalpha(shadow.getchannel('A').point(lambda a:int(a*(1-.35*jump/38))))
  im.alpha_composite(shadow,(round(x-40),round(ground-10)))
  im.alpha_composite(SPRITES[i],(round(x-31),round(ground-60-jump)))
  # Tiny ground blades cross the contact edge, without masking a bouncing ball.
  if jump<1:
   d=ImageDraw.Draw(im)
   for k in range(7):
    bx=x-22+k*7;h=2+(i+k)%4
    d.line((bx,ground,bx+2,ground-h),fill=(108+(k%3)*9,141+(i%2)*8,33,190),width=1)
 return im

if __name__=='__main__':
 out=P/'ground-balls.mov'
 if out.exists():raise SystemExit('Refusing to overwrite ground graphics')
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-f','rawvideo','-pixel_format','rgba','-video_size',f'{W}x{H}','-framerate','24','-i','pipe:0','-an','-c:v','qtrle','-pix_fmt','argb',str(out)],stdin=subprocess.PIPE)
 try:
  for i in range(3000):proc.stdin.write(frame(i/24).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Graphics encode failed')
 print(out)
 (P/'graphics-timeline.json').write_text(json.dumps(dict(TIMELINE,placement={'origin':ORIGIN,'ground_y':470,'center_x':740},style='Physical colored balls on lawn, contact shadows and grass-edge occlusion, no board or counting rings',animation='Counted ball bounces; one ball rolls toward JE during verse one; same three spread during bridge'),indent=2)+'\n')
