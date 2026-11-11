"""Blind ASR of a single streamed PCM recording; no persistent audio copy."""
import os,sys,json,time
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
import numpy as np, mlx_whisper
from pathlib import Path
snapshots=list((Path.home()/'.cache/huggingface/hub/models--mlx-community--whisper-large-v3-mlx/snapshots').glob('*'))
snapshots=[Path.home()/'.cache/huggingface/hub/models--mlx-community--whisper-large-v3-mlx/snapshots'/'49e6aa286ad60c14352c404340ded53710378a11']
assert (snapshots[0]/'weights.npz').exists()
start=time.monotonic();a=np.frombuffer(sys.stdin.buffer.read(),dtype=np.float32).copy()
r=mlx_whisper.transcribe(a,path_or_hf_repo=str(snapshots[0]),language='en',word_timestamps=True,temperature=0.0,condition_on_previous_text=False,verbose=None)
print(json.dumps({'model':'mlx-community/whisper-large-v3-mlx','snapshot':snapshots[0].name,'duration_s':len(a)/16000,'decode_s':time.monotonic()-start,'settings':{'language':'en','word_timestamps':True,'temperature':0.0,'condition_on_previous_text':False,'initial_prompt':None},'result':r,'owner_approved':False,'video_authorized':False}))
