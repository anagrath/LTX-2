"""Rebuild one ACE performance's spoken cadence; preserve its entire song PCM."""
from pathlib import Path
import hashlib, json, re, subprocess, wave
import numpy as np
ROOT=Path(__file__).resolve().parent
SR=48000
GAP=.065

def tokens(text):
    """Normalize spoken words without feeding expected text to recognition."""
    return re.findall(r'[a-z]+',text.lower())

def boundary(audio, time):
    """Snap an internal word boundary to nearby low energy, retaining all samples."""
    c=round(time*SR);span=round(.025*SR);width=round(.005*SR)
    lo=max(width,c-span);hi=min(len(audio)-width,c+span)
    candidates=range(lo,hi,round(.002*SR))
    return min(candidates,key=lambda i:float(np.mean(audio[i-width:i+width]**2)))

def process_sentence(audio, words, start, end):
    """Stretch a complete utterance, preserving natural articulation, pitch and formants."""
    lo=round(start*SR);hi=round(end*SR)
    joined=audio[lo:hi].copy()
    active=words[-1]['end']-words[0]['start']
    tempo=min(1.0,active/(len(words)*60/100))
    raw=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0','-af',f'rubberband=tempo={tempo:.9f}:pitch=1:formant=preserved:pitchq=quality:channels=together','-f','f32le','pipe:1'],input=joined.astype('<f4').tobytes())
    out=np.frombuffer(raw,dtype='<f4').reshape(-1,2).copy()
    peak=float(np.abs(out).max());gain=min(1.,.89125/max(peak,1e-9));out*=gain
    return out,{'text':' '.join(w['word'].strip() for w in words),'source_bounds':[start,end],'words':words,'tempo':tempo,'pitch':1,'formants':'preserved','word_spacing':'Natural articulation preserved and slowed as a whole utterance; no cuts within words','output_duration_s':len(out)/SR,'gain':gain}

def main():
    """Build the paced candidate and a complete source/output timing manifest."""
    f=ROOT/'source-review';receipt=json.loads((f/'audio-receipt.json').read_text());source=Path(receipt['details']['audios'][0]['path'])
    audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-f','f32le','-ar',str(SR),'-ac','2','pipe:1']),dtype='<f4').reshape(-1,2).copy()
    result=json.loads((f/'mac-whisper-large.json').read_text())['result'];words=[w for s in result['segments'] for w in s['words']]
    script=json.loads((f/'script.json').read_text());intro=tokens(script['intro']);outro=tokens(script['closing'])
    assert [(tokens(w['word']) or [''])[0] for w in words[:len(intro)]]==intro,'Source intro mismatch'
    pos=next(i for i in range(len(words)-len(outro)+1) if [(tokens(w['word']) or [''])[0] for w in words[i:i+len(outro)]]==outro and words[i]['start']>100)
    groups=[words[:7],words[7:13],words[13:18],words[pos:pos+2],words[pos+2:pos+8],words[pos+8:pos+12]]
    # Correct ASR boundary drift against source-energy gaps. In particular 1.96s
    # is inside the two-syllable first 'numbers', not a sentence boundary.
    groups[0][-1]['end']=2.38
    groups[1][0]['start']=2.74;groups[1][-1]['end']=5.14
    groups[2][0]['start']=5.26;groups[2][-1]['end']=6.64
    groups[3][-1]['end']=124.08
    groups[4][0]['start']=124.12;groups[4][-1]['end']=125.88
    groups[5][0]['start']=125.94;groups[5][-1]['end']=127.20
    intro_end=6.68;outro_start=122.32
    bounds=[(0,2.60),(2.60,5.208333333333333),(5.208333333333333,intro_end),(outro_start,124.10),(124.10,125.94),(125.94,127.45)]
    pieces=[];records=[];cursor=0
    def append(data,record):
        nonlocal cursor
        record.update(output_bounds=[cursor/SR,(cursor+len(data))/SR]);pieces.append(data);records.append(record);cursor+=len(data)
    for i,(group,(start,end)) in enumerate(zip(groups,bounds)):
        data,record=process_sentence(audio,group,start,end);record.update(kind='spoken_sentence');append(data,record)
        if i in (0,1,3,4):append(np.zeros((SR*2,2),dtype=np.float32),{'kind':'sentence_pause','duration_s':2})
        if i==2:
            song=audio[round(intro_end*SR):round(outro_start*SR)].copy();append(song,{'kind':'unchanged_song','source_bounds':[intro_end,outro_start],'tempo':1,'pcm_sha256':hashlib.sha256(song.tobytes()).hexdigest()})
    append(audio[round(bounds[-1][1]*SR):].copy(),{'kind':'original_musical_ending','source_bounds':[bounds[-1][1],len(audio)/SR],'tempo':1})
    out=np.concatenate(pieces);pcm=np.clip(np.rint(out*32768),-32768,32767).astype('<i2');target=ROOT/'counting-paced.wav'
    with wave.open(str(target),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
    manifest={'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'operation':'Single ACE source performance; pitch/formant-preserving whole-utterance narration pace and sentence pauses, with natural articulation retained. Entire song retained without tempo change. No word replacement or separately generated speech.','output':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'duration_s':len(out)/SR,'sample_rate':SR,'channels':2,'peak':float(np.abs(out).max()),'segments':records,'owner_approved':False,'video_authorized':False}
    for rec in records:
        if rec['kind']=='unchanged_song':
            a,b=map(lambda t:round(t*SR),rec['output_bounds']);x,y=map(lambda t:round(t*SR),rec['source_bounds']);original_pcm=np.rint(audio[x:y]*32768).astype('<i2');assert np.array_equal(pcm[a:b],original_pcm),'Song PCM changed'
            rec['song_pcm_identical_verified']=True
    (ROOT/'timing-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    qa=ROOT/'paced-review';qa.mkdir(exist_ok=True);(qa/'audio-receipt.json').write_text(json.dumps({'status':'completed','details':{'audios':[{'path':str(target)}]},'operation':'editorial_cadence_reconstruction'},indent=2)+'\n');(qa/'script.json').write_text((f/'script.json').read_text());print(target,len(out)/SR)

if __name__=='__main__':main()
