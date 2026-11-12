from pathlib import Path
import subprocess
P=Path(__file__).resolve().parent
video='/mnt/mongo-raid/shared/Videos/JE/YouTube/Baby JE - Counting to Five - Playground Scene Cuts v4.mp4'
stamps=[18.4,21.45,21.55,31.95,36.35,36.45,46.2,53,59.9,60.05,70.3,72.8,73,83.5,90.1]
select='+'.join(f'eq(n,{round(t*24)})' for t in stamps)
vf=f"select='{select}',scale=384:216,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6,tile=3x5:padding=3:margin=3"
subprocess.run(['ffmpeg','-v','error','-n','-threads','2','-i',video,'-vf',vf,'-frames:v','1',str(P/'final-transition-review.jpg')],check=True)
