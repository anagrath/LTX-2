from pathlib import Path
import subprocess,sys,json
r=Path(__file__).parent;f=r/sys.argv[1];source=f/'render/video.mp4'
for name,filter in [('raw-opening','fps=1,scale=384:216,tile=4x5'),('raw-overview','fps=1/10,scale=384:216,tile=4x4')]:
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-i',str(source),'-vf',filter,'-frames:v','1',str(f/(name+'.jpg'))]
 subprocess.run(cmd,check=True)
print(f,flush=True)
