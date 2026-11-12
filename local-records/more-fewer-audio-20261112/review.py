import json,subprocess,sys
from pathlib import Path
p=Path(__file__).resolve().parent
for source in sys.argv[1:]:
 f=Path(source)
 if not f.is_absolute():f=p/f
 label=f.stem
 with (p/(label+'-asr.json')).open('w') as out,(p/(label+'-asr.log')).open('w') as err:
  decode=subprocess.Popen(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ar','16000','-ac','1','pipe:1'],stdout=subprocess.PIPE)
  process=subprocess.Popen(['ssh','-o','ConnectTimeout=10','mac','python3','/tmp/je-intro-qwen-review-20261111.py'],stdin=decode.stdout,stdout=out,stderr=err)
  decode.stdout.close();rc=process.wait();dc=decode.wait()
  if rc or dc:raise RuntimeError(f'ASR {label}: {rc}; decode {dc}')
 r=json.loads((p/(label+'-asr.json')).read_text());print(label+': '+r['result']['text'],flush=True)
