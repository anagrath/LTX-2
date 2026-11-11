"""CPU character-level alignment to locate clean word boundaries; not a wording QA."""
from pathlib import Path
import os,json,subprocess,hashlib
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np,torch,torchaudio
root=Path(__file__).resolve().parent
torch.set_num_threads(8);torch.set_num_interop_threads(1)
bundle=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
model=bundle.get_model(dl_kwargs={'model_dir':'/home/anagrath/ai/models/Audio-Alignment'}).eval();labels=bundle.get_labels();lookup={x:i for i,x in enumerate(labels)}
r=Path('/home/anagrath/ai/outputs/ltx/je-preschool-one-take-20261110/counting');source=json.loads((r/'audio-receipt.json').read_text())['details']['audios'][0]['path']
offset=121.8;duration=6.4
raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(offset),'-i',source,'-t',str(duration),'-f','f32le','-ar','16000','-ac','1','pipe:1']);audio=np.frombuffer(raw,dtype='<f4').copy()
with torch.inference_mode():emissions,_=model(torch.from_numpy(audio)[None,:]);lp=emissions[0].log_softmax(-1).numpy()
words='GREAT COUNTING YOU CAN COUNT THINGS AROUND YOU SEE YOU NEXT TIME'.split();transcript='|'.join(words);ids=[lookup[x] for x in transcript];states=np.zeros(len(ids)*2+1,dtype=np.int32);states[1::2]=ids
previous=np.full(len(states),-np.inf,dtype=np.float32);previous[0]=lp[0,0];previous[1]=lp[0,ids[0]];back=np.zeros((len(lp),len(states)),dtype=np.uint8)
allow=(states!=0);allow[:2]=False;allow[2:]&=states[2:]!=states[:-2]
for t in range(1,len(lp)):
 stay=previous;one=np.r_[-np.inf,previous[:-1]];two=np.r_[[-np.inf,-np.inf],previous[:-2]];two[~allow]=-np.inf
 scores=np.stack([stay,one,two]);choice=np.argmax(scores,axis=0);previous=np.max(scores,axis=0)+lp[t,states];back[t]=choice
state=len(states)-1 if previous[-1]>=previous[-2] else len(states)-2;path=[]
for t in range(len(lp)-1,-1,-1):path.append(state);state-=int(back[t,state])
path=np.array(path[::-1]);frame_s=len(audio)/16000/len(lp);chars=[]
for i,ch in enumerate(transcript):
 ts=np.flatnonzero(path==2*i+1);assert len(ts),(i,ch)
 chars.append({'char':ch,'start':float(offset+ts[0]*frame_s),'end':float(offset+(ts[-1]+1)*frame_s),'average_log_probability':float(lp[ts,lookup[ch]].mean())})
greedy=torch.unique_consecutive(torch.from_numpy(np.argmax(lp,axis=1))).tolist();blind=''.join(labels[i] for i in greedy if i).replace('|',' ')
pipes=[]
for i,c in enumerate(chars):
 if c['char']=='|':pipes.append({'after_word':words[len(pipes)],'start':c['start'],'end':c['end'],'left_char':chars[i-1],'right_char':chars[i+1]})
out={'source':source,'source_sha256':hashlib.sha256(Path(source).read_bytes()).hexdigest(),'bounds':[offset,offset+duration],'model':'torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H','weights':'wav2vec2_fairseq_base_ls960_asr_ls960.pth','labels':labels,'device':'cpu','torch':torch.__version__,'torchaudio':torchaudio.__version__,'transcript':transcript,'blind_greedy_transcript':blind,'frame_s':frame_s,'chars':chars,'word_boundaries':pipes,'note':'Forced character alignment aids cuts, does not establish that expected words were actually spoken. Independent blind QA required.'}
(root/'original-outro-alignment.json').write_text(json.dumps(out,indent=2)+'\n');print('BLIND',blind);print('BOUNDARIES',pipes,flush=True)
