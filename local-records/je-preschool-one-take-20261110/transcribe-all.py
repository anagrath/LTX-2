"""Timestamp each entire ACE performance and preserve focused bookend checks."""
from pathlib import Path
import json,os,time
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',CUDA_VISIBLE_DEVICES='',OMP_NUM_THREADS='8')
import av,numpy as np,torch
from transformers import AutoProcessor,AutoModelForSpeechSeq2Seq,pipeline
ROOT=Path(__file__).parent;torch.set_num_threads(8)
name='openai/whisper-small.en';rev='e8727524f962ee844a7319d92be39ac1bd25655a'
p=AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True)
m=AutoModelForSpeechSeq2Seq.from_pretrained(name,revision=rev,dtype=torch.float32,local_files_only=True).eval()
asr=pipeline('automatic-speech-recognition',model=m,tokenizer=p.tokenizer,feature_extractor=p.feature_extractor,device=-1)
for slug in os.environ.get('JE_EPISODES','counting,shapes,comparison').split(','):
 folder=ROOT/slug;receipt=folder/'audio-receipt.json'
 while not receipt.exists() or not receipt.stat().st_size:time.sleep(2)
 d=json.loads(receipt.read_text());assert d['status']=='completed',d;source=d['details']['audios'][0]['path'];blocks=[]
 with av.open(source) as c:
  res=av.AudioResampler(format='fltp',layout='mono',rate=16000)
  for f in c.decode(audio=0):blocks.extend(x.to_ndarray().reshape(-1) for x in res.resample(f))
  blocks.extend(x.to_ndarray().reshape(-1) for x in res.resample(None))
 audio=np.concatenate(blocks).astype(np.float32);duration=len(audio)/16000
 r=asr({'raw':audio,'sampling_rate':16000},return_timestamps='word',chunk_length_s=25,stride_length_s=(3,3),generate_kwargs={'do_sample':False,'max_new_tokens':256})
 r.update(source=source,model=name,revision=rev,duration_seconds=duration,warning='Approximate ASR; focused original-source checks are required before treating omissions as actual audio errors.')
 (folder/'whole-word-timings.json').write_text(json.dumps(r,indent=2)+'\n');print(slug,'WHOLE',r['text'],flush=True)
 checks={}
 for label,start,end in [('intro',0,min(30,duration)),('closing',max(0,duration-35),duration)]:
  part=asr({'raw':audio[round(start*16000):round(end*16000)],'sampling_rate':16000},return_timestamps='word',generate_kwargs={'do_sample':False,'max_new_tokens':224})
  for c in part.get('chunks',[]):c['timestamp']=[None if t is None else round(t+start,4) for t in c['timestamp']]
  checks[label]={'source_bounds':[start,end],**part};print(slug,label,part['text'],flush=True)
  (folder/'bookend-checks.json').write_text(json.dumps({'model':name,'revision':rev,'source':source,'checks':checks},indent=2)+'\n')
