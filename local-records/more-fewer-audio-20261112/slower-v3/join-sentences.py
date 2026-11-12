import sys,json
from pathlib import Path
import numpy as np
import soundfile as sf
p=Path(__file__).resolve().parent;plan=json.loads((p/'plan.json').read_text())
for section in sys.argv[1:]:
 arrays=[];parts=[];time=0
 for i,(text,gap) in enumerate(plan['sections'][section],1):
  a,sr=sf.read(p/f'{section}-{i}.wav',dtype='float64',always_2d=True)
  assert sr==24000
  arrays.extend([a,np.zeros((round(gap*sr),a.shape[1]))]);parts.append({'text':text,'start_s':time,'speech_duration_s':len(a)/sr,'gap_after_s':gap});time+=len(a)/sr+gap
 out=p/f'{section}-slower-v3.wav';sf.write(out,np.concatenate(arrays),24000,subtype='PCM_16');(p/f'{section}-timing.json').write_text(json.dumps({'duration_s':time,'parts':parts},indent=2)+'\n');print(section,time,flush=True)
