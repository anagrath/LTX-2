"""Render a complete title to a verified rolling Shared review delivery."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile

from prepare import ROOT, SHARED, audio_hash, digest, ff, read, run, write

def packet_timing(path):
    return subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','packet=pts,dts,duration,side_data_list','-of','json',str(path)])

def stream(path, selector):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams',selector,
        '-show_streams','-of','json',str(path)]))['streams'][0]

def verify_render(shot):
    job=read(shot['job'])
    folder=Path(job['output_dir'])
    result=read(folder/'result.json')
    assert result['status']=='completed' and result['frames']==shot['native_frames']
    assert result['audio_conditioned'] and not result['audio_regenerated']
    assert result['audio_sha256']==digest(job['audio'])
    assert (result['width'],result['height'],result['fps'])==(1024,576,24)
    assert (folder/'video.mp4').stat().st_size>1024
    return folder/'video.mp4'

def encode(item):
    shot, last, crop = item
    video=verify_render(shot)
    piece=video.parent.parent/'piece.mp4'
    vf='scale=1920:1080:flags=lanczos,setsar=1'
    if crop:
        width,height,x,y=crop
        assert all(value >= 0 and value % 2 == 0 for value in crop)
        assert width > 0 and height > 0 and x+width <= 1024 and y+height <= 576
        vf=f'crop={width}:{height}:{x}:{y},'+vf
    if last:
        frames=min(16,shot['used_frames'])
        vf+=f",fade=t=out:s={shot['used_frames']-frames}:n={frames}"
    ff('-threads','2','-i',video,'-an','-frames:v',shot['used_frames'],'-vf',vf,
        '-c:v','libx264','-threads','3','-preset','fast','-profile:v','high','-crf','17',
        '-pix_fmt','yuv420p','-r','24','-video_track_timescale','24000',piece)
    return piece

def quality_on_mac(preview):
    ssh=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','mac']
    directory=subprocess.check_output(ssh+['mktemp -d /tmp/fu-remake-review.XXXXXX'],text=True).strip()
    vision=ROOT.parent/'fulu-landscape-20261128/qc-vision.swift'
    playback=ROOT.parent/'fulu-just-like-tupac-20261122/video-review-01/mac-avplayer.swift'
    remote_file='/Volumes/Shared/'+str(preview.relative_to(Path.home()/'Shared'))
    try:
        run('scp','-q',vision,playback,f'mac:{directory}/',timeout=25)
        result={}
        for script,key,limit in ((vision,'ocr',350),(playback,'mac_playback',40)):
            cmd=shlex.join(['swift',f'{directory}/{script.name}',remote_file])
            out=subprocess.check_output(ssh+[cmd],text=True,timeout=limit).strip()
            result[key]=json.loads(out) if key=='ocr' else out
        return result
    finally:
        subprocess.run(ssh+[shlex.join(['rm','-f',f'{directory}/{vision.name}',f'{directory}/{playback.name}'])],
                       check=False,timeout=10)
        subprocess.run(ssh+[shlex.join(['rmdir',directory])],check=False,timeout=10)

def finish(number):
    track=ROOT/f'{number:02d}'
    r=read(track/'RESUME.json')
    target=Path(r['shared_video'])
    if (track/'delivery.json').is_file():
        logged=read(track/'delivery.json')
        assert target.is_file() and digest(target)==logged['sha256']
        return logged
    shots=read(track/'shots.json')
    reframe_path=track/'finish-reframe.json'
    reframes=read(reframe_path)['shots'] if reframe_path.exists() else {}
    for shot in shots:
        verify_render(shot)
    with ThreadPoolExecutor(max_workers=3) as pool:
        pieces=list(pool.map(encode,((s,i==len(shots)-1,reframes.get(str(s['index'])))
                                    for i,s in enumerate(shots))))
    concat=track/'concat.txt'
    lines=[]
    for shot,piece in zip(shots,pieces,strict=True):
        start=round(shot['start_frame']*1_000_000/24)
        end=round(shot['end_frame']*1_000_000/24)
        lines.extend((f"file '{piece.relative_to(track)}'", f'duration {(end-start)/1_000_000:.6f}'))
    concat.write_text('\n'.join(lines)+'\n')
    source=Path(r['source_video'])
    finished=track/target.name
    ff('-f','concat','-safe','1','-i',concat,'-i',source,'-map','0:v:0','-map','1:a:0',
       '-c','copy','-movflags','+faststart','-metadata',f"title={r['title']}",finished)
    video=stream(finished,'v:0')
    assert (video['width'],video['height'],video['avg_frame_rate'],video['time_base'])==(1920,1080,'24/1','1/24000')
    assert int(video['nb_frames'])==r['source_frames']
    pts=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'packet=pts','-of','json',str(finished)]))['packets']
    assert sorted(int(p['pts']) for p in pts)==list(range(0,r['source_frames']*1000,1000))
    assert audio_hash(finished)==audio_hash(source)==r['source_audio_hash']
    assert packet_timing(finished)==packet_timing(source)
    ff('-threads','4','-i',finished,'-f','null','-')
    checksum=digest(finished)
    SHARED.mkdir(parents=True,exist_ok=True)
    incoming=SHARED/'.incoming'
    incoming.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=incoming,suffix='.mp4',delete=False) as staged:
        temporary=Path(staged.name)
    try:
        shutil.copyfile(finished,temporary)
        temporary.chmod(0o664)
        assert digest(temporary)==checksum
        qc=quality_on_mac(temporary)
        write(track/'mac-qc.json',qc)
        if qc['ocr']['hits'] and not (track/'ocr-reviewed.json').is_file():
            temporary.unlink(missing_ok=True)
            write(track/'review-needed.json',{'reason':'Review sampled OCR hits','qc':str(track/'mac-qc.json'),
                                              'complete_video':str(finished)})
            return {}
        if target.exists():
            assert digest(target)==checksum
        else:
            os.link(temporary,target)
        receipt={'title':r['title'],'shared_video':str(target),'sha256':checksum,
            'frames':r['source_frames'],'fps':24,'width':1920,'height':1080,
            'audio_packet_sha256':r['source_audio_hash'],'mac_playback':qc['mac_playback'],'ocr':qc['ocr'],
            'owner_review':'pending','publish':'Shared review copy'}
        write(track/'delivery.json',receipt)
        (track/'review-needed.json').unlink(missing_ok=True)
        write(track/'RESUME.json',{**r,'stage':'Shared review delivered','delivery':receipt})
        print(f'DELIVERED {number:02d} {r["title"]} {target}',flush=True)
        return receipt
    finally:
        temporary.unlink(missing_ok=True)
