"""Insert silence at aligned whole-word cuts; never stretch or resample speech."""
from pathlib import Path
import json,hashlib,wave
import numpy as np
ROOT=Path(__file__).resolve().parent

def main():
    """Preserve one complete ACE performance and add only word/sentence pauses."""
    alignments=[json.loads((ROOT/f'original-{part}-alignment.json').read_text()) for part in ['intro','outro']]
    source=Path(alignments[0]['source']);assert all(a['source']==str(source) for a in alignments)
    with wave.open(str(source),'rb') as w:
        assert w.getsampwidth()==2 and w.getnchannels()==2
        sr=w.getframerate();original=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).copy()
    mono=original.astype(np.float32).mean(axis=1)/32768
    cuts=[]
    for part,a in zip(['intro','outro'],alignments):
        for i,b in enumerate(a['word_boundaries']):
            lo=round(b['left_char']['end']*sr);hi=round(b['right_char']['start']*sr)
            width=round(.004*sr);step=round(.001*sr)
            candidates=range(lo,max(lo+1,hi),step)
            cut=min(candidates,key=lambda n:float(np.mean(mono[max(0,n-width):n+width]**2)))
            db=20*np.log10(np.sqrt(np.mean(mono[cut-width:cut+width]**2))+1e-12)
            # When words are coarticulated there is no truly quiet valley;
            # use the explicit CTC space label rather than a character-edge
            # minimum that can sit inside the preceding vowel/nasal.
            selection='quiet_valley'
            if db>-35:
                cut=round((b['start']+b['end'])/2*sr);selection='ctc_space_center'
            if part=='intro' and i==12:
                cut=round(5.208333333333333*sr);selection='owner_confirmed_question_boundary'
            if part=='outro' and i==3:
                cut=round(124.95*sr);selection='ctc_space_before_things_initial_fricative'
            if part=='outro' and i==5:
                cut=round(125.28*sr);selection='after_final_fricative_before_around_vowel'
            db=20*np.log10(np.sqrt(np.mean(mono[cut-width:cut+width]**2))+1e-12)
            gap=.22
            if part=='intro' and i==6:gap=1.50
            if part=='intro' and i==12:gap=1.80
            if part=='outro' and i in (1,7):gap=1.90
            cuts.append({'part':part,'after_word':b['after_word'],'source_sample':cut,'source_s':cut/sr,'search_bounds':[lo/sr,hi/sr],'boundary_rms_dbfs':float(db),'boundary_selection':selection,'silence_samples':round(gap*sr),'silence_s':gap})
    assert all(a['source_sample']<b['source_sample'] for a,b in zip(cuts,cuts[1:]))
    pieces=[];cursor=0;position=0;fades=[]
    for c in cuts:
        cut=c['source_sample'];piece=original[cursor:cut].copy()
        # Only two milliseconds of amplitude smoothing at the cut; no samples
        # are dropped, duplicated, stretched or pitch-shifted.
        n=round(.002*sr)
        if cursor:
            piece[:n]=np.rint(piece[:n].astype(np.float64)*np.linspace(0,1,n)[:,None]).astype('<i2');fades.append([cursor,cursor+n])
        piece[-n:]=np.rint(piece[-n:].astype(np.float64)*np.linspace(1,0,n)[:,None]).astype('<i2');fades.append([cut-n,cut])
        pieces.append(piece);position+=len(piece);c['output_pause_start_s']=position/sr
        pieces.append(np.zeros((c['silence_samples'],2),dtype='<i2'));position+=c['silence_samples'];c['output_pause_end_s']=position/sr;cursor=cut
    tail=original[cursor:].copy();tail[:n]=np.rint(tail[:n].astype(np.float64)*np.linspace(0,1,n)[:,None]).astype('<i2');fades.append([cursor,cursor+n]);pieces.append(tail)
    output=np.concatenate(pieces);assert len(output)==len(original)+sum(c['silence_samples'] for c in cuts)
    song_start,song_end=round(6.68*sr),round(122.32*sr);shift=sum(c['silence_samples'] for c in cuts if c['source_sample']<song_start)
    assert all(not(song_start<=x<song_end) for pair in fades for x in pair)
    assert np.array_equal(output[song_start+shift:song_end+shift],original[song_start:song_end]),'Song altered'
    # Removing inserted silence recovers every original sample position; only
    # the recorded two-millisecond edge gains may differ.
    restored=np.concatenate([p for i,p in enumerate(pieces) if i%2==0]);mask=np.ones(len(original),dtype=bool)
    for a,b in fades:mask[a:b]=False
    assert np.array_equal(restored[mask],original[mask]),'Speech changed outside de-click edges'
    out=ROOT/'counting-clean-pauses.wav'
    with wave.open(str(out),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(output.astype('<i2').tobytes())
    manifest={'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'original_duration_s':len(original)/sr,'duration_s':len(output)/sr,'sample_rate':sr,'speech_speed':1,'pitch_change':0,'time_stretching':False,'dropped_or_duplicated_source_samples':0,'edge_smoothing_ms':2,'normal_word_silence_s':.22,'cuts':cuts,'song_pcm_identical_verified':True,'speech_pcm_identical_except_recorded_2ms_cut_edge_gains_verified':True,'owner_approved':False,'video_authorized':False}
    (ROOT/'pause-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    qa=ROOT/'clean-pause-review';qa.mkdir(exist_ok=True);(qa/'audio-receipt.json').write_text(json.dumps({'status':'completed','details':{'audios':[{'path':str(out)}]},'operation':'silence_insertion_only'},indent=2)+'\n');print(out);print('duration',len(output)/sr)
    for c in cuts:print(c['part'],c['after_word'],round(c['source_s'],3),round(c['boundary_rms_dbfs'],1),c['silence_s'])

if __name__=='__main__':main()
