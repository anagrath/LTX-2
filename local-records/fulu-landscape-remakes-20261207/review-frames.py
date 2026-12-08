"""Look at representative frames and any OCR candidates before selecting the full cut."""
import io
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont
from prepare import ROOT, read

def frame(source,t,width,height):
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',f'{t:.9f}',
        '-i',str(source),'-frames:v','1','-vf',f'scale={width}:{height}','-f','image2pipe','-c:v','mjpeg','-'])
    return Image.open(io.BytesIO(raw)).convert('RGB')

def sheet(track, items, title):
    for page in range(0,len(items),12):
        group=items[page:page+12]
        image=Image.new('RGB',(960,200*((len(group)+2)//3)),'#181818')
        draw=ImageDraw.Draw(image)
        font=ImageFont.truetype('DejaVuSans.ttf',13)
        for i,(path,t,label) in enumerate(group):
            x,y=i%3*320,i//3*200
            image.paste(frame(path,t,320,180),(x,y))
            draw.text((x+5,y+182),label,font=font,fill='white')
        image.save(track/f'{title}-{page//12+1:02d}.jpg',quality=90)

def main():
    track=ROOT/f'{int(sys.argv[1]):02d}'
    items=[]
    for shot in read(track/'shots.json'):
        render=Path(read(shot['job'])['output_dir'])/'video.mp4'
        if not (render.parent.parent/'completed.json').exists(): continue
        items.append((render,shot['used_frames']/48,f'{shot["index"]:03d} {shot["scene"]}'))
    sheet(track,items,'shots-review')
    qc=track/'mac-qc.json'
    if qc.exists():
        title=Path(read(track/'RESUME.json')['shared_video']).name
        sheet(track,[(track/title,h['time'],f'{h["time"]:.1f}s {h["text"][:30]}')
             for h in read(qc)['ocr']['hits']],'ocr-review')

if __name__=='__main__':
    main()
