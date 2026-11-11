"""Independent CPU source check; owner listening still required before any video."""
from pathlib import Path
import os,json,subprocess,time
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='8')
import torch,numpy as np
from transformers import AutoProcessor,AutoModelForSpeechSeq2Seq
r=Path(__file__).resolve().parent;torch.set_num_threads(8);torch.set_num_interop_threads(1);name='ibm-granite/granite-speech-5.0-2b';weights='/home/anagrath/ai/models/Granite-Speech/granite-speech-5.0-2b'
p=AutoProcessor.from_pretrained(weights,local_files_only=True);m=AutoModelForSpeechSeq2Seq.from_pretrained(weights,local_files_only=True,dtype=torch.float32,device_map='cpu').eval()
prompt=p.tokenizer.apply_chat_template([{'role':'user','content':'<|audio|>transcribe the speech with proper punctuation and capitalization.'}],tokenize=False,add_generation_prompt=True)
for slug in ['counting','shapes','comparison']:
 f=r/slug
 while True:
  try:
   e=json.loads((f/'review-copy.json').read_text())
   if 'ace-take2' in e['source']:break
  except (FileNotFoundError,json.JSONDecodeError):pass
  time.sleep(2)
 checks=[]
 for label,start,end in [('intro',0,30),('outro',e['duration_s']-30,e['duration_s'])]:
  raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-t',str(end-start),'-i',e['master'],'-f','f32le','-ar','16000','-ac','1','pipe:1']);a=np.frombuffer(raw,dtype=np.float32).copy();inputs=p(prompt,torch.from_numpy(a).unsqueeze(0),device='cpu',return_tensors='pt')
  with torch.inference_mode():out=m.generate(**inputs,max_new_tokens=160,do_sample=False,num_beams=1)
  text=p.tokenizer.batch_decode(out[:,inputs['input_ids'].shape[-1]:],skip_special_tokens=True)[0];checks.append({'section':label,'bounds':[start,end],'text':text});print(slug,label,text,flush=True)
 (f/'source-checks.json').write_text(json.dumps({'source':e['master'],'model':name,'revision':'981601698173ac1a71fe6838b127d8e54f8cf682','device':'cpu','checks':checks,'owner_approved':False,'video_authorized':False,'warning':'Automatic speech recognition, not human listening or cadence approval.'},indent=2)+'\n')
