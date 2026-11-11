"""Verify actual exported media and audio fidelity to each complete ACE source."""
from pathlib import Path
import av,json,numpy as np,subprocess,sys
ROOT=Path(__file__).parent

def decode(path):
 blocks=[]
 with av.open(str(path)) as c:
  res=av.AudioResampler(format='fltp',layout='mono',rate=16000)
  for frame in c.decode(audio=0):blocks.extend(f.to_ndarray().reshape(-1) for f in res.resample(frame))
  blocks.extend(f.to_ndarray().reshape(-1) for f in res.resample(None))
 return np.concatenate(blocks).astype(np.float64)
for slug in sys.argv[1:] or ['counting','shapes','comparison']:
 f=ROOT/slug;record=json.loads((f/'export-record.json').read_text());original=decode(record['single_ACE_source']);checks={}
 for kind,dimensions in [('landscape',(1024,576)),('portrait',(576,1024))]:
  probe=record[kind+'_probe'];v=next(s for s in probe['streams'] if s['codec_type']=='video');a=next(s for s in probe['streams'] if s['codec_type']=='audio')
  assert (v['width'],v['height'])==dimensions and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
  assert a['codec_name']=='aac' and float(probe['format']['duration'])>=len(original)/16000+1
  exported=decode(record[kind]);corr=[]
  for start in range(0,len(original),160000):
   end=min(len(original),start+160000);x=original[start:end];y=exported[start:end]
   value=float(np.corrcoef(x,y)[0,1]);corr.append(value)
  assert min(corr)>.97,(slug,kind,corr)
  checks[kind]={'dimensions':dimensions,'duration':float(probe['format']['duration']),'frames':int(v['nb_read_frames']),'codec':v['codec_name'],'audio_codec':a['codec_name'],'minimum_10s_audio_correlation_to_full_ACE_source':min(corr),'audio_correlations':corr}
 checks['interpretation']='All source audio including complete intro and closing survives without tempo change or performance splice. Correlation verifies fidelity, not exact speech content; original ASR and focused checks remain separate.'
 (f/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print(slug,'PASS',flush=True)
