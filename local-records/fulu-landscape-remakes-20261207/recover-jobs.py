"""Retry incomplete work on its assigned host once that title's main queue drains."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import shlex
import subprocess
import time
import uuid

from production import ROOT, SSH, QUEUE, TRACKS, ROUTING, Portable, ripper, ripper3, folder, verify_guide, verify_render, write, read
from finish import finish

def stop_idle_portable(host, lease):
    code="""import os,signal,subprocess,sys
lease=sys.argv[1]
for row in subprocess.check_output(['ps','-axo','pid=,args='],text=True).splitlines():
    fields=row.strip().split()
    if len(fields)>=5 and fields[-1]==lease and fields[-3].endswith('/portable.py'):
        os.kill(int(fields[0]),signal.SIGTERM)
"""
    subprocess.run(SSH+[host,shlex.join(['python3','-c',code,lease])],check=True,timeout=20)

def retry(host, n, shots):
    portable=None
    saved=[]
    try:
        if host in ('mac','halo'):
            stop_idle_portable(host,os.environ['COMPUTE_RESERVATION'])
            time.sleep(3)
            portable=Portable(host)
        for shot in shots:
            f=folder(shot)
            retry_path=f/f'retry-{host}.json'
            attempt=int(read(retry_path).get('attempts',0)) if retry_path.exists() else 0
            if attempt>=2: continue
            write(retry_path,{'attempts':attempt+1,'status':'running'})
            if (f/'render').exists(): (f/'render').rename(f/f'render-attempt-retry-{uuid.uuid4().hex[:8]}')
            start=time.monotonic()
            try:
                if portable: portable.render(n,shot)
                elif host=='ripper': ripper(shot)
                else: ripper3(shot)
                verify_render(shot)
                elapsed=round(time.monotonic()-start,2)
                saved.append((f,elapsed))
                print(f'RECOVERED {host} {n:02d}/{shot["index"]:03d}',flush=True)
            except Exception as err:
                write(retry_path,{'attempts':attempt+1,'status':'failed','message':str(err)})
                print(f'RETRY FAILED {host} {n:02d}/{shot["index"]:03d}: {err}',flush=True)
                if portable: portable.close()
    finally:
        if portable: portable.close()
        for f,elapsed in saved:
            write(f/'completed.json',{'host':host,'elapsed_seconds':elapsed,'recovered':True})

def active(unit):
    return subprocess.run(['systemctl','--user','is-active','--quiet',unit]).returncode==0

def main():
    if not os.environ.get('COMPUTE_RESERVATION','').startswith('qa-'):
        raise RuntimeError('Missing album production reservation')
    workers={}
    exports={}
    with ThreadPoolExecutor(max_workers=4) as retry_pool, ThreadPoolExecutor(max_workers=1) as export_pool:
        while active('fulu-landscape-assigned'):
            states=read(ROOT/'assigned-hosts.json')
            for host,numbers in ROUTING.items():
                task=workers.get(host)
                if task and not task.done(): continue
                if task and task.exception(): print(f'Recovery {host}: {task.exception()}',flush=True)
                workers.pop(host,None)
                if states.get(host,{}).get('state')!='waiting for eligible input': continue
                for n in numbers:
                    track=ROOT/f'{n:02d}'
                    todo=[s for s in TRACKS[n] if not (folder(s)/'completed.json').exists()]
                    if not todo: continue
                    if not (track/'audio-assigned.json').exists(): break
                    if not all(verify_guide(s['guide']) for s in todo): break
                    if not all((folder(s)/f'error-{host}.json').exists() for s in todo): break
                    candidates=[]
                    for s in todo:
                        p=folder(s)/f'retry-{host}.json'
                        if not p.exists() or read(p).get('attempts',0)<2: candidates.append(s)
                    if candidates: workers[host]=retry_pool.submit(retry,host,n,candidates)
                    break
            for n in TRACKS:
                track=ROOT/f'{n:02d}'
                if (track/'delivery.json').exists(): continue
                if n in exports:
                    if not exports[n].done(): continue
                    job=exports.pop(n)
                    if job.exception(): print(f'Export retry {n:02d}: {job.exception()}',flush=True)
                if not (track/'finish-error.json').exists() or (track/'retry-export.json').exists(): continue
                write(track/'retry-export.json',{'attempts':1})
                exports[n]=export_pool.submit(finish,n)
            time.sleep(15)

if __name__=='__main__':
    main()
