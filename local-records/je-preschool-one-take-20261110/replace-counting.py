from pathlib import Path
import json,subprocess,time,os,sys
r=Path(__file__).parent;f=r/'counting'
while not (r/'shapes/render/result.json').exists():time.sleep(10)
assert json.loads((r/'shapes/render/result.json').read_text())['status']=='completed'
with (f/'audio-receipt.json').open('w') as out:subprocess.run(['node','/home/anagrath/ai/code/ACE-Step-1.5/music.cjs','generate',str(f/'audio-job.json')],stdout=out,check=True)
d=json.loads((f/'audio-receipt.json').read_text());assert d['status']=='completed',d
job=json.loads((f/'render-job.json').read_text());job['audio']=d['details']['audios'][0]['path'];(f/'render-job.json').write_text(json.dumps(job,indent=2)+'\n')
print('NEW_COMPLETE_COUNTING_ACE_TAKE_READY',flush=True)
subprocess.run([sys.executable,str(r/'transcribe-all.py')],env=dict(os.environ,JE_EPISODES='counting'),check=True)
print('COUNTING_ASR_READY_CHECK_BEFORE_RENDER',flush=True)
