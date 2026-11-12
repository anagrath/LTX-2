"""Protect JE throughout each new shot; no dependency on the crop boundary."""
import hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
from foreground import matte,H,W
from cut_sources import segments,P,OLD

def read_exact(stream,n):
 data=bytearray()
 while len(data)<n:
  b=stream.read(n-len(data))
  if not b:raise EOFError(f'Only {len(data)} of {n} expected bytes')
  data.extend(b)
 return data

if __name__=='__main__':
 out=P/'occluded-balls.mov'
 if out.exists():raise SystemExit('Choose a new overlay output')
 start=time.perf_counter()
 source_segments=segments()
 overlay=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(OLD/'ground-balls.mov'),'-f','rawvideo','-pix_fmt','rgba','pipe:1'],stdout=subprocess.PIPE)
 encoder=subprocess.Popen(['ffmpeg','-v','error','-n','-threads','2','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','24','-i','pipe:0','-an','-c:v','qtrle','-pix_fmt','argb',str(out)],stdin=subprocess.PIPE)
 rows=[];idx=0
 try:
  for s in source_segments:
   length=s['end']-s['start'];lo=s['source_start']
   decoder=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',s['video'],'-vf',f'trim=start_frame={lo}:end_frame={lo+length},crop=570:240:430:305','-an','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
   try:
    for local in range(length):
     rgb=np.frombuffer(read_exact(decoder.stdout,W*H*3),np.uint8).reshape(H,W,3)
     a=np.frombuffer(read_exact(overlay.stdout,W*H*4),np.uint8).reshape(H,W,4).copy()
     before=a[:,:,3].copy();m=matte(rgb);a[:,:,3]=np.round(before*(1-m)).astype(np.uint8)
     assert not np.any(a[:,:,3][m>.999])
     assert np.array_equal(a[:,:,3][m==0],before[m==0])
     count=int(np.count_nonzero((before>200)&(a[:,:,3]<128)))
     if count:rows.append({'frame':idx,'time_s':idx/24,'shot':s['id'],'pixels_occluded':count})
     encoder.stdin.write(a.tobytes());idx+=1
   finally:
    decoder.stdout.close()
    if decoder.wait():raise RuntimeError(f"Decode failed for {s['id']}")
   print('Processed',s['id'],idx,'frames',flush=True)
 finally:
  encoder.stdin.close();overlay.stdout.close()
 if encoder.wait() or overlay.wait():raise RuntimeError('Overlay encode/decode failed')
 assert idx==3000
 report={'frames':idx,'affected_frames':len(rows),'method':'All qualifying foreground components inside the lawn graphics crop, including components that touch no edge; filled interiors and half-pixel soft edge.','wall_s':time.perf_counter()-start,'largest_occlusions':sorted(rows,key=lambda x:x['pixels_occluded'],reverse=True)[:30],'foreground_core_alpha_zero_all_frames':True,'unmasked_alpha_unchanged_all_frames':True,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
 (P/'occlusion-report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report),flush=True)
