"""Conservative stationary-noise reduction using this recording's own pre-roll."""
from pathlib import Path
import subprocess,json,hashlib
import numpy as np
import soundfile as sf
from scipy import signal,ndimage
p=Path(__file__).resolve().parent;source=Path('/mnt/mongo-raid/shared/Audio/Voices/JE/Performance References/MoreFewerIntroReference.m4a')
sr=48000;a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-f','f32le','-ar',str(sr),'-ac','2','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
profile=a[round(.15*sr):round(1.35*sr)];clean=np.empty_like(a)
for c in range(2):
 _,_,noise=signal.stft(profile[:,c],fs=sr,nperseg=2048,noverlap=1536)
 power=np.median(abs(noise)**2,axis=1)[:,None]
 _,_,z=signal.stft(a[:,c],fs=sr,nperseg=2048,noverlap=1536)
 gain=np.sqrt(np.maximum(1-1.5*power/(abs(z)**2+1e-20),10**(-12/10)))
 gain=ndimage.uniform_filter(gain,size=(3,3),mode='nearest')
 _,y=signal.istft(z*gain,fs=sr,nperseg=2048,noverlap=1536)
 clean[:,c]=y[:len(a)]
assert np.isfinite(clean).all()
sf.write(p/'MoreFewerIntroReference - Noise Reduced v1.wav',clean,sr,subtype='PCM_24');sf.write(p/'MoreFewerIntroReference - Removed Residue.wav',a-clean,sr,subtype='PCM_24')
q=slice(round(.15*sr),round(1.35*sr));rms=lambda x:float(np.sqrt(np.mean(x*x)))
r={'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'duration_s':len(a)/sr,'noise_profile_bounds_s':[.15,1.35],'method':'Per-channel STFT Wiener attenuation using own noise-only pre-roll; 12dB maximum reduction; three-bin/time gain smoothing','maximum_reduction_db':12,'noise_window_change_db':20*np.log10(rms(clean[q])/rms(a[q])),'waveform_time_stretching':False,'samples_preserved':len(a),'normalization':False,'perceptual_listening_by_agent':False,'limitations':'Reduces stationary room/machinery noise; does not isolate individual machines or remove room reverberation.'}
(p/'cleaning.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
