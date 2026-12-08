"""Dispatch verified shot inputs on four hosts and publish titles as they complete."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import selectors
import shlex
import shutil
import subprocess
import threading
import time
import uuid

from prepare import HOME, ORDER, ROOT, digest, read, write
from finish import finish, verify_render

QA=os.environ.get('COMPUTE_RESERVATION','')
PREVIOUS_LEASE=os.environ.get('FULU_PREVIOUS_LEASE','')
COMPUTE=HOME/'Code/elschema/helpers'
FLUX=HOME/'.local/share/flux3/queue'
LTX=HOME/'ai/code/LTX-2'
QUEUE=HOME/'ai/experiments/ltx-setup-20261102/refined-standing-41/queue'
SSH=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=3']
REMOTE='ai/outputs/fulu-landscape-remakes-20261207'
HOSTS=('ripper3','ripper','halo','mac')
ROUTING=read(ROOT/'routing.json')
assert sorted(n for values in ROUTING.values() for n in values)==list(range(1,14))
assert set(ROUTING)==set(HOSTS)
LOCK=threading.Lock()
BUSY=set()
HOST_STATE={}
TRACKS={number:read(ROOT/f'{number:02d}'/'shots.json') for number in ORDER}
GUIDES={g['image']:g for number in ORDER for g in read(ROOT/f'{number:02d}'/'guides.json')}
FAILURES={}
STOP=threading.Event()

def update_host(host, **value):
    with LOCK:
        HOST_STATE[host]=value
        write(ROOT/'assigned-hosts.json',HOST_STATE)

def folder(shot):
    return Path(shot['job']).parent

def verify_guide(guide):
    from PIL import Image
    expected=Path(guide['image'])
    if not expected.is_file():
        return False
    receipt=Path(guide.get('receipt', str(Path(guide['job']).with_suffix('.receipt.json'))))
    if receipt.is_file():
        return True
    job=Path(guide['job'])
    queued=Path(job.with_suffix('.queue.txt').read_text().strip())
    artifact=queued.with_name(queued.name.replace('.job.json','.done.json'))
    if not artifact.is_file():
        return False
    with Image.open(expected) as im:
        assert im.size==(1024,576)
        im.verify()
    shutil.copyfile(artifact,receipt)
    return True

def flux_finished():
    for guide in GUIDES.values():
        if not verify_guide(guide):
            return False
    return True

def select(host):
    with LOCK:
        # A machine owns a title through all remaining shots before starting its next one.
        for n in ROUTING[host]:
            track=ROOT/f'{n:02d}'
            if not (track/'audio-assigned.json').is_file() or (track/'delivery.json').is_file():
                continue
            if all((folder(s)/'completed.json').exists() for s in TRACKS[n]):
                continue
            for shot in TRACKS[n]:
                key=n,shot['index']
                if key in BUSY or host in FAILURES.get(key,set()):
                    continue
                loc=folder(shot)/'render/result.json'
                if loc.exists() and read(loc).get('status')=='completed':
                    try:
                        verify_render(shot)
                    except (AssertionError, OSError, ValueError, KeyError):
                        pass
                    else:
                        if not (folder(shot)/'completed.json').exists():
                            write(folder(shot)/'completed.json',{'host':host,'recovered':True})
                        continue
                if not verify_guide(shot['guide']):
                    continue
                BUSY.add(key)
                return n, shot
            return None
    return None

def receive_json(proc, time_limit):
    selector=selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ)
    try:
        deadline=time.monotonic()+time_limit
        while time.monotonic()<deadline:
            if not selector.select(max(0,deadline-time.monotonic())):
                break
            line=proc.stdout.readline()
            if not line:
                raise RuntimeError(f'Remote LTX process ended ({proc.poll()})')
            try:
                return json.loads(line)
            except ValueError:
                print(line.strip(),flush=True)
    finally:
        selector.close()
    raise TimeoutError('Remote LTX timed out')

class Portable:
    def __init__(self,host):
        self.host=host
        self.process=None
        self.log=None
        self.remote_home=subprocess.check_output(SSH+[host,'pwd'],text=True).strip()

    def start(self):
        host=self.host
        root=self.remote_home+'/'+REMOTE
        runt=f'{self.remote_home}/ai/outputs/video-pipeline-expansion-20261203/ltx-{host}'
        assignments=['HF_HUB_OFFLINE=1','TRANSFORMERS_OFFLINE=1','PYTHONUNBUFFERED=1',
                     f'PATH={runt}/venv/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin',
                     f'TMPDIR={runt}/tmp']
        if host=='mac':
            assignments+=['PYTORCH_ENABLE_MPS_FALLBACK=0','MPS_SDPA_SKIP_CALIBRATION=1',
              f'PYTHONPATH={runt}/torch214-m4-benchmark/packages:{runt}/torch212/packages:{runt}/src']
        else:
            assignments += [f'HF_HOME={runt}/cache/hf',f'MIOPEN_CUSTOM_CACHE_DIR={runt}/cache/miopen',
                f'TRITON_CACHE_DIR={runt}/cache/triton']
        tail=['env',*assignments,f'{runt}/venv/bin/python','-u',f'{root}/portable.py',host,QA]
        remote=shlex.join(tail)
        self.log=(ROOT/f'{host}-render.log').open('a')
        self.process=subprocess.Popen(SSH+[host,remote],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=self.log,text=True,bufsize=1)
        state=receive_json(self.process,900)
        if state.get('status')!='ready':
            raise RuntimeError(str(state))
        print(f'READY {host} {state}',flush=True)

    def close(self):
        if not self.process: return
        try:
            self.process.stdin.close()
            try: self.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.process.terminate()
                self.process.wait(timeout=15)
        finally:
            self.log.close()
            self.process=None

    def render(self,n,shot):
        if self.process is None or self.process.poll() is not None:
            self.close()
            self.start()
        local=folder(shot)
        job=read(shot['job'])
        remote=f'{REMOTE}/tasks/{n:02d}-{shot["index"]:03d}-{uuid.uuid4().hex[:8]}'
        subprocess.run(SSH+[self.host,shlex.join(['mkdir','-p',remote])],check=True,timeout=20)
        dest=f'{self.host}:{remote}/'
        subprocess.run(['rsync','-rt',shot['job'],job['audio'],job['story_plan'],dest],check=True,timeout=40)
        subprocess.run(['rsync','-rt',job['image'],f'{dest}guide.png'],check=True,timeout=40)
        self.process.stdin.write(json.dumps({'folder':self.remote_home+'/'+remote})+'\n')
        self.process.stdin.flush()
        state=receive_json(self.process,1500)
        if state.get('status')!='completed':
            self.close()
            raise RuntimeError(str(state))
        result=local/'render'
        result.mkdir()
        subprocess.run(['rsync','-rt',f'{self.host}:{remote}/render/',str(result)+'/'],check=True,timeout=120)

def ripper(shot):
    target=folder(shot)/'ripper-return'
    logfile=folder(shot)/'ripper.log'
    with logfile.open('a') as log:
        subprocess.run(['python3',str(ROOT/'run-ripper-video.py'),'--job',shot['job'],'--output',str(target)],
                       stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1800)
    (target/'generated').rename(folder(shot)/'render')

def ripper3(shot):
    dest=folder(shot)/'ltx.queue.txt'
    submitted=subprocess.check_output([str(LTX/'.venv/bin/python'),str(LTX/'ripper3_ltx_worker.py'),
        'submit','--queue',str(QUEUE),'--job',shot['job']],text=True).strip()
    dest.write_text(submitted+'\n')
    stem=submitted.removesuffix('.job.json')
    for _ in range(900):
        done=Path(stem+'.done.json')
        if done.exists():
            shutil.copyfile(done,folder(shot)/'ripper3.receipt.json')
            return
        failed=Path(stem+'.failed.json')
        if failed.exists(): raise RuntimeError(failed.read_text())
        time.sleep(2)
    raise TimeoutError('Ripper3 queue did not finish the shot')

def wait_previous_work(host):
    if host=='ripper3' or not PREVIOUS_LEASE:
        return
    while not STOP.is_set():
        state=read(ROOT/'hosts.json').get(host,{})
        if state.get('state')!='rendering':
            break
        update_host(host,state='finishing previous assignment',album=state.get('album'),shot=state.get('shot'))
        STOP.wait(3)
    if host in ('halo','mac'):
        # The predecessor's SSH worker is then idle. Release its lock before
        # this controller takes ownership. Match only its reservation and script.
        stop_script="""import os, signal, subprocess, sys
