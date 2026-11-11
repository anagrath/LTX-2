"""Export the reviewed one-take performance with a gentle held visual ending."""
from pathlib import Path
import json,subprocess,sys,hashlib
ROOT=Path(__file__).parent;slug=sys.argv[1];f=ROOT/slug
names={'counting':'Counting to Five','shapes':'Name the Shapes','comparison':'More and Fewer'}
shared=Path('/mnt/mongo-raid/shared');title='Baby JE - '+names[slug]+' - One Take'
# Composer writes this intermediate so export can add a silent held frame without touching dialogue.
source=f/'composed.mp4';land=shared/'Videos/JE'/f'{title} - Landscape.mp4';port=shared/'Videos/JE'/f'{title} - Portrait.mp4'
job=json.loads((f/'render-job.json').read_text());duration=job['num_frames']/24
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-i',str(source),'-vf',f'tpad=stop_mode=clone:stop_duration=1.5,fade=t=out:st={duration+.5}:d=1','-af','apad=pad_dur=1.5','-t',str(duration+1.5),'-c:v','libx264','-preset','fast','-crf','18','-threads','8','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(land)]
subprocess.run(cmd,check=True)
filters='[0:v]split=2[left][board];[left]crop=512:576:0:0,scale=534:600,pad=576:600:21:0:color=0xfff5e0[top];[board]crop=438:322:515:122,scale=576:424[bottom];[top][bottom]vstack=inputs=2[v]'
pcmd=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-i',str(land),'-filter_complex',filters,'-map','[v]','-map','0:a:0','-c:v','libx264','-preset','fast','-crf','18','-threads','8','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(port)]
subprocess.run(pcmd,check=True)
receipt=json.loads((f/'audio-receipt.json').read_text());wav=Path(receipt['details']['audios'][0]['path']);master=shared/'Audio/Music'/f'{title}.wav'
# Copy once for direct access; retain raw receipt path for reproducibility until cleanup decisions.
import shutil
shutil.copy2(wav,master)
record={'episode':slug,'single_ACE_source':str(wav),'source_sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'audio_master':str(master),'landscape':str(land),'portrait':str(port),'whole_performance_preserved':True,'postproduction':'Exact educational overlays; full source audio, 1.5s silent held ending and visual fade; no performance splices or tempo changes.','commands':[cmd,pcmd]}
for name,path in [('landscape',land),('portrait',port)]:
 record[name+'_probe']=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]))
(f/'export-record.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:record[k] for k in ['episode','landscape','portrait']},indent=2),flush=True)
