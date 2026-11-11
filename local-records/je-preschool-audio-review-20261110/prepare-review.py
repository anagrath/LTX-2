"""Publish audio-only review copies. Never submit video jobs."""
from pathlib import Path
import json,time,subprocess,hashlib,shutil
r=Path(__file__).resolve().parent;shared=Path('/mnt/mongo-raid/shared/Audio/Music');entries=[]
for slug,title in [('counting','Counting to Five'),('shapes','Name the Shapes'),('comparison','More and Fewer')]:
 f=r/slug
 while True:
  try:
   d=json.loads((f/'audio-receipt.json').read_text())
   if d.get('status')=='completed':break
  except (FileNotFoundError,json.JSONDecodeError):pass
  time.sleep(2)
 source=Path(d['details']['audios'][0]['path']);wav=shared/f'Baby JE - {title} - Audio Review v3.wav';audio=wav.with_suffix('.m4a')
 shutil.move(source,wav);source.symlink_to(wav)
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-i',str(wav),'-c:a','aac','-b:a','192k','-movflags','+faststart',str(audio)],check=True)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(audio)]));assert not any(s['codec_type']=='video' for s in probe['streams'])
 e={'episode':slug,'title':title,'source':str(source),'master':str(wav),'listen':str(audio),'sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'duration_s':float(probe['format']['duration']),'owner_approved':False,'video_authorized':False}
 entries.append(e);(f/'review-copy.json').write_text(json.dumps(e,indent=2)+'\n');print(slug,'REVIEW_COPY_READY',flush=True)
(r/'approval.json').write_text(json.dumps({'status':'Awaiting owner listening and explicit approval for each episode. No video generation is authorized.','episodes':entries,'video_generation_allowed':False},indent=2)+'\n')
