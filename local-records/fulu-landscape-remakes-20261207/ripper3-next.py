"""Use Ripper3 for its next entire title while the other hosts keep their assignments."""
import os
from pathlib import Path
import subprocess
import time

from production import HOME, ROOT, COMPUTE, FLUX, QUEUE, ripper3, verify_guide, verify_render, folder, TRACKS, write, read

NUMBER=2
TARGET=ROOT/f'{NUMBER:02d}'
MODE=['node',str(COMPUTE/'ai-mode.js')]

def select_mode(name):
    subprocess.run(MODE+[name],check=True,timeout=960)

def main():
    subprocess.run(['node',str(COMPUTE/'compute-control.js'),'check',os.environ['COMPUTE_RESERVATION']],check=True)
    hold=FLUX/'fulu-remakes-ripper3-next'
    hold.mkdir(exist_ok=True,mode=0o700)
    assert any(not Path(item['image']).exists() for n in TRACKS if n!=NUMBER
               for item in read(ROOT/f'{n:02d}'/'guides.json'))
    using_video=False
    try:
        for slip in ROOT.glob('*/guides/*/*.queue.txt'):
            if TARGET in slip.parents:
                continue
            path=Path(slip.read_text().strip())
            if path.parent!=FLUX or not path.name.endswith('.job.json'):
                raise ValueError(f'Unexpected FLUX queue path for {slip}')
            try: path.rename(hold/path.name)
            except FileNotFoundError: pass
        if not any(hold.glob('*.job.json')):
            raise RuntimeError('The regular renderer already has the remaining guides.')
        write(ROOT/'ripper3-wave.json',{'state':'preparing assigned guides','album':NUMBER})
        deadline=time.monotonic()+1200
        guides=read(TARGET/'guides.json')
        while not all(verify_guide(g) for g in guides) or any(FLUX.glob('*.running.json')):
            if time.monotonic()>deadline: raise TimeoutError('Assigned FLUX guides did not finish')
            time.sleep(3)
        if any(FLUX.glob('*.job.json')): raise RuntimeError('Other image jobs are still waiting')
        if (HOME/'.local/share/ai-modes/transition.private.json').exists(): select_mode('recover')
        select_mode('video')
        using_video=True
        for shot in TRACKS[NUMBER]:
            loc=folder(shot)
            if (loc/'completed.json').exists(): continue
            for attempt in range(2):
                if (loc/'render').exists():
                    (loc/'render').rename(loc/f'render-ripper3-attempt-{int(time.time())}')
                write(ROOT/'ripper3-wave.json',{'state':'rendering assigned title','album':NUMBER,'shot':shot['index']})
                started=time.monotonic()
                try:
                    ripper3(shot)
                    verify_render(shot)
                except Exception as err:
                    print(f'RETRY {NUMBER:02d}/{shot["index"]:03d}: {err}',flush=True)
                    write(loc/'error-ripper3-lead.json',{'message':str(err)})
                    if any(QUEUE.glob('*.running.json')): raise
                    select_mode('video')
                else:
                    write(loc/'completed.json',{'host':'ripper3','elapsed_seconds':round(time.monotonic()-started,2)})
                    print(f'RENDERED ripper3 {NUMBER:02d}/{shot["index"]:03d}',flush=True)
                    break
    finally:
        try:
            if using_video: select_mode('images')
        finally:
            for job in hold.glob('*.job.json'): job.rename(FLUX/job.name)
            write(ROOT/'ripper3-wave.json',{'state':'remaining guides','album':NUMBER})

if __name__=='__main__':
    main()
