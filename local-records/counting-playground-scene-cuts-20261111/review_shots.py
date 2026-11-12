import json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
for shot in ['one','two','three-and-spread','four','five']:
 folder=P/shot;result=folder/'render/result.json';out=folder/'review-sheet.jpg'
 if not result.exists() or out.exists():continue
 report=json.loads(result.read_text())
 if report['status']!='completed':continue
 duration=report['frames']/24
 stamps=sorted(set([0,2,4,6,8]+[t for t in [10,12,16,20] if t<duration]+[duration-1.5,duration-.25]))[:12]
 selection='+'.join(f'eq(n,{round(t*24)})' for t in stamps)
 vf=f"select='{selection}',scale=384:216,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=4x3:padding=3:margin=3"
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-i',str(folder/'render/video.mp4'),'-vf',vf,'-frames:v','1',str(out)],check=True)
 print(out)
