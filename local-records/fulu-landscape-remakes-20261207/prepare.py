"""Freeze the 13 album timelines and prepare new photo-derived guides and song audio."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
PREVIOUS = ROOT.parent / 'fulu-landscape-20261128'
PILOT = PREVIOUS / 'lip-sync-review-20261207'
SOURCES = HOME / 'Shared/Images/Fu Lu'
SHARED = HOME / 'Shared/Audio/Play It Again, Fu/Music Videos/Landscape Remakes'
ORDER = (7, 1, 6, 4, 8, 3, 13, 5, 12, 11, 9, 2, 10)
PHOTO_GROUPS = {
    'face': ('1802','4966','4340','4965'),
    'car': ('0134','4966','1803','4341'),
    'home': ('4341','4967','1912','1802'),
    'rest': ('0074','2401','0024','2399'),
    'body': ('1910','0134','4965','4342'),
    'warm': ('0025','0075','1909','4340'),
    'wide': ('1911','1912','4964','1803'),
}

def read(path):
    return json.loads(Path(path).read_text())

def write(path, obj):
    path = Path(path)
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2) + '\n')
    tmp.replace(path)

def digest(path):
    with Path(path).open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()

def run(*args, **kw):
    return subprocess.run([str(x) for x in args], check=True, **kw)

def ff(*args):
    run('ffmpeg','-nostdin','-v','error','-xerror','-y',*args)

def audio_hash(source):
    return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(source),
        '-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()

def prepare_photos():
    folder = ROOT / 'photos'
    folder.mkdir(exist_ok=True)
    records = {}
    for path in sorted(SOURCES.glob('IMG_*.png')):
        target = folder / path.name
        if not target.exists():
            with Image.open(path) as photo:
                img = ImageOps.exif_transpose(photo).convert('RGB')
                img.thumbnail((768,768))
                img.save(target)
        records[path.stem[4:]] = {'source':str(path),'source_sha256':digest(path),
                                  'input':str(target),'input_sha256':digest(target)}
    assert len(records) == 20
    write(ROOT/'photo-sources.json', records)
    return records

def group_for(scene, music):
    if any(word in scene for word in ('jeep','ride','passenger','car','drive','console')): return 'car'
    if any(word in scene for word in ('pillow','nap','cuddle','scratch','belly','sleep','chair')): return 'rest'
    if 'close' in scene or music: return 'face'
    if any(word in scene for word in ('strut','walk','road','summit','path','golden')): return 'body'
    if 'porch' in scene or 'outside' in scene: return 'wide'
    if 'door' in scene or 'couch' in scene: return 'home'
    return 'warm'

def is_performer(plan, original_number, shot):
    if original_number == 1: return True
    if original_number == 2:
        return bool(shot.get("lyrics_audit")) and shot["scene"] in ("waiting","window","singing","reunion")
    if original_number == 3:
        return shot["scene"] in ("passenger","close","summit","golden")
    performer = re.sub('[^a-z]', '', str(plan.get('active_singer','')).lower())
    if performer in ('fulu','fu'): return True
    if 'offscreen' in performer or not performer: return False
    return performer.startswith('fuluonly')

def old_stage_map():
    batch = read(PREVIOUS/'RESUME.json')
    return {i['source_index']:Path(i['resume']).parent for i in batch['planned']}

def plan():
    photos = prepare_photos()
    old_stages = old_stage_map()
    originals = {1:1,2:3,3:4,4:12,5:7,6:10,7:8,8:6,9:9,10:2,11:5,12:11,13:13}
    catalog = {i['number']:i for i in read(PREVIOUS/'upload-exports/status.json')['files']}
    write(ROOT/'RESUME.json', {'play':'Original Full-Song Music Video','stage':'Production in progress',
        'titles':13,'photo_inputs':'photo-sources.json','order':ORDER,'delivery_folder':str(SHARED),
        'approval':'Owner authorized all 13 complete remakes and rolling Shared delivery.',
        'review':'Deliver as new review editions. Original soundtracks and frame timelines retained.',
        'compute':{'ripper3':'Managed FLUX and LTX','ripper':'Scoped video handoff with automatic Piper restoration',
                   'mac':'Metal LTX','halo':'ROCm LTX','max':'Live Piper'},
        'pilot':str(PILOT/'RESUME.json')})
    for number in ORDER:
        item = catalog[number]
        original = originals[number]
        track = ROOT / f'{number:02d}'
        track.mkdir(exist_ok=True)
        for sub in ('guides','shots'):
            (track/sub).mkdir(exist_ok=True)
        old = old_stages.get(original, ROOT.parent/'fulu-come-back-to-me-20261118/video-v2')
        shots = read(old/'shots.json')
        source = Path(item['source']).resolve(strict=True)
        assert int(item['frames']) == shots[-1]['end_frame'] or number == 9
        frames = int(item['frames'])
        if frames != shots[-1]['end_frame']:
            assert frames > shots[-1]['end_frame']
            shots[-1]['end_frame'] = frames
        planned, guides = [], {}
        for index, prior in enumerate(shots):
            previous = read(prior['job'])
            story = read(previous['story_plan'])
            scene = prior['scene']
            sings = is_performer(story, original, prior) and not prior.get('montage', False)
            timing = (prior['start_frame'], prior['end_frame'])
            old_caption = (read(prior['reference_job']).get('caption','')
                           if prior.get('reference_job') and Path(prior['reference_job']).is_file() else '')
            refined = story['prompts'][0].split('\nDIALOGUE (',1)[0]
            refined = re.sub(r'(?i)9:16|vertical|portrait|tall frame','widescreen',refined)
            empty = scene in {'keys-bowl','empty-hall','empty-seat','console','road-home'}
            if 'Fu' in refined and scene == 'console': empty = False
            scene_key = 'rap-walk' if original == 1 and index < 5 else ('rap-close' if original == 1 else scene)
            if scene_key in guides:
                guide = guides[scene_key]
            else:
                group = group_for(scene,sings)
                ids = PHOTO_GROUPS[group]
                photo_list = [photos[k]['input'] for k in ids] if not empty else []
                asset = track/'guides'/f'{len(guides):02d}'
                asset.mkdir(exist_ok=True)
                output = asset/'guide.png'
                use_pilot = number == 7 and scene in ('carpet-close','podium')
                if use_pilot:
                    output = PILOT/('fu-stage-1.png' if scene=='carpet-close' else 'fu-stage-2.png')
                    guide = {'image':str(output),'job':str(PILOT/('flux-1.json' if scene=='carpet-close' else 'flux-2.json')),
                             'receipt':str(PILOT/('flux-1.receipt.json' if scene=='carpet-close' else 'flux-2.receipt.json')),
                             'scene':scene_key,'reused_pilot':True}
                else:
                    identity = ("The images are photographs of the same small female Chinese Crested. "
                      "Match Fu's dark eyes and nose, wispy pale crest, asymmetrical gray-white silky fringes, real canine muzzle and petite proportions. "
                      "Create an original scene using the photos solely for the dog's identity. " if not empty else
                      "An unoccupied environment, with no animal or person visible. ")
                    framing = ("Close or medium-close eye-level framing, with her entire face and jaw clearly visible, relaxed with the mouth closed before she begins. "
                               if sings else "Choose a natural cinematic angle that makes the action and environment readable. ")
                    setting = old_caption.split("Photorealistic continuous edge-to-edge composition, free of text and borders.",1)[-1].strip()
                    if not old_caption or setting == old_caption:
                        setting = refined
                    setting = re.sub(r'(?i)\b9:16\b|\bvertical\b|\bportrait\b','widescreen',setting)
                    if original == 1:
                        setting = "A real autumn park path with a warm canopy and fallen leaves, low eye-level camera. The one small dog faces the camera, alert and playful, full landscape scene."
                    caption = "A new cinematic photorealistic landscape scene in 16:9. " + identity + framing + setting + " Natural texture and light, stable coherent scene, free of titles, subtitles, and signage."
                    job = asset/'flux.json'
                    write(job,{'caption':caption,'images':photo_list,'width':1024,'height':576,'steps':16,
                               'seed':202612070000+number*100+len(guides),'output':str(output)})
                    guide = {'image':str(output),'job':str(job),'scene':scene_key,'reused_pilot':False,
                             'source_photo_ids':list(ids) if photo_list else []}
                guides[scene_key] = guide
            # Keep established cut points. Split long holds into balanced, fresh takes.
            start,end = timing
            limit = 209
            parts = max(1,(end-start+limit-1)//limit)
            edges = [start+round((end-start)*k/parts) for k in range(parts+1)]
            for offset, (a,b) in enumerate(zip(edges,edges[1:])):
                used = b-a
                native = ((used-1+7)//8)*8+1
                folder = track/'shots'/f'{len(planned):03d}'
                folder.mkdir(exist_ok=True)
                if sings:
                    action = ("Fu is the sole visible vocalist. Her natural canine jaw and lips articulate the supplied "
                              "isolated lead syllables, closing and resting between phrases. Keep the muzzle visible. "
                              "Small eye and ear reactions, steady head and natural body movements. No generated writing. ")
                else:
                    action = ("The singer stays offscreen in this scene. Visible animals and people keep relaxed closed mouths and act silently. "
                              "Subtle natural motion in the setting, no generated writing. ")
                txt = action + refined
                if number == 7 and scene in ('carpet-close','podium'):
                    txt = action + "New intimate awards-theater stage portrait matching the guide. Eyes and full muzzle face the camera, steady close framing, golden bokeh, velvet seating."
                if offset:
                    txt += " Make a deliberate fresh camera cut with the same staging, a slightly different eye-level composition and contained motion."
                write(folder/'story.json',{'script':'','dialogue':[],'prompts':[txt],
                    'active_singer':'Fu Lu' if sings else 'Offscreen',
                    'source_audio_interval':[a/24,b/24],'transition':'Independent planned cut'})
                strength = .75
                job=folder/'job.json'
                write(job,{'image':guide['image'],'story_plan':str(folder/'story.json'),
                    'audio':str(folder/'audio.wav'),'output_dir':str(folder/'render'),'width':1024,'height':576,
                    'num_frames':native,'chunk_frames':native,'carry_frames':0,
                    'seed':202612075000+number*1000+len(planned),
                    'identity_references':[{'image':guide['image'],'strength':strength}]})
                planned.append({'index':len(planned),'scene':scene,'start_frame':a,'end_frame':b,
                    'used_frames':used,'native_frames':native,'job':str(job),'sings':sings,'guide':guide,
                    'montage':bool(prior.get('montage'))})
        assert planned[0]['start_frame']==0 and planned[-1]['end_frame']==frames
        assert all(a['end_frame']==b['start_frame'] for a,b in zip(planned,planned[1:]))
        write(track/'shots.json',planned)
        write(track/'guides.json',list(guides.values()))
        title=item['title']
        if number==8: title='Just Like Tupac'
        target=SHARED/f'{number:02d} - {title.rstrip("?")} - Landscape Remake.mp4'
        write(track/'RESUME.json',{'title':title,'album_number':number,'source_video':str(source),
            'source_audio_hash':item['audio_packet_sha256'],'source_frames':frames,'fps':24,
            'shared_video':str(target),'stage':'New guides and fixed-audio jobs planned','owner_review':'pending'})
        print(number,title,len(planned),'shots',len(guides),'guides',flush=True)

def audio(number):
    import numpy as np
    import soundfile as sf
    import torch
    from demucs.apply import BagOfModels, apply_model
    from demucs.audio import convert_audio
    from demucs.hf import load_safetensors_model
    from huggingface_hub import hf_hub_download
    track = ROOT/f'{number:02d}'
    info=read(track/'RESUME.json')
    if (track/'audio.json').is_file(): return
    source=info['source_video']
    assert audio_hash(source)==info['source_audio_hash']
    mix=track/'soundtrack.wav'
    ff('-i',source,'-map','0:a:0','-ac','2','-ar','48000','-c:a','pcm_f32le',mix)
    samples, rate = sf.read(mix, dtype='float32', always_2d=True)
    assert rate==48000
    shots=read(track/'shots.json')
    vocal=None
    gain=1
    checkpoint_hash=None
    if any(s['sings'] for s in shots):
        # The original dry rap contains dialogue and a quiet bed. Preserve its voice
        # handoff with the same model and exact timestamps used on the other leads.
        torch.set_num_threads(6)
        checkpoint=Path(hf_hub_download('adefossez/HTDemucs','955717e8.safetensors',
            revision='cbc8a9b1a87023b7fd74e7b3412e6321c0eab003',local_files_only=True))
        checkpoint_hash=digest(checkpoint)
        assert checkpoint_hash=='d9fa14133cfcc034a6758923bb3a8ca9f8dfd0b582134643bbf83f72c17576dd'
        model=BagOfModels([load_safetensors_model(checkpoint)]).eval()
        wave=convert_audio(torch.from_numpy(samples.T.copy()),48000,model.samplerate,model.audio_channels)
        ref=wave.mean(0)
        scale=ref.std()
        assert scale>0
        with torch.inference_mode():
            stems=apply_model(model,((wave-ref.mean())/scale)[None],device='cpu',
                shifts=0,overlap=.25,progress=False)[0]*scale+ref.mean()
        vocal=convert_audio(stems[model.sources.index('vocals')],model.samplerate,48000,2).T.numpy()
        peak=float(np.max(np.abs(vocal)))
        assert np.isfinite(vocal).all() and peak>.01
        gain=min(10**(3/20),.88/peak)
        sf.write(track/'lead-vocal.wav',vocal*gain,48000,subtype='PCM_16')
    entries=[]
    for s in shots:
        job=read(s['job'])
        start=s['start_frame']*2000
        needed=s['native_frames']*2000
        if s['sings']:
            clip=vocal[start:start+needed]*gain
            if s['index']==0 and number==1:
                # Keep the natural spoken opening if stem separation dampens it.
                if np.sqrt(np.mean(clip[:min(48000,len(clip))]**2))<.008:
                    clip=samples[start:start+needed]
                    method='original mix'
                else: method='isolated vocal'
            else: method='isolated vocal'
        else:
            clip=np.zeros((needed,2),dtype=np.float32)
            method='silence for offscreen singing'
        if len(clip)<needed: clip=np.pad(clip,((0,needed-len(clip)),(0,0)))
        sf.write(job['audio'],clip,48000,subtype='PCM_16')
        entries.append({'index':s['index'],'audio':job['audio'],'sha256':digest(job['audio']),
                        'source_start_sample':start,'samples':needed,'method':method})
    write(track/'audio.json',{'soundtrack':str(mix),'source':source,'source_audio_hash':info['source_audio_hash'],
        'lead_gain':gain,'demucs_checkpoint_sha256':checkpoint_hash,'shots':entries})
    print(number,info['title'],'audio ready',flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('operation',choices=['plan','audio'])
    cli.add_argument('numbers',nargs='*',type=int)
    args=cli.parse_args()
    if args.operation=='plan': plan()
    else:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(audio,args.numbers or ORDER))
