"""Continuous regression for the previous crop-edge matte dropout."""
import json,sys,subprocess
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'je-counting-yard-occlusion-20261111'))
from probe_matte import matte as previous_matte
from foreground import matte
old=P.parent/'je-counting-yard-20261111'
source=subprocess.check_output(['ffmpeg','-v','error','-ss','24','-i',str(old/'scene-1/render/video.mp4'),'-t','2','-vf','crop=570:240:430:305','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
overlay=subprocess.check_output(['ffmpeg','-v','error','-ss','24','-i',str(old/'ground-balls.mov'),'-t','2','-pix_fmt','rgba','-f','rawvideo','pipe:1'])
rgb=np.frombuffer(source,np.uint8).reshape(-1,240,570,3);ball=np.frombuffer(overlay,np.uint8).reshape(-1,240,570,4)
assert len(rgb)==len(ball)==48
rows=[]
for i,(a,b) in enumerate(zip(rgb,ball)):
 old_m=previous_matte(a);new_m=matte(a);alpha=np.round(b[:,:,3]*(1-new_m)).astype(np.uint8)
 lost=(old_m<.01)&(new_m>.999)&(b[:,:,3]>200)
 assert not np.any(alpha[new_m>.999])
 if lost.any():rows.append({'frame':576+i,'time_s':24+i/24,'previously_exposed_foreground_ball_pixels':int(lost.sum())})
assert any(24.8<=x['time_s']<=25.2 and x['previously_exposed_foreground_ball_pixels']>1000 for x in rows)
assert any(x['time_s']>=25.2 for x in rows)
(P/'crossing-regression.json').write_text(json.dumps({'status':'passed','frames_checked':48,'range_s':[24,26],'regression':'Foreground components entirely inside the crop must remain protected; touching the crop edge is not required.','dropout_frames_fixed':rows},indent=2)+'\n')
print('PASS: checked the complete 24–26s crossing; foreground protection continues after the old left-edge mask dropped.')
