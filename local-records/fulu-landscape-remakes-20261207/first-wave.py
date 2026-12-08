"""Finish the earliest titles on CUDA while the other hosts keep rendering."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from production import HOME, ROOT, COMPUTE, FLUX, QUEUE, ripper3, verify_guide, verify_render, folder, TRACKS, write, read

PAUSED=(7,1,6)
MODE=['node',str(COMPUTE/'ai-mode.js')]
def select_mode(name):
    subprocess.run(MODE+[name],check=True,timeout=960)

def main():
    lease=os.environ['COMPUTE_RESERVATION']
    subprocess.run(['node',str(COMPUTE/'compute-control.js'),'check',lease],check=True)
    for n in PAUSED:
        assert (ROOT/f'{n:02d}'/'audio.json').is_file()
        for shot in TRACKS[n]:
            assert verify_guide(shot['guide'])
    hold=FLUX/'fulu-remakes-first-wave'
    hold.mkdir(exist_ok=True,mode=0o700)
    markers=[]
    using_video=False
    try:
        for n in PAUSED:
            parent=ROOT/f'{n:02d}'
            ready=parent/'audio.json'
            paused=parent/'audio-ripper3-wave.json'
            ready.rename(paused)
            markers.append((paused,ready))
        time.sleep(2)
        for slip in ROOT.glob('*/guides/*/*.queue.txt'):
            source=Path(slip.read_text().strip())
            if source.parent!=FLUX or not source.name.endswith('.job.json'):
                raise ValueError(f'Unexpected FLUX queue path for {slip}')
            try: source.rename(hold/source.name)
            except FileNotFoundError: pass
        for _ in range(650):
            if not list(FLUX.glob('*.running.json')): break
            time.sleep(2)
        else: raise TimeoutError('FLUX did not finish the active request')
        if any(FLUX.glob('*.job.json')):
            raise RuntimeError('Unrelated FLUX requests are still waiting')
        if (HOME/'.local/share/ai-modes/transition.private.json').exists():
            select_mode('recover')
        select_mode('video')
        using_video=True
        write(ROOT/'ripper3-wave.json',{'state':'video','titles':PAUSED,'pending_flux':len(list(hold.glob('*.job.json')))})
        for n in PAUSED:
            for shot in TRACKS[n]:
                active=read(ROOT/'hosts.json')
                occupied=any(value.get('album')==n and value.get('shot')==shot['index']
                    and value.get('state')=='rendering' for host,value in active.items() if host!='ripper3')
                loc=folder(shot)
                if (loc/'completed.json').exists() or occupied:
                    continue
                if (loc/'render').exists():
                    (loc/'render').rename(loc/f'render-attempt-wave-{int(time.time())}')
                write(ROOT/'ripper3-wave.json',{'state':'rendering','album':n,'shot':shot['index']})
                start=time.monotonic()
                try:
                    ripper3(shot)
                    verify_render(shot)
                    write(loc/'completed.json',{'host':'ripper3','elapsed_seconds':round(time.monotonic()-start,2)})
                    print(f'RENDERED ripper3 {n:02d}/{shot["index"]:03d}',flush=True)
                except Exception as err:
                    write(loc/'error-ripper3-wave.json',{'message':str(err)})
                    if not any(QUEUE.glob('*.running.json')):
                        select_mode('video')
                    else:
                        raise
            active=read(ROOT/'hosts.json')
            missing=[shot for shot in TRACKS[n] if not (folder(shot)/'completed.json').exists()]
            if missing:
                paused,ready=next(x for x in markers if x[0].parent.name==f'{n:02d}')
                paused.rename(ready)
                markers.remove((paused,ready))
    finally:
        for old,ready in markers:
            if old.exists(): old.rename(ready)
        if using_video:
            select_mode('images')
        for job in hold.glob('*.job.json'):
            job.rename(FLUX/job.name)
        write(ROOT/'ripper3-wave.json',{'state':'returned to FLUX'})

if __name__=='__main__':
    main()
