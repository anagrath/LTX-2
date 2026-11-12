"""Replace only the introduction, preserving the entire remainder sample-for-sample."""
import json,hashlib,shutil,subprocess,re
from pathlib import Path
import numpy as np
import soundfile as sf
p=Path(__file__).resolve().parent;sr=48000
bedpath=Path('/mnt/mongo-raid/shared/Audio/Voices/JE/Performance References/JE Intro - ACE Backing and Giggles v1.wav')
read=lambda f:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ar',str(sr),'-ac','2','-f','f32le','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
v=read(p/'intro-v2-dry.wav');b=read(bedpath)
assert len(v)<len(b), 'New intro exceeds existing backing; extend music before mixing'
frames=v[:len(v)//12000*12000].reshape(-1,12000,2);powers=np.mean(frames**2,axis=(1,2));rms=np.sqrt(powers[powers>powers.max()*.05].mean());gain=float(rms*10**(-16/20)/np.sqrt(np.mean(b*b)));b*=gain
fade=round(.15*sr);b[:fade]*=np.linspace(0,1,fade)[:,None];fade=round(.45*sr);b[-fade:]*=np.linspace(1,0,fade)[:,None]
intro=b.copy();intro[:len(v)]+=v;assert abs(intro).max()<1
sf.write(p/'intro-v2-mix.wav',intro,sr,subtype='PCM_24')
old,rate=sf.read(p/'Baby JE - More Fewer or the Same - Audio Review v1.wav',dtype='float64',always_2d=True);assert rate==sr
intro,_=sf.read(p/'intro-v2-mix.wav',dtype='float64',always_2d=True)
master=np.concatenate([intro,old[10*sr:]])
out=p/'Baby JE - More Fewer or the Same - Audio Review v2.wav';assert not out.exists();sf.write(out,master,sr,subtype='PCM_24')
check,_=sf.read(out,dtype='float64',always_2d=True);assert np.array_equal(check[10*sr:],old[10*sr:])
subprocess.run(['ffmpeg','-v','error','-i',str(out),'-c:a','aac','-b:a','192k',str(out.with_suffix('.m4a'))],check=True)
r=json.loads((p/'assembly.json').read_text());r.update(master=str(out),revision='v2: owner rewritten intro compares numbers, avoids group language in introduction',master_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),intro_text=json.loads((p/'intro-v2-job.json').read_text())['text'],intro_source=str(p/'intro-v2-dry.wav'),intro_duration_s=len(v)/sr,intro_backing_gain_db=20*np.log10(gain),song_teaching_outro_PCM_identical_to_v1=True,unchanged_PCM_source_bounds_s=[10.,len(old)/sr],peak_dbfs=20*np.log10(abs(master).max()),owner_audio_approved=False)
(p/'assembly-v2.json').write_text(json.dumps(r,indent=2)+'\n')
s=json.loads((p/'script.json').read_text());s['narration']['intro']=r['intro_text'];(p/'script-v2.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps({'master':str(out),'duration_s':len(master)/sr,'new_intro_duration_s':len(v)/sr,'remainder_pcm_identical':True,'peak_dbfs':r['peak_dbfs']}))
