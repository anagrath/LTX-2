"""Cut JE's source silhouette out of the ball layer for correct foreground occlusion."""
import hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
from probe_matte import matte,W,H,SOURCE,P


def read_exact(stream,n):
 data=bytearray()
 while len(data)<n:
  chunk=stream.read(n-len(data))
  if not chunk:raise EOFError(f'Expected {n} bytes, got {len(data)}')
  data.extend(chunk)
 return data


def main():
 out=P/'ground-balls-occluded.mov'
 if out.exists():raise SystemExit('Refusing to overwrite corrected graphics')
 start=time.perf_counter()
 overlay=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(SOURCE/'ground-balls.mov'),'-f','rawvideo','-pix_fmt','rgba','pipe:1'],stdout=subprocess.PIPE)
 encoder=subprocess.Popen(['ffmpeg','-v','error','-n','-threads','2','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','24','-i','pipe:0','-an','-c:v','qtrle','-pix_fmt','argb',str(out)],stdin=subprocess.PIPE)
 records=json.loads((SOURCE/'scene-manifest.json').read_text())
 rows=[];index=0
 try:
  for scene,record in enumerate(records,1):
   frames=record['scene']['end_frame']-record['scene']['start_frame']
   decoder=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(SOURCE/f'scene-{scene}/render/video.mp4'),'-vf',f'trim=end_frame={frames},crop={W}:{H}:430:305','-an','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
   try:
    for local in range(frames):
     rgb=np.frombuffer(read_exact(decoder.stdout,W*H*3),np.uint8).reshape(H,W,3)
     rgba=np.frombuffer(read_exact(overlay.stdout,W*H*4),np.uint8).reshape(H,W,4).copy()
     old=rgba[:,:,3].copy();m=matte(rgb)
     rgba[:,:,3]=np.round(old*(1-m)).astype(np.uint8)
     assert not np.any(rgba[:,:,3][m>.999]),'Foreground core not fully protected'
     assert np.array_equal(rgba[:,:,3][m==0],old[m==0]),'Unrelated graphics changed'
     changed=int(np.count_nonzero((old>200)&(rgba[:,:,3]<128)))
     if changed:rows.append({'frame':index,'time_s':round(index/24,4),'scene':scene,'solid_ball_pixels_occluded':changed})
     encoder.stdin.write(rgba.tobytes());index+=1
   finally:
    decoder.stdout.close()
    if decoder.wait():raise RuntimeError(f'Scene {scene} decoder failed')
   print(f'Scene {scene}: {index} frames processed',flush=True)
 finally:
  encoder.stdin.close();overlay.stdout.close()
 if encoder.wait() or overlay.wait():raise RuntimeError('Overlay encode/decode failed')
 assert index==3000
 report={'status':'completed','method':'Lawn chroma separation, left-connected foreground components, filled interior and half-pixel soft edge; applied to original source scenes before compositing.','frames':index,'fps':24,'affected_frames':len(rows),'largest_occlusions':sorted(rows,key=lambda x:x['solid_ball_pixels_occluded'],reverse=True)[:20],'affected_frame_details':rows,'source_overlay_sha256':hashlib.sha256((SOURCE/'ground-balls.mov').read_bytes()).hexdigest(),'corrected_overlay':str(out),'corrected_overlay_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'wall_s':time.perf_counter()-start,'validation':'Every frame checked: foreground core alpha=0 and pixels outside the matte retain original alpha.'}
 (P/'occlusion-report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['frames','affected_frames','wall_s','largest_occlusions']}),flush=True)

if __name__=='__main__':main()
