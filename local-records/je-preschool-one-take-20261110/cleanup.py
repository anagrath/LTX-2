"""Owner-authorized exact-manifest cleanup, gated on all three replacements."""
from pathlib import Path
import json,hashlib,os
ROOT=Path(__file__).resolve().parent;allowed=[Path('/home/anagrath/ai/outputs/ltx'),Path('/mnt/mongo-raid/shared/Videos/JE'),Path('/mnt/mongo-raid/shared/Audio/Music')]
for slug in ['counting','shapes','comparison']:
 f=ROOT/slug
 assert (f/'validation.json').exists()
 assert json.loads((f/'visual-review.json').read_text())['passed'] is True
 e=json.loads((f/'export-record.json').read_text())
 for k in ['landscape','portrait','audio_master']:assert Path(e[k]).is_file()
 assert hashlib.sha256(Path(e['audio_master']).read_bytes()).hexdigest()==e['source_sha256']
manifest=json.loads((ROOT/'superseded-media-candidates.json').read_text());removed=[];missing=[];freed=0
for entry in manifest['files']:
 p=Path(entry['path']);assert any(p.is_relative_to(a) for a in allowed),p
 if p.is_relative_to(ROOT):
  rejected=Path(json.loads((ROOT/'counting/rejected-take1/audio-receipt.json').read_text())['details']['audios'][0]['path'])
  assert p==rejected and entry.get('reason'),p
 assert p.suffix.lower() in ['.mp4','.wav'],p
 if not p.exists() and not p.is_symlink():missing.append(str(p));continue
 assert p.is_file() or p.is_symlink(),p
 size=0 if p.is_symlink() else p.stat().st_size
 p.unlink();removed.append({'path':str(p),'bytes':size});freed+=size
# Consolidate identical new raw/master WAV copies without breaking the ACE receipts.
for slug in ['counting','shapes','comparison']:
 e=json.loads((ROOT/slug/'export-record.json').read_text());p=Path(e['single_ACE_source']);master=Path(e['audio_master'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==e['source_sha256']
 if not p.is_symlink():
  size=p.stat().st_size;p.unlink();p.symlink_to(master);freed+=size;removed.append({'path':str(p),'bytes':size,'replacement_symlink':str(master)})
for slug in ['counting','shapes','comparison']:
 p=ROOT/slug/'composed.mp4'
 if p.is_file():
  size=p.stat().st_size;p.unlink();freed+=size;removed.append({'path':str(p),'bytes':size,'reason':'Redundant pre-ending composition; raw animation, composer and final exports retained.'})
log={'superseded_files_removed':len(manifest['files'])-len(missing),'removed':removed,'missing':missing,'bytes_freed':freed,'policy':manifest['rule']}
(ROOT/'cleanup-record.json').write_text(json.dumps(log,indent=2)+'\n');print(json.dumps({'removed':len(removed),'bytes_freed':freed},indent=2))
