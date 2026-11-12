"""Composite exact counting graphics and copy the approved AAC soundtrack."""
import hashlib,json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=Path('/mnt/mongo-raid/shared/Videos/JE/YouTube')
LOCK=json.loads((P/'source-lock.json').read_text())
audio=Path(LOCK['audio'])
assert hashlib.sha256(audio.read_bytes()).hexdigest()==LOCK['audio_sha256']
render=P/'render/video.mp4';graphics=P/'ball-graphics.mov'
report=json.loads((P/'render/result.json').read_text())
assert report['status']=='completed' and report['audio_sha256']==LOCK['audio_sha256']
assert report['frames']==3001
out=ROOT/'Baby JE - Counting to Five - LTX First Cut v1.mp4'
if out.exists():raise SystemExit('Refusing to overwrite first-cut output')
master=audio.with_suffix('.m4a')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','4','-i',str(render),'-i',str(graphics),'-i',str(master),'-filter_complex','[0:v][1:v]overlay=x=523:y=120:eof_action=pass,trim=duration=125,format=yuv420p[v]','-map','[v]','-map','2:a:0','-c:v','libx264','-preset','fast','-crf','18','-threads','4','-c:a','copy','-t','125','-movflags','+faststart',str(out)],check=True)
def audio_hash(path):
 data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','copy','-f','data','pipe:1'])
 return hashlib.sha256(data).hexdigest()
assert audio_hash(out)==audio_hash(master),'AAC packets changed'
receipt={'status':'first_cut_for_owner_review','file':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':125,'graphics':'Exact quantities and count highlights on fixed board; no lettering','audio_source':str(master),'audio_packets_identical':True,'audio_regenerated':False,'sfx_added':False,'render_report':report,'graphics_timeline':json.loads((P/'graphics-timeline.json').read_text())}
(out.with_suffix('.json')).write_text(json.dumps(receipt,indent=2)+'\n')
(P/'delivery-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(out)
