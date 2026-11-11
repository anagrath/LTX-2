"""Owner-authorized one-second pause after How many? in the existing ACE take."""
from pathlib import Path
import json,subprocess,hashlib
import numpy as np
R=Path(__file__).resolve().parent
source=Path('/mnt/mongo-raid/shared/Videos/JE/Baby JE - Counting to Five - One Take - Landscape.mp4')
master=Path('/mnt/mongo-raid/shared/Audio/Music/Baby JE - Counting to Five - One Take.wav')
land=source.with_name('Baby JE - Counting to Five - One Take - Pause v2 - Landscape.mp4')
port=source.with_name('Baby JE - Counting to Five - One Take - Pause v2 - Portrait.mp4')
wav=master.with_name('Baby JE - Counting to Five - One Take - Pause v2.wav')
cut_frame=125;cut=cut_frame/24;pause=1;hold=24
# Boundary selected in a measured quiet gap after the question, before Count the balls.
sr=48000;a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(master),'-f','f32le','-ar',str(sr),'-ac','2','pipe:1']),dtype=np.float32).reshape(-1,2);sample=round(cut*sr);before=a[:sample].copy();after=a[sample:].copy();fade=round(sr*.003)
before[-fade:]*=np.linspace(1,0,fade,dtype=np.float32)[:,None];after[:fade]*=np.linspace(0,1,fade,dtype=np.float32)[:,None]
b=np.concatenate([before,np.zeros((sr*pause,a.shape[1]),dtype=np.float32),after]);subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','2','-i','pipe:0','-c:a','pcm_s16le',str(wav)],input=b.tobytes(),check=True)
# Extend the existing picture at the same boundary; all later frames shift exactly24 frames.
filters=f'[0:v]split=2[head][tail];[head]trim=end_frame={cut_frame},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop={hold}[h];[tail]trim=start_frame={cut_frame},setpts=PTS-STARTPTS[t];[h][t]concat=n=2:v=1:a=0[v];[1:a]apad[a]'
duration=132.54166666666666
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-i',str(source),'-i',str(wav),'-filter_complex',filters,'-map','[v]','-map','[a]','-t',str(duration),'-c:v','libx264','-preset','fast','-crf','18','-threads','8','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(land)]
subprocess.run(cmd,check=True)
f='[0:v]split=2[left][board];[left]crop=512:576:0:0,scale=534:600,pad=576:600:21:0:color=0xfff5e0[top];[board]crop=438:322:515:122,scale=576:424[bottom];[top][bottom]vstack=inputs=2[v]'
pc=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-i',str(land),'-filter_complex',f,'-map','[v]','-map','0:a:0','-c:v','libx264','-preset','fast','-crf','18','-threads','8','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(port)]
subprocess.run(pc,check=True)
record={'source_video':str(source),'source_ACE_master':str(master),'source_sha256':hashlib.sha256(master.read_bytes()).hexdigest(),'cut_seconds':cut,'inserted_pause_seconds':pause,'cut_frame':cut_frame,'added_frames':hold,'output_landscape':str(land),'output_portrait':str(port),'output_audio':str(wav),'method':'Same full ACE performance, single one-second silent pause in quiet speech boundary;3ms fades at insertion to avoid clicks. No words removed/replaced or tempo changes. Picture holds at the same boundary; all subsequent picture/graphics shift together. Source versions preserved.','commands':[cmd,pc]}
for kind,p in [('landscape',land),('portrait',port)]:record[kind+'_probe']=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))
assert np.array_equal(b[:sample-fade],a[:sample-fade]) and np.array_equal(b[sample+sr*pause+fade:],a[sample+fade:])
record['validation']={'exact_source_samples_outside_boundary_fades':True,'speech_removed':False,'pause_samples':sr,'expected_video_frames':3181}
for kind in ['landscape','portrait']:
 v=next(v for v in record[kind+'_probe']['streams'] if v['codec_type']=='video');assert int(v['nb_read_frames'])==3181 and v['codec_name']=='h264'
(R/'edit-record.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:record[k] for k in ['output_landscape','output_portrait','cut_seconds','inserted_pause_seconds']},indent=2),flush=True)
