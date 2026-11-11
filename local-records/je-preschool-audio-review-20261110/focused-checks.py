from pathlib import Path
import os,json,subprocess
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='8')
import torch,numpy as np
from transformers import AutoProcessor,AutoModelForSpeechSeq2Seq,pipeline
r=Path(__file__).resolve().parent;torch.set_num_threads(8);name='openai/whisper-small.en';rev='e8727524f962ee844a7319d92be39ac1bd25655a'
p=AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True);m=AutoModelForSpeechSeq2Seq.from_pretrained(name,revision=rev,dtype=torch.float32,local_files_only=True).eval();asr=pipeline('automatic-speech-recognition',model=m,tokenizer=p.tokenizer,feature_extractor=p.feature_extractor,device=-1)
for slug in ['counting','shapes','comparison']:
 f=r/slug;source=json.loads((f/'review-copy.json').read_text())['master'];a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',source,'-f','f32le','-ac','1','-ar','16000','pipe:1']),dtype=np.float32).copy();dur=len(a)/16000;out=[]
 for start,end in [(0,18),(18,36),(dur-18,dur)]:
  d=asr({'raw':a[round(start*16000):round(end*16000)],'sampling_rate':16000},return_timestamps='word',generate_kwargs={'do_sample':False,'max_new_tokens':160})
  for w in d['chunks']:w['timestamp']=[None if t is None else t+start for t in w['timestamp']]
  out.append({'bounds':[start,end],**d});print(slug,start,d['text'],flush=True)
 (f/'focused-checks.json').write_text(json.dumps({'source':source,'model':name,'checks':out,'owner_approved':False},indent=2)+'\n')
