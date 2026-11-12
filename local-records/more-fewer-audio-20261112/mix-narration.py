"""Preserve Qwen speech while reusing the counting episode's backing."""
import json,hashlib,subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
p=Path(__file__).resolve().parent
bedpath=Path('/mnt/mongo-raid/shared/Audio/Voices/JE/Performance References/JE Intro - ACE Backing and Giggles v1.wav')
sr=48000
read=lambda f:np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ar',str(sr),'-ac','2','-f','f32le','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
bed=read(bedpath)
receipt={'backing_source':str(bedpath),'backing_sha256':hashlib.sha256(bedpath.read_bytes()).hexdigest(),'speech_time_stretching':False,'mixes':{}}
for name in ['intro','teaching','outro']:
 voicepath=p/(name+'-dry.wav');v=read(voicepath)
 n=max(len(bed) if name=='intro' else 0,len(v)+round(.75*sr));b=bed.copy()
 # Extend only accompaniment when narration exceeds the ten-second brand bed.
 overlap=round(.25*sr);ramp=np.linspace(0,1,overlap)[:,None]
 while len(b)<n:
  b=np.concatenate([b[:-overlap],b[-overlap:]*(1-ramp)+bed[:overlap]*ramp,bed[overlap:]])
 b=b[:n].copy()
 block=v[:len(v)//12000*12000].reshape(-1,12000,2)
 powers=np.mean(block**2,axis=(1,2));speech=np.sqrt(np.mean(powers[powers>powers.max()*.05]))
 gain=float(speech*10**(-16/20)/np.sqrt(np.mean(b*b)));b*=gain
 a=round(.15*sr);z=round(.45*sr);b[:a]*=np.linspace(0,1,a)[:,None];b[-z:]*=np.linspace(1,0,z)[:,None]
 out=b.copy();out[:len(v)]+=v
 peak=float(abs(out).max());scale=min(1.,10**(-1/20)/peak);out*=scale
 assert np.isfinite(out).all() and abs(out).max()<1
 sf.write(p/(name+'-backing.wav'),b*scale,sr,subtype='PCM_24');sf.write(p/(name+'-mix.wav'),out,sr,subtype='PCM_24')
 receipt['mixes'][name]={'voice_source':str(voicepath),'voice_sha256':hashlib.sha256(voicepath.read_bytes()).hexdigest(),'voice_duration_s':len(v)/sr,'mix_duration_s':n/sr,'backing_gain_db':20*np.log10(gain),'global_gain_db':20*np.log10(scale),'peak_dbfs':20*np.log10(abs(out).max()),'output':str(p/(name+'-mix.wav'))}
(p/'narration-mix-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
