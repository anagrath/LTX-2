"""Independent blind CPU recognition of specified clips from ONE episode candidate."""
from pathlib import Path
import os, json, subprocess, argparse
os.environ.update(CUDA_VISIBLE_DEVICES='', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', OMP_NUM_THREADS='8')
import torch, numpy as np
from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq
parser=argparse.ArgumentParser();parser.add_argument('folder',type=Path);parser.add_argument('--bounds',nargs=2,type=float,action='append',required=True);args=parser.parse_args()
f=args.folder;source=json.loads((f/'audio-receipt.json').read_text())['details']['audios'][0]['path']
weights='/home/anagrath/ai/models/Granite-Speech/granite-speech-5.0-2b';torch.set_num_threads(8);torch.set_num_interop_threads(1)
p=AutoProcessor.from_pretrained(weights,local_files_only=True);m=AutoModelForSpeechSeq2Seq.from_pretrained(weights,local_files_only=True,dtype=torch.float32,device_map='cpu').eval()
prompt=p.tokenizer.apply_chat_template([{'role':'user','content':'<|audio|>transcribe the speech with proper punctuation and capitalization.'}],tokenize=False,add_generation_prompt=True)
for start,end in args.bounds:
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-t',str(end-start),'-i',source,'-f','f32le','-ac','1','-ar','16000','pipe:1']),dtype=np.float32).copy();inputs=p(prompt,torch.from_numpy(a).unsqueeze(0),device='cpu',return_tensors='pt')
 with torch.inference_mode():out=m.generate(**inputs,max_new_tokens=224,do_sample=False,num_beams=1)
 text=p.tokenizer.batch_decode(out[:,inputs['input_ids'].shape[-1]:],skip_special_tokens=True)[0]
 d={'source':source,'bounds':[start,end],'model':'ibm-granite/granite-speech-5.0-2b','revision':'981601698173ac1a71fe6838b127d8e54f8cf682','device':'cpu','decode':{'do_sample':False,'num_beams':1,'max_new_tokens':224},'text':text,'owner_approved':False,'video_authorized':False}
 (f/f'granite-{start:g}-{end:g}.json').write_text(json.dumps(d,indent=2)+'\n');print(start,end,text,flush=True)
