import subprocess,json,hashlib
from pathlib import Path
import numpy as np
import soundfile as sf
p=Path(__file__).resolve().parent;sr=48000
read=lambda f:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ar',str(sr),'-ac','2','-f','f32le','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
plan=json.loads((p/'cadence-plan.json').read_text());human=read(p/'MoreFewerIntroReference - Noise Reduced v1.wav');origin=plan['sentences'][0]['human_start_s'];human=human[round(origin*sr):]
files=['sentence-1.wav','sentence-2-phrased.wav','sentence-3.wav'];out=np.zeros_like(human);timings=[]
for f,part in zip(files,plan['sentences']):
 a=read(p/f);start=round((part['human_start_s']-origin)*sr);end=start+len(a)
 assert end<=len(out)
 out[start:end]+=a;timings.append({'source':f,'sentence_start_s':start/sr,'native_file_duration_s':len(a)/sr,'human_spoken_span_s':part['human_end_s']-part['human_start_s'],'word_timing_exactly_matched':False})
sf.write(p/'JE - More Fewer Intro - Human Cadence Guide - Dry v4.wav',out,sr,subtype='PCM_24')
def active_rms(a):
 blocks=a[:len(a)//12000*12000].reshape(-1,12000,2);pow=np.mean(blocks**2,axis=(1,2));return float(np.sqrt(pow[pow>pow.max()*.05].mean()))
gain=active_rms(out)/active_rms(human);audition=human*gain;peak=float(abs(audition).max())
if peak>.89:gain*=.89/peak;audition=human*gain
ab=np.concatenate([audition,np.zeros((sr,2)),out]);sf.write(p/'Intro Cadence Comparison - Your Reference then JE v4.wav',ab,sr,subtype='PCM_24')
for f in [p/'JE - More Fewer Intro - Human Cadence Guide - Dry v4.wav',p/'Intro Cadence Comparison - Your Reference then JE v4.wav']:
 subprocess.run(['ffmpeg','-v','error','-i',str(f),'-c:a','aac','-b:a','192k',str(f.with_suffix('.m4a'))],check=True)
r={'status':'dry_trial_for_owner_review','source_human':plan['human_source'],'updated_script':plan['transcript'],'cadence_method':plan['method'],'output_duration_s':len(out)/sr,'trimmed_human_preroll_s':origin,'sentence_timing':timings,'comparison_order':['cleaned human reference','1 second silence','JE dry Qwen trial'],'comparison_human_gain_db':20*np.log10(gain),'separate_human_prosody_input_supported':False,'exact_cadence_or_tone_transfer':False,'speech_waveform_time_stretching':False,'music_added':False,'episode_master_changed':False,'owner_approved':False,'perceptual_listening_by_agent':False}
(p/'dry-trial.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
