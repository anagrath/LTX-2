"""Audio-only assembly; preserve spoken words and all original sung sections."""
import json,subprocess,hashlib
from pathlib import Path
import numpy as np
import soundfile as sf
p=Path(__file__).resolve().parent;sr=48000
read=lambda f:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ar',str(sr),'-ac','2','-f','f32le','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
def active_rms(a):
 b=a[:len(a)//12000*12000].reshape(-1,12000,2);power=np.mean(b*b,axis=(1,2));return float(np.sqrt(power[power>power.max()*.05].mean()))
r=json.loads((p/'ace-receipt-take1.json').read_text());source=Path(r['details']['audios'][0]['path']);song=read(source)
intro=read(p/'intro-mix.wav');outro=read(p/'outro-mix.wav');voice=read(p/'teaching-dry.wav')
# A single 112-BPM instrumental bar, entirely between verse two and verse three.
# Raw ASR word endpoints: 'catch' ends52.24; 'Now' starts57.48.
bar_start=53.;bar_end=53.+4*60/112;cut=round(bar_end*sr);bar=song[round(bar_start*sr):cut].copy();cross=round(.02*sr)
def join(a,b,n):
 ramp=np.linspace(0,1,n)[:,None];return np.concatenate([a[:-n],a[-n:]*(1-ramp)+b[:n]*ramp,b[n:]])
left=join(song[:cut],bar,cross);expanded=join(left,song[cut:],cross);added=(len(expanded)-len(song))/sr
# Match song average level to the narration without changing timing or syllables.
song_gain=active_rms(read(p/'intro-dry.wav'))/active_rms(expanded);expanded*=song_gain
start=round(52.8*sr);end=start+len(voice);ramp=round(.25*sr)
assert end/sr < 57.48+added-.2
bg=active_rms(expanded[start:end]);duck=min(1.,active_rms(voice)*10**(-16/20)/bg)
env=np.ones(len(expanded));env[start:end]=duck
env[start-ramp:start]=np.linspace(1,duck,ramp);env[end:end+ramp]=np.linspace(duck,1,ramp)
expanded*=env[:,None];expanded[start:end]+=voice
# Musical end fades stay outside known first/last sung words.
expanded[-round(.4*sr):]*=np.linspace(1,0,round(.4*sr))[:,None]
sf.write(p/'song-with-teaching.wav',expanded,sr,subtype='PCM_24')
master=np.concatenate([intro,expanded,outro]);peak=float(abs(master).max());gain=min(1.,10**(-1/20)/peak);master*=gain
assert np.isfinite(master).all() and float(abs(master).max())<1
out=p/'Baby JE - More Fewer or the Same - Audio Review v1.wav';assert not out.exists();sf.write(out,master,sr,subtype='PCM_24')
subprocess.run(['ffmpeg','-v','error','-i',str(out),'-c:a','aac','-b:a','192k',str(out.with_suffix('.m4a'))],check=True)
receipt={'status':'awaiting_owner_audio_review','owner_audio_approved':False,'episode_video_authorized':False,'master':str(out),'duration_s':len(master)/sr,'sample_rate':sr,'channels':2,'peak_dbfs':float(20*np.log10(abs(master).max())),'master_gain_db':float(20*np.log10(gain)),'song_gain_db':float(20*np.log10(song_gain)),'song_source':str(source),'song_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'qwen_reference_for_ACE':str(p/'intro-dry.wav'),'speech_time_stretching':False,'song_time_stretching':False,'instrumental_bar_source_s':[bar_start,bar_end],'instrumental_insertion_source_s':bar_end,'instrumental_extension_s':added,'instrumental_join_crossfade_s':cross/sr,'teaching_source':str(p/'teaching-dry.wav'),'teaching_song_start_s':start/sr,'teaching_music_duck_gain_db':float(20*np.log10(duck)),'sections':[{'name':'intro','start_s':0,'end_s':len(intro)/sr},{'name':'song including Qwen teaching','start_s':len(intro)/sr,'end_s':(len(intro)+len(expanded))/sr},{'name':'outro','start_s':(len(intro)+len(expanded))/sr,'end_s':len(master)/sr}],'teaching_master_start_s':(len(intro)+start)/sr,'master_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'perceptual_listening_by_agent':False,'qa':'Dry Qwen speech matches blind Whisper. Song and count review in raw ASR; owner assesses music/cadence/timbre.'}
(p/'assembly.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
