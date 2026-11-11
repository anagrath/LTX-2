"""Keep small reproducibility records in Git; media and model files remain outside it."""
from pathlib import Path
import shutil
r=Path(__file__).resolve().parent;dest=Path('/home/anagrath/ai/code/LTX-2/local-records')/r.name
for p in r.rglob('*'):
 rel=p.relative_to(r)
 if not p.is_file() or p.suffix not in ['.json','.txt','.py']:continue
 if any(part=='render' or part.startswith('ace-take') or part=='references' or part=='__pycache__' for part in rel.parts):continue
 out=dest/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,out)
for slug in ['counting','shapes','comparison']:
 p=r/slug/'render/result.json'
 if p.exists():shutil.copy2(p,dest/slug/'render-result.json')
print(dest)
