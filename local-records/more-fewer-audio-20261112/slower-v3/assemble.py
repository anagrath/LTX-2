"""Slower native Qwen sentences plus original ACE song and brand backing."""
import json,hashlib,subprocess,math
from pathlib import Path
import numpy as np
import soundfile as sf
p=Path(__file__).resolve().parent;root=p.parent;sr=48000
read=lambda f:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ar',str(sr),'-ac','2','-f','f32le','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
def active_rms(a):
 b=a[:len(a)//12000*12000].reshape(-1,12000,2);powers=np.mean(b*b,axis=(1,2));return float(np.sqrt(powers[powers>powers.max()*.05].mean()))
def join(a,b,n):
 ramp=np.linspace(0,1,n)[:,None];return np.concatenate([a[:-n],a[-n:]*(1-ramp)+b[:n]*ramp,b[n:]])
bedpath=Path('/mnt/mongo-raid/shared/Audio/Voices/JE/Performance References/JE Intro - ACE Backing and Giggles v1.wav');bed=read(bedpath)
def mix_bookend(section):
 v=read(p/f'{section}-slower-v3.wav');b=bed.copy()
 while len(b)<len(v):b=join(b,bed,round(.25*sr))
 b=b[:len(v)].copy();gain=active_rms(v)*10**(-16/20)/np.sqrt(np.mean(b*b));b*=gain
 n=round(.15*sr);b[:n]*=np.linspace(0,1,n)[:,None];n=round(.6*sr);b[-n:]*=np.linspace(1,0,n)[:,None]
 mixed=b+v;assert abs(mixed).max()<1
 sf.write(p/f'{section}-mix-v3.wav',mixed,sr,subtype='PCM_24');return mixed
intro=mix_bookend('intro');outro=mix_bookend('outro');teaching=read(p/'teaching-slower-v3.wav')
old=json.loads((root/'assembly.json').read_text());source=Path(old['song_source']);song=read(source)
start=round(52.8*sr);bar_start=round(53*sr);cut=round((53+4*60/112)*sr);bar=song[bar_start:cut];cross=round(.02*sr)
# Add only instrumental bars until the longer teaching passage fits comfortably.
repeats=math.ceil((len(teaching)/sr+1.2-(57.48-52.8))/((len(bar)-cross)/sr))
left=song[:cut]
for _ in range(repeats):left=join(left,bar,cross)
expanded=join(left,song[cut:],cross);extension=(len(expanded)-len(song))/sr
end=start+len(teaching);assert end/sr+.3<57.48+extension
expanded*=10**(old['song_gain_db']/20)
duck=min(1.,active_rms(teaching)*10**(-16/20)/active_rms(expanded[start:end]));env=np.ones(len(expanded));env[start:end]=duck
ramp=round(.3*sr);env[start-ramp:start]=np.linspace(1,duck,ramp);env[end:end+ramp]=np.linspace(duck,1,ramp)
expanded*=env[:,None];expanded[start:end]+=teaching
n=round(.4*sr);expanded[-n:]*=np.linspace(1,0,n)[:,None]
sf.write(p/'song-with-teaching-v3.wav',expanded,sr,subtype='PCM_24')
master=np.concatenate([intro,expanded,outro]);assert np.isfinite(master).all() and abs(master).max()<1
out=root/'Baby JE - More Fewer or the Same - Audio Review v3.wav';assert not out.exists();sf.write(out,master,sr,subtype='PCM_24')
subprocess.run(['ffmpeg','-v','error','-i',str(out),'-c:a','aac','-b:a','192k',str(out.with_suffix('.m4a'))],check=True)
receipt={'status':'awaiting_owner_listening','revision':'v3 slower spoken delivery','master':str(out),'master_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':len(master)/sr,'peak_dbfs':20*np.log10(abs(master).max()),'intro_s':len(intro)/sr,'previous_intro_s':7.28,'teaching_s':len(teaching)/sr,'outro_s':len(outro)/sr,'method':'Whole sentences freshly generated with native Qwen word-boundary punctuation; explicit between-sentence and question response pauses; no speech waveform stretching.','song_source':str(source),'song_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'song_gain_db':old['song_gain_db'],'instrumental_bars_repeated':repeats,'instrumental_extension_s':extension,'instrumental_source_bounds_s':[bar_start/sr,cut/sr],'sung_word_timing_unchanged_within_each_part':True,'teaching_master_start_s':(len(intro)+start)/sr,'teaching_music_duck_db':20*np.log10(duck),'original_brand_backing':str(bedpath),'backing_sha256':hashlib.sha256(bedpath.read_bytes()).hexdigest(),'sections':[{'name':'intro','start_s':0,'end_s':len(intro)/sr},{'name':'song plus teaching','start_s':len(intro)/sr,'end_s':(len(intro)+len(expanded))/sr},{'name':'outro','start_s':(len(intro)+len(expanded))/sr,'end_s':len(master)/sr}],'episode_target_minutes':5,'owner_audio_approved':False,'episode_video_authorized':False,'perceptual_listening_by_agent':False}
(root/'assembly-v3.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
