"""Probe source-color foreground matting in the lawn ball area."""
from pathlib import Path
import subprocess,sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
SOURCE=P.parent/'je-counting-yard-20261111'
sys.path.insert(0,str(SOURCE))
from make_ground_balls import frame as balls
ORIGIN=(430,305);W,H=570,240

def matte(rgb):
 f=rgb.astype(np.float32);r,g,b=np.moveaxis(f,-1,0)
 score=(2*g-r-b)/(r+g+b+1)
 candidate=score<.24
 candidate=ndi.binary_closing(candidate,structure=np.ones((3,3)),border_value=0)
 # Closing must not discard actual foreground touching the crop edge.
 candidate[:,:2]=score[:,:2]<.24
 labels,n=ndi.label(candidate)
 touching=np.unique(labels[:,:3]);touching=touching[touching!=0]
 if not len(touching):return np.zeros((H,W),np.float32)
 sizes=np.bincount(labels.ravel())
 touching=touching[sizes[touching]>=50]
 fg=np.isin(labels,touching)
 fg=ndi.binary_fill_holes(fg)
 return ndi.gaussian_filter(fg.astype(np.float32),.5)

def source_frame(t):
 bounds=[(0,36),(36,60),(60,90),(90,125)]
 for i,(lo,hi) in enumerate(bounds,1):
  if lo<=t<hi:
   data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t-lo),'-i',str(SOURCE/f'scene-{i}/render/video.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
   return np.frombuffer(data,np.uint8).reshape(576,1024,3).copy()

def composite(rgb,overlay):
 out=rgb.copy();crop=out[305:545,430:1000].astype(np.float32)
 alpha=overlay[:,:,3:4].astype(np.float32)/255
 out[305:545,430:1000]=(crop*(1-alpha)+overlay[:,:,:3]*alpha).round().astype(np.uint8)
 return out

if __name__=='__main__':
 stamps=[23.5,34.5,45,54,81,83.5,103,118]
 sheet=Image.new('RGB',(1024,288*len(stamps)))
 for j,t in enumerate(stamps):
  rgb=source_frame(t);overlay=np.array(balls(t));m=matte(rgb[305:545,430:1000])
  corrected=overlay.copy();corrected[:,:,3]=np.round(overlay[:,:,3]*(1-m)).astype(np.uint8)
  for col,o in enumerate([overlay,corrected]):
   im=Image.fromarray(composite(rgb,o)).resize((512,288))
   ImageDraw.Draw(im).text((8,8),f'{t:.2f}s '+('before' if col==0 else 'occlusion correction'),fill='white',stroke_width=2,stroke_fill='black')
   sheet.paste(im,(col*512,j*288))
  if t==83.5:
   Image.fromarray((m*255).astype(np.uint8)).save(P/'matte-83.5.png')
   Image.fromarray(composite(rgb,corrected)).save(P/'corrected-83.5.png')
 sheet.save(P/'matte-probe.jpg')
 print(P/'matte-probe.jpg')
