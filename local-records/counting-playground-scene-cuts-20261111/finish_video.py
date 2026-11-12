"""Export scene changes between quantities, fixed foreground layering and original AAC."""
import hashlib,json,subprocess
from pathlib import Path
from cut_sources import segments,P
lock=json.loads((P/'source-lock.json').read_text());audio=Path(lock['audio'])
assert hashlib.sha256(audio.read_bytes()).hexdigest()==lock['sha256']
shots=segments();cmd=['ffmpeg','-v','error','-n','-threads','4'];filters=[]
for i,s in enumerate(shots):
 cmd+=['-i',s['video']];lo=s['source_start'];hi=lo+s['end']-s['start']
 filters.append(f'[{i}:v]trim=start_frame={lo}:end_frame={hi},setpts=PTS-STARTPTS[v{i}]')
n=len(shots);cmd+=['-i',str(P/'occluded-balls.mov'),'-i',str(audio.with_suffix('.m4a'))]
filters.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[base]')
filters.append(f'[base][{n}:v]overlay=x=430:y=305:eof_action=pass,format=yuv420p[v]')
out=Path('/mnt/mongo-raid/shared/Videos/JE/YouTube/Baby JE - Counting to Five - Playground Scene Cuts v4.mp4')
cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-map',f'{n+1}:a:0','-c:v','libx264','-crf','18','-preset','fast','-threads','4','-r','24','-c:a','copy','-t','125','-movflags','+faststart',str(out)]
subprocess.run(cmd,check=True)
def aac_hash(path):
 return hashlib.sha256(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','copy','-f','data','pipe:1'])).hexdigest()
assert aac_hash(out)==aac_hash(audio.with_suffix('.m4a'))
receipt={'status':'owner_review_pending','file':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':125,'frames':3000,'audio_packets_identical':True,'audio_regenerated':False,'new_sfx_added':False,'edit_plan':json.loads((P/'edit-plan.json').read_text()),'foreground_check':json.loads((P/'occlusion-report.json').read_text()),'previous_crossing_regression':json.loads((P/'crossing-regression.json').read_text())}
(P/'delivery-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');out.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(out)
