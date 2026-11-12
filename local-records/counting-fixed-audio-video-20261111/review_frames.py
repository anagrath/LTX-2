"""Small visual review sheet: opening plus each verse, bridge and outro."""
from pathlib import Path
import subprocess
P=Path(__file__).resolve().parent
stamps=[0,2,4,6,8,10,18.4,25,31.95,39,46.2,51,55.95,60,68.4,73,81.45,90.75,100,110,115,118,121,124]
select='+'.join(f'eq(n,{round(t*24)})' for t in stamps)
filter=f"select='{select}',scale=320:180,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=4x6:padding=3:margin=3"
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-i',str(P/'render/video.mp4'),'-vf',filter,'-frames:v','1',str(P/'render-review-sheet.jpg')],check=True)
print(P/'render-review-sheet.jpg')