lease=sys.argv[1]
for row in subprocess.check_output(['ps','-axo','pid=,args='],text=True).splitlines():
    fields=row.strip().split()
    if len(fields)>=5 and fields[-1]==lease and fields[-3].endswith('/portable.py'):
        os.kill(int(fields[0]),signal.SIGTERM)
"""
        subprocess.run(SSH+[host,shlex.join(['python3','-c',stop_script,PREVIOUS_LEASE])],
                       check=True,timeout=20)
        STOP.wait(4)

def worker(host):
    wait_previous_work(host)
    portable=Portable(host) if host in ('halo','mac') else None
    try:
        if host=='ripper3':
            update_host(host,state='preparing FLUX guides')
            while not STOP.is_set() and not flux_finished(): time.sleep(5)
            # Images-mode recovery can take place once this production queue drains.
            if (HOME/'.local/share/ai-modes/transition.private.json').exists():
                subprocess.run(['node',str(COMPUTE/'ai-mode.js'),'recover'],check=True,timeout=900)
            subprocess.run(['node',str(COMPUTE/'ai-mode.js'),'video'],check=True,timeout=960)
        while not STOP.is_set():
            task=select(host)
            if task is None:
                update_host(host,state='waiting for eligible input')
                STOP.wait(5)
                continue
            n,shot=task
            key=n,shot['index']
            begin=time.time()
            update_host(host,state='rendering',album=n,shot=shot['index'],started=begin)
            try:
                old=folder(shot)/'render'
                if old.exists():
                    old.rename(old.with_name('render-attempt-'+uuid.uuid4().hex[:8]))
                if portable: portable.render(n,shot)
                elif host=='ripper': ripper(shot)
                else: ripper3(shot)
                verify_render(shot)
                write(folder(shot)/'completed.json',{'host':host,'elapsed_seconds':round(time.time()-begin,2)})
                print(f'RENDERED {host} {n:02d}/{shot["index"]:03d}',flush=True)
            except Exception as err:
                with LOCK:
                    FAILURES.setdefault(key,set()).add(host)
                write(folder(shot)/f'error-{host}.json',{'message':str(err)})
                print(f'FAILED {host} {n:02d}/{shot["index"]:03d}: {err}',flush=True)
                if portable: portable.close()
                if host=='ripper3':
                    subprocess.run(['node',str(COMPUTE/'ai-mode.js'),'video'],check=False,timeout=960)
            finally:
                with LOCK: BUSY.discard(key)
    finally:
        if portable: portable.close()

def check_inputs():
    for n in ORDER:
        track=ROOT/f'{n:02d}'
        for guide in read(track/'guides.json'):
            dest=Path(guide['job']).with_suffix('.queue.txt')
            if guide['reused_pilot'] or not dest.exists(): continue
            job=dest.read_text().strip()
            failed=Path(job.removesuffix('.job.json')+'.failed.json')
            if failed.exists() and not Path(guide['image']).exists():
                result=read(guide['job'])
                attempt=Path(guide['job']).with_suffix('.retry.json')
                if attempt.exists():
                    raise RuntimeError(f'FLUX guide remains blocked: {guide["image"]}')
                result['images']=result['images'][:2]
                attempt.write_text(json.dumps(result,indent=2)+'\n')
                returned=subprocess.check_output([str(HOME/'ai/code/FLUX-3/.venv/bin/python'),
                    str(HOME/'ai/code/FLUX-3/ripper3_flux_worker.py'),'submit','--queue',str(FLUX),'--job',str(attempt)],text=True)
                dest.write_text(returned)

def status():
    out=[]
    for n in ORDER:
        root=ROOT/f'{n:02d}'
        r=read(root/'RESUME.json')
        done=sum((folder(s)/'completed.json').is_file() for s in TRACKS[n])
        out.append({'album':n,'title':r['title'],'shots_ready':done,'shots_total':len(TRACKS[n]),
                    'delivered':(root/'delivery.json').is_file(),'review_needed':(root/'review-needed.json').is_file()})
    write(ROOT/'assigned-status.json',{'tracks':out,'host_status':'assigned-hosts.json'})
    return out

def main():
    if not QA.startswith('qa-'):
        raise RuntimeError('Use the managed distributed-only media reservation')
    subprocess.run(['node',str(COMPUTE/'compute-control.js'),'check',QA],check=True)
    with ThreadPoolExecutor(max_workers=4) as renderers, ThreadPoolExecutor(max_workers=1) as finishing:
        threads={renderers.submit(worker,h):h for h in HOSTS}
        exports={}
        try:
            while True:
                tracks=status()
                if all(t['delivered'] for t in tracks): break
                check_inputs()
                for t in tracks:
                    n=t['album']
                    if t['delivered'] or t['shots_ready']!=t['shots_total']:
                        continue
                    if n==7 and PREVIOUS_LEASE and subprocess.run(
                            ['systemctl','--user','is-active','--quiet','fulu-landscape-remakes']).returncode==0:
                        continue
                    if n in exports:
                        if not exports[n].done(): continue
                        result=exports.pop(n)
                        try: result.result()
                        except Exception as err:
                            write(ROOT/f'{n:02d}'/'finish-error.json',{'message':str(err)})
                            print(f'FINISH ERROR {n:02d}: {err}',flush=True)
                        continue
                    if (ROOT/f'{n:02d}'/'finish-error.json').exists(): continue
                    if t['review_needed'] and not (ROOT/f'{n:02d}'/'ocr-reviewed.json').exists(): continue
                    exports[n]=finishing.submit(finish,n)
                for task,host in threads.items():
                    if task.done():
                        error=task.exception()
                        if error:
                            print(f'WORKER ERROR {host}: {error}',flush=True)
                            update_host(host,state='failed',error=str(error))
                time.sleep(5)
        finally:
            STOP.set()

if __name__=='__main__':
    main()
