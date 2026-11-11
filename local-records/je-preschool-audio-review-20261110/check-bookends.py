"""Basic source bookend checks; these do NOT authorize video generation."""
from pathlib import Path
import os,json,time,subprocess
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='8')
import torch,numpy as np
from transformers import AutoProcessor,AutoModelForSpeechSeq2Seq,pipeline
r=Path(__file__).resolve().parent;torch.set_num_threads(8)
name='openai/whisper-small.en';rev='e8727524f962ee844a7319d92be39ac1bd25655a'
p=AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True);m=AutoModelForSpeechSeq2Seq.from_pretrained(name,revision=rev,dtype=torch.float32,local_files_only=True).eval()
asr=pipeline('automatic-speech-recognition',model=m,tokenizer=p.tokenizer,feature_extractor=p.feature_extractor,device=-1)
for slug in ['counting','shapes','comparison']:
 f=r/slug
 while True:
  try:
   receipt=json.loads((f/'audio-receipt.json').read_text())
   if receipt.get('status')=='completed':break
  except (FileNotFoundError,json.JSONDecodeError):pass
  time.sleep(2)
 source=receipt['details']['audios'][0]['path'];a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',source,'-f','f32le','-ar','16000','-ac','1','pipe:1']),dtype=np.float32).copy();duration=len(a)/16000;out={}
 for label,start,end in [('intro',0,40),('outro',duration-35,duration)]:
  d=asr({'raw':a[round(start*16000):round(end*16000)],'sampling_rate':16000},return_timestamps='word',chunk_length_s=25,stride_length_s=(3,3),generate_kwargs={'do_sample':False,'max_new_tokens':224})
  for w in d.get('chunks',[]):w['timestamp']=[None if t is None else t+start for t in w['timestamp']]
  out[label]={'source_bounds':[start,end],**d};print(slug,label,d['text'],flush=True)
 (f/'bookend-checks.json').write_text(json.dumps({'model':name,'revision':rev,'source':source,'duration_s':duration,'checks':out,'owner_approved':False,'video_authorized':False,'warning':'Automatic recognition of music/speech can omit or mishear words; owner must assess cadence and approve complete audio.'},indent=2)+'\n')
