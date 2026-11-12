import os,json,subprocess
from pathlib import Path
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='4')
import torch,numpy as np
from transformers import AutoProcessor,AutoModelForSpeechSeq2Seq,pipeline
root=Path(__file__).resolve().parent
torch.set_num_threads(4)
name='openai/whisper-small.en';rev='e8727524f962ee844a7319d92be39ac1bd25655a'
p=AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True)
m=AutoModelForSpeechSeq2Seq.from_pretrained(name,revision=rev,dtype=torch.float32,local_files_only=True).eval()
asr=pipeline('automatic-speech-recognition',model=m,tokenizer=p.tokenizer,feature_extractor=p.feature_extractor,device=-1)
import sys
for folder in sys.argv[1:]:
 f=root/folder/'video.mp4'
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ar','16000','-ac','1','pipe:1']),dtype=np.float32).copy()
 r=asr({'raw':a,'sampling_rate':16000},generate_kwargs={'do_sample':False,'max_new_tokens':100})
 out={'source':str(f),'model':name,'expected':"G'day! I'm Kai!",'result':r,'note':'Automatic transcript only; does not verify voice quality or owner approval.'}
 (root/(folder+'-speech-check.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
