"""Stream one candidate to cached Mac Whisper Large v3; no persistent audio copy."""
from pathlib import Path
import argparse,json,subprocess
parser=argparse.ArgumentParser();parser.add_argument('folder',type=Path);parser.add_argument('--bounds',nargs=2,type=float);args=parser.parse_args()
f=args.folder;receipt=json.loads((f/'audio-receipt.json').read_text());source=receipt['details']['audios'][0]['path']
label='mac-whisper-large'+(f'-{args.bounds[0]:g}-{args.bounds[1]:g}' if args.bounds else '')
with (f/(label+'.json')).open('w') as out,(f/(label+'.log')).open('w') as err:
 cmd=['ffmpeg','-v','error']
 if args.bounds:cmd+=['-ss',str(args.bounds[0]),'-t',str(args.bounds[1]-args.bounds[0])]
 decode=subprocess.Popen(cmd+['-i',source,'-f','f32le','-ar','16000','-ac','1','pipe:1'],stdout=subprocess.PIPE)
 p=subprocess.Popen(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','mac','python3','/tmp/je-counting-audio-qa-20261110.py'],stdin=decode.stdout,stdout=out,stderr=err)
 decode.stdout.close();rc=p.wait();dc=decode.wait()
 if rc or dc:raise RuntimeError(f'Mac ASR={rc}, ffmpeg={dc}; inspect log')
d=json.loads((f/(label+'.json')).read_text());d['source_bounds']=args.bounds;d['source']=source;(f/(label+'.json')).write_text(json.dumps(d,indent=2)+'\n');print('ASR seconds',round(d['decode_s'],3));print(d['result']['text'])
