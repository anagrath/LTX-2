"""Join fresh outdoor LTX scenes, add physical ground balls, preserve approved AAC."""
import hashlib,json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
SOURCE=P.parent/"je-counting-yard-20261111"
SHARED=Path('/mnt/mongo-raid/shared/Videos/JE/YouTube')
lock=json.loads((SOURCE/'source-lock.json').read_text());audio=Path(lock['audio'])
assert hashlib.sha256(audio.read_bytes()).hexdigest()==lock['audio_sha256']
manifest=json.loads((SOURCE/'scene-manifest.json').read_text())
command=['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','4']
filters=[];reports=[]
for i,record in enumerate(manifest):
 folder=SOURCE/f'scene-{i+1}'
 result=json.loads((folder/'render/result.json').read_text())
 assert result['status']=='completed' and result['audio_sha256']==record['audio_sha256']
 reports.append(result)
 command+=['-i',str(folder/'render/video.mp4')]
 frames=record['scene']['end_frame']-record['scene']['start_frame']
 filters.append(f'[{i}:v]trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]')
command+=['-i',str(P/'ground-balls-occluded.mov'),'-i',str(audio.with_suffix('.m4a'))]
filters.append('[v0][v1][v2][v3]concat=n=4:v=1:a=0[base]')
filters.append('[base][4:v]overlay=x=430:y=305:eof_action=pass,format=yuv420p[v]')
out=SHARED/'Baby JE - Counting to Five - Sunny Yard v3.mp4'
command+=['-filter_complex',';'.join(filters),'-map','[v]','-map','5:a:0','-c:v','libx264','-crf','18','-preset','fast','-threads','4','-r','24','-c:a','copy','-t','125','-movflags','+faststart',str(out)]
subprocess.run(command,check=True)
def aac_hash(f):
 return hashlib.sha256(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a:0','-c:a','copy','-f','data','pipe:1'])).hexdigest()
assert aac_hash(out)==aac_hash(audio.with_suffix('.m4a')),'Approved AAC packets changed'
receipt={'status':'outdoor_revision_for_owner_review','file':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':125,'audio_source':str(audio.with_suffix('.m4a')),'audio_packets_identical':True,'audio_regenerated':False,'sfx_added':False,'visuals':'Same outdoor footage and ball motion with foreground occlusion corrected', 'occlusion_report':str(P/'occlusion-report.json'),'reference_provenance':json.loads((SOURCE/'reference-provenance.json').read_text()),'render_reports':reports,'graphics_timeline':json.loads((SOURCE/'graphics-timeline.json').read_text())}
(P/'delivery-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
out.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(out)
