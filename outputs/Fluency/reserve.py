"""Replace the excluded source in place before the first GPU operation. Keep the original audit trail."""
from panel import *
from fetch import take
import shutil,sys,cv2 as cv
def reserve():
    assert not Path('preflight.json').exists() and not Path('development.json').exists()
    last=load('selected.json');d=last['F112']
    assert d['source']=='video_10156'
    used={item['source']for item in last.values()}
    row=next(v for v in read('eligible.csv')if v['cell']==d['cell'] and v['source'] not in used)
    assert row['source']=='video_1684'
    row['pairs']=int(row['pairs']);row['bytes']=int(row['bytes'])
    rec=next(v for k,v in unpack()if k==row['source'])
    idx=load(prev/'directory.json')
    replacement=dict(**row,**rec,member=idx['videos/'+row['source']+'.mp4'])
    down=take(('candidate_1684',replacement))
    cap=cv.VideoCapture(str(work/'videos'/'candidate_1684.mp4'))
    assert int(cap.get(cv.CAP_PROP_FRAME_COUNT))==replacement['metadata']['num_frames']
    cap.release()
    write(work/'candidate.json',dict(replacement=replacement,digest=down['sha256']))
    print('Ready',row['source'],row['cell'],down['sha256'],flush=True)
def use():
    assert not Path('preflight.json').exists() and not Path('development.json').exists()
    review=load('duplicate_check.json')
    assert review['candidate']=='video_10156'
    x=load(work/'candidate.json')
    last=load('selected.json');d=last['F112']
    assert d['source']=='video_10156'
    old=work/'videos'/'F112.mp4';new=work/'videos'/'candidate_1684.mp4'
    assert sha(old.read_bytes())=='46ec73cd7c4f5958435b5404dffe6fa95cf5b9f5f42da707c896d244658eb0cf'
    assert sha(new.read_bytes())==x['digest']
    archive=work/'first_selection'
    archive.mkdir(exist_ok=True)
    for p in ['census.json','selected.json','assignment.json','inputs.json','test.json','overlap.csv','sources.csv','downloads.csv','fingerprints.json','events.csv','samples.json','screen.md','sheets/F112.jpg']:
        shutil.copy2(p,archive/Path(p).name)
    print('Initial panel archived',flush=True)
    shutil.copy2(old,work/'screened_video_10156.mp4')
    assert sha((work/'screened_video_10156.mp4').read_bytes())==sha(old.read_bytes())
    review=dict(id='F112',prior='E28 v23',excluded=d,first_screen=next(r for r in read('overlap.csv')if r['id']=='F112'),
            first_digests=load('census.json')['hashes'],replacement=x['replacement']['source'],new_digest=x['digest'],used_for_inference=False)
    write('screened_out.json',review)
    last['F112']=x['replacement']
    write('selected.json',last)
    met=load('census.json');met['hashes']['selected.json']=sha(Path('selected.json').read_bytes())
    met['expected_bytes']=sum(t['bytes']for t in last.values())
    met['screened_out']=['video_10156'];write('census.json',met)
    shutil.copy2(new,old)
    print('Excluded before generation',d['source'],'new in same cell',x['replacement']['source'])
if __name__=='__main__':
    if sys.argv[1:] == ['prepare']:reserve()
    elif sys.argv[1:] == ['apply']:use()
