"""Independent CPU-only Granite check of the disputed sung two-count; no GPU/mode changes."""
from pathlib import Path
import os,json,subprocess,time
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='8')
import torch,numpy as np
from transformers import AutoProcessor,AutoModelForSpeechSeq2Seq
r=Path(__file__).parent;f=r/'counting';source=json.loads((f/'audio-receipt.json').read_text())['details']['audios'][0]['path']
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss','35','-t','11','-i',source,'-f','f32le','-ac','1','-ar','16000','pipe:1']),dtype=np.float32).copy()
torch.set_num_threads(8);torch.set_num_interop_threads(1)
weights='/home/anagrath/ai/models/Granite-Speech/granite-speech-5.0-2b';p=AutoProcessor.from_pretrained(weights,local_files_only=True,trust_remote_code=False)
m=AutoModelForSpeechSeq2Seq.from_pretrained(weights,local_files_only=True,trust_remote_code=False,dtype=torch.float32,device_map='cpu').eval()
prompt=p.tokenizer.apply_chat_template([{'role':'user','content':'<|audio|>transcribe the speech with proper punctuation and capitalization.'}],tokenize=False,add_generation_prompt=True)
inputs=p(prompt,torch.from_numpy(audio).unsqueeze(0),device='cpu',return_tensors='pt')
with torch.inference_mode():out=m.generate(**inputs,max_new_tokens=96,do_sample=False,num_beams=1)
text=p.tokenizer.batch_decode(out[:,inputs['input_ids'].shape[-1]:],skip_special_tokens=True)
d=dict(model='ibm-granite/granite-speech-5.0-2b',revision='981601698173ac1a71fe6838b127d8e54f8cf682',device='cpu',dtype='float32',threads=8,source=source,bounds=[35,46],text=text,warning='Independent automatic check of singing, not proof of exact spoken words.')
(f/'independent-count-check.json').write_text(json.dumps(d,indent=2));print(text,flush=True)
