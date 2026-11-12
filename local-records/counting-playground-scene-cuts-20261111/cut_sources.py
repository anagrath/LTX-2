"""Resolve original/generated video frames for the quantity-based edit."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
OLD=P.parent/'je-counting-yard-20261111'

def segments():
 result=[]
 for s in json.loads((P/'edit-plan.json').read_text())['segments']:
  s=dict(s)
  if 'reuse_scene' in s:
   s['video']=str(OLD/f"scene-{s['reuse_scene']}/render/video.mp4")
   s['source_start']=s['reuse_start']
  else:
   report=json.loads((P/s['id']/'render/result.json').read_text())
   if report['status']!='completed':raise RuntimeError(f"Incomplete shot: {s['id']}")
   s['video']=str(P/s['id']/'render/video.mp4');s['source_start']=0
  result.append(s)
 return result
