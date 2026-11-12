"""Review outdoor scene framing, generated props and skipping at sample points."""
import subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
for i in range(1,5):
 folder=P/f'scene-{i}'
 if not (folder/'render/result.json').exists():continue
 out=folder/'review-sheet-v2.jpg'
 if out.exists():continue
 import json
 duration=json.loads((folder/'render/result.json').read_text())['frames']/24
 stamps=sorted(set([t for t in [0,2,4,8,12,16,20,24,28,32,duration-2,duration-.5] if t<duration]))
 select='+'.join(f'eq(n,{round(t*24)})' for t in stamps)
 vf=f"select='{select}',scale=384:216,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=4x3:padding=3:margin=3"
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-i',str(folder/'render/video.mp4'),'-vf',vf,'-frames:v','1',str(out)],check=True)
 print(out)
