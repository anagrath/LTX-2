from pathlib import Path
import json,subprocess
r=Path(__file__).resolve().parent
for slug in ['counting','shapes','comparison']:
 f=r/slug
 with (f/'audio-receipt.json').open('w') as out:subprocess.run(['node','/home/anagrath/ai/code/ACE-Step-1.5/music.cjs','generate',str(f/'audio-job.json')],stdout=out,check=True)
 d=json.loads((f/'audio-receipt.json').read_text());assert d['status']=='completed',d
 print(slug,'AUDIO_GENERATED',d['wall_s'],flush=True)
print('AUDIO_ONLY_OWNER_APPROVAL_REQUIRED_NO_VIDEO_GENERATION',flush=True)
