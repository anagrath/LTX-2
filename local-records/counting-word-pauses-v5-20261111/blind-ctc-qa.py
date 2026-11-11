"""Unprompted acoustic-only CTC recognition; no expected script or language model."""
from pathlib import Path
import os,json,subprocess,hashlib
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np,torch,torchaudio
r=Path(__file__).resolve().parent;torch.set_num_threads(8);torch.set_num_interop_threads(1)
p=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H;m=p.get_model(dl_kwargs={'model_dir':'/home/anagrath/ai/models/Audio-Alignment'}).eval();labels=p.get_labels();source=r/'counting-clean-pauses.wav';checks=[]
for label,start,end in [('intro',0,15),('outro',129.0,140.2)]:
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-t',str(end-start),'-i',str(source),'-f','f32le','-ar','16000','-ac','1','pipe:1']),dtype='<f4').copy()
 with torch.inference_mode():emissions,_=m(torch.from_numpy(a)[None,:])
 ids=torch.unique_consecutive(emissions[0].argmax(-1));text=''.join(labels[int(i)] for i in ids if int(i)!=0).replace('|',' ').strip();checks.append({'section':label,'bounds':[start,end],'text':text});print(label,text,flush=True)
(r/'clean-pause-review/blind-ctc-checks.json').write_text(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'model':'torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H','device':'cpu','decoding':'greedy CTC, no language model, no expected text supplied','checks':checks,'owner_approved':False,'video_authorized':False},indent=2)+'\n')
