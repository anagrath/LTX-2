"""Stage one title and let the existing Ripper lease render its remaining shots."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import time
import uuid

from production import HOME, ROOT, SSH, TRACKS, folder, verify_render, write, read, verify_guide

HOST='ripper'
REMOTE_HOME='/home/anagrath'
HELPERS=REMOTE_HOME+'/Code/elschema/helpers'
LTX=REMOTE_HOME+'/ai/code/LTX-2'
PY=LTX+'/.venv/bin/python'

def ssh(args,**kw):
    return subprocess.run(SSH+[HOST,shlex.join([str(x) for x in args])],**kw)

def recycle_idle():
    script=r'''
set -eu
for slot in 1 2 3 4 5 6 7 8 9 10 11 12; do
  test "$(redis-cli -n 1 LLEN piper_tts_jobs)" = 0
  if test "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -ge 20500000; then break; fi
  systemctl --user try-restart "ripper-piper-slot-$slot.service"
  systemctl --user is-active --quiet "ripper-piper-slot-$slot.service"
done
awk '/MemAvailable/{print}' /proc/meminfo
'''
    ssh(['bash','-c',script],check=True,timeout=100)

def main(host_number=4):
    lease=os.environ.get('COMPUTE_RESERVATION','')
    assert lease.startswith('qa-')
    hold=[]
    local=ROOT/f'{host_number:02d}'
    for n in (host_number,12):
        src=ROOT/f'{n:02d}'/'audio-assigned.json'
        dest=src.with_name('audio-ripper-batch.json')
        if src.exists(): src.rename(dest); hold.append((src,dest))
    try:
        for _ in range(50):
            state=read(ROOT/'assigned-hosts.json')['ripper']
            if state['state']=='waiting for eligible input': break
            time.sleep(3)
        else: raise TimeoutError('Ripper did not finish its preceding job')
        ready_count=0
        for _ in range(2400):
            commands=subprocess.check_output(['ps','-eo','args='],text=True).splitlines()
            recovering=any(str(ROOT/'run-ripper-video.py') in row and ' --job ' in row
                           and row.split()[0].endswith('python3') for row in commands if row.split())
            ready=ssh(['env','LD_LIBRARY_PATH='+REMOTE_HOME+'/.cache/ripper-nvml-595.99.02',
                       'python3',HELPERS+'/ripper_rtx/host.py','status'],check=True,text=True,capture_output=True)
            if not recovering and json.loads(ready.stdout)['mode']=='piper':
                ready_count+=1
                if ready_count>=4: break
            else:
                ready_count=0
            time.sleep(7)
        else: raise TimeoutError('Ripper remained busy on the preceding managed work')
        missing=[]
        for shot in TRACKS[host_number]:
            loc=folder(shot)
            if (loc/'completed.json').exists(): continue
            try:
                verify_render(shot)
            except (FileNotFoundError,ValueError,AssertionError,KeyError):
                missing.append(shot)
            else:
                write(loc/'completed.json',{'host':'ripper','recovered':True})

        if not missing: return
        assert all(verify_guide(s['guide']) for s in missing)
        remote=REMOTE_HOME+'/ai/outputs/fu-ripper-title-'+uuid.uuid4().hex[:12]
        ssh(['mkdir','-m','700',remote],check=True)
        subprocess.run(['rsync','-rt',str(ROOT/'ripper-batch-worker.py'),f'ripper:{remote}/'],check=True,timeout=40)
        paths=[]
        for s in missing:
            base=f'{remote}/{s["index"]:03d}'
            ssh(['mkdir','-m','700',base],check=True)
            job=read(s['job'])
            for key,name in (('image','guide.png'),('audio','audio.wav'),('story_plan','story.json')):
                subprocess.run(['rsync','-rt',job[key],f'ripper:{base}/{name}'],check=True,timeout=40)
                job[key]=base+'/'+name
            job.update(output_dir=base+'/render',identity_references=[{'image':job['image'],'strength':.75}])
            remote_job=base+'/job.json'
            ssh(['python3','-c','from pathlib import Path; import sys; Path(sys.argv[1]).write_text(sys.stdin.read())',remote_job],
                input=json.dumps(job),text=True,check=True)
            paths.append(remote_job)
        manifest=remote+'/jobs.json'
        ssh(['python3','-c','from pathlib import Path; import sys; Path(sys.argv[1]).write_text(sys.stdin.read())',manifest],
            input=json.dumps(paths),text=True,check=True)
        recycle_idle()
        env=['env','PYTHONPATH='+LTX+':'+HELPERS,'HF_HUB_OFFLINE=1','TRANSFORMERS_OFFLINE=1',
             'TOKENIZERS_PARALLELISM=false']
        ssh([*env,PY,HELPERS+'/ripper_rtx/preflight.py','video',paths[0]],check=True,timeout=90)
        command=['python3',str(ROOT/'run-ripper-command.py'),*env,PY,remote+'/ripper-batch-worker.py',manifest]
        target=ROOT/'ripper-batch-state.json'
        write(target,{'state':'rendering assigned title','album':host_number,'remote':remote,'remaining':len(missing)})
        with (local/'ripper-batch.log').open('w') as log:
            driver=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
            pending=missing[:]
            while pending:
                for shot in pending[:]:
                    path=f'{remote}/{shot["index"]:03d}/render'
                    if ssh(['test','-s',path+'/result.json']).returncode: continue
                    state=ssh(['jq','-r','.status',path+'/result.json'],check=True,capture_output=True,text=True).stdout.strip()
                    if state!='completed': continue
                    dst=folder(shot)/'render'
                    if dst.exists(): dst.rename(dst.with_name('render-before-batch-'+uuid.uuid4().hex[:8]))
                    dst.mkdir()
                    subprocess.run(['rsync','-rt',f'ripper:{path}/',str(dst)+'/'],check=True,timeout=100)
                    verify_render(shot)
                    write(folder(shot)/'completed.json',{'host':'ripper','batch':True})
                    pending.remove(shot)
                    print(f'RENDERED ripper {host_number:02d}/{shot["index"]:03d}',flush=True)
                if not pending: break
                if driver.poll() is not None:
                    raise RuntimeError(f'Ripper batch exited {driver.returncode}, {len(pending)} shots remain')
                time.sleep(18)
            if driver.wait(timeout=150): raise RuntimeError(f'Ripper restore exited {driver.returncode}')
        write(target,{'state':'complete, returned to Piper','album':host_number,'remote':remote})
    finally:
        for src,dest in hold:
            if dest.exists(): dest.rename(src)

if __name__=='__main__':
    main()
