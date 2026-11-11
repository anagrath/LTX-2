"""Finish each queued generation on CPU, leaving GPU workload and modes unchanged."""
from pathlib import Path
import subprocess,json,time,sys
r=Path(__file__).parent
for slug in ['comparison','shapes','counting']:
 f=r/slug;print('WAIT',slug,flush=True)
 while not (f/'render/result.json').exists():time.sleep(10)
 result=json.loads((f/'render/result.json').read_text());assert result['status']=='completed',result
 for cmd in [[str(r/'review-raw.py'),slug],[str(f/'compose.py')],[str(r/'export.py'),slug],[str(r/'validate-export.py'),slug]]:
  print('RUN',slug,cmd,flush=True);subprocess.run([sys.executable,*cmd],check=True)
 print('READY_FOR_VISUAL_REVIEW',slug,flush=True)
print('ALL_EXPORTS_COMPLETE_VISUAL_REVIEW_REQUIRED',flush=True)
