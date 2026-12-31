"""Freeze a disjoint panel from the Perception Test validation annotations. No predictions."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations
import sys,csv,json,hashlib,re,zipfile
base=Path(__file__).resolve().parent
work=base.parents[1]/'work'/'relations'
prev=work.parent/'chronicle'
SEED=370613
N=144
VURL='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip'
AURL='https://storage.googleapis.com/dm-perception-test/zip_data/valid_annotations.zip'
CURL='https://storage.googleapis.com/dm-perception-test/misc/cut_frame_mapping_valid.json'
OLD='Chronicle Pulse Inquiry Resolve-complete/Resolve Branch Tempo Reader Vision'.split()
def sha(b):return hashlib.sha256(b).hexdigest()
def key(*items):return sha('|'.join(map(str,(SEED,*items))).encode())
def load(p):return json.loads(Path(p).read_bytes())
def write(p,d):Path(p).write_bytes((json.dumps(d,ensure_ascii=False,indent=1)+'\n').encode())
def table(p,rows):
    with Path(p).open('w',encoding='utf8',newline='')as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');out.writeheader();out.writerows(rows)
def read(p):
    with Path(p).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def prior():
    rows=[dict(study='E'+str(i),source=r['source'],sha256=r['sha256'])for i,folder in enumerate(OLD,25)for r in read(base.parent/folder/'sources.csv')]
    assert len(rows)==len({r['source']for r in rows})==len({r['sha256']for r in rows})==388
    return rows
def unpack():
    target=work/'all_valid.json'
    if not target.exists():target.write_bytes(zipfile.ZipFile(prev/'valid_annotations.zip').read('all_valid.json'))
    b=target.read_bytes()
    assert sha(b)=='05445b4a14a0d893017ffa2bf8ba530eb8874f27c6031ea45642818878a861e9'
    dec=json.JSONDecoder()
    matches=list(re.finditer(rb'"(video_[0-9]+)": \{"metadata": ',b))
    assert len(matches)==5900
    for i,m in enumerate(matches):
        text=b[m.end():matches[i+1].start()if i+1<len(matches)else len(b)]
        d=dec.raw_decode(text[:1600].decode(errors='replace'))[0]
        assert d['video_id']==m[1].decode()
        acts=dec.raw_decode(text.split(b'"action_localisation": ',1)[1][:400000].decode(errors='replace'))[0]
        yield d['video_id'],dict(metadata=d,events=acts)
def valid(v,n):
    return 1<=len(v)<=5 and all(0<=a and a+5<=b<n for a,b in v) and all(u[1]+2<v[0]for u,v in zip(v,v[1:]))
def frames(v):return sum(b-a+1 for a,b in v)
def configs(r):
    groups=defaultdict(list)
    for e in r['events']:groups[e['label']].append(e['frame_ids'])
    g={k:sorted(v)for k,v in groups.items()if valid(sorted(v),r['metadata']['num_frames'])}
    solo=[k for k,v in g.items()if len(v)==1]
    for a in g:
        if len(g[a])<2:continue
        for b,c in permutations(solo,2):
            u,v,w=g[a],g[b],g[c]
            if not(u[-1][1]+6<v[0][0] or v[-1][1]+6<u[0][0]):continue
            if abs(frames(u)-frames(v))<6:continue
            if len({frames(t)for t in (u,v,w)})!=3:continue
            if any(len({t[p][j]for t in (u,v,w)})!=3 for p,j in ((0,0),(-1,1))):continue
            if len({e['label_id']for e in r['events']if e['label']in (a,b,c)})!=3:continue
            kind=('longer'if frames(u)>frames(v)else'shorter')+'_'+('earlier'if u[0][0]<v[0][0]else'later')
            yield kind,(a,b,c)
def census():
    assert not (base/'preflight.json').exists()
    work.mkdir(exist_ok=True,parents=True)
    rows=prior();old={r['source']for r in rows}
    cuts=load(prev/'cut_frame_mapping_valid.json');idx=load(prev/'directory.json')
    counts=Counter();candidates=[];cases={}
    for k,r in unpack():
        if k in old:counts['prior']+=1;continue
        if cuts[k]!=-1:counts['cut']+=1;continue
        triplets=list(configs(r))
        if not triplets:counts['no_triple']+=1;continue
        kind,abc=min(triplets,key=lambda t:key('triplet',k,*t[1]))
        counts[kind]+=1
        record=idx['videos/'+k+'.mp4']
        if record[2]>90000000:raise ValueError('unexpected archive member')
        candidates.append(dict(source=k,cell=kind,rank=key('rank',k),triples=len(triplets),bytes=record[2],a=abc[0],b=abc[1],c=abc[2]))
        cases[k]=r
    candidates.sort(key=lambda d:d['rank'])
    print('Eligible',len(candidates),counts,flush=True)
    table('prior.csv',rows);table('eligible.csv',candidates)
    taken=Counter();out=[]
    for r in candidates:
        if taken[r['cell']]>=N//4:continue
        taken[r['cell']]+=1
        out.append(r)
    assert len(out)==N and len(taken)==4
    out.sort(key=lambda r:key('sequence',r['source']))
    selected={f'R{i:03d}':dict(**r,**cases[r['source']],member=idx['videos/'+r['source']+'.mp4'])for i,r in enumerate(out,1)}
    write('selected.json',selected)
    write('census.json',dict(seed=SEED,videos=VURL,annotations=AURL,cuts=CURL,credit='Perception Test, Google DeepMind',license='https://creativecommons.org/licenses/by/4.0/',counts=counts,retained=taken,panel=N,expected_bytes=sum(i['bytes']for i in out),hashes={p.name:sha(p.read_bytes()) for p in (prev/'directory.json',prev/'cut_frame_mapping_valid.json',prev/'valid_annotations.zip',work/'all_valid.json',Path('prior.csv'),Path('selected.json'),Path('eligible.csv'))}))
    print('Taken',taken,'GB',round(sum(i['bytes']for i in out)/1e9,3),'moving cameras',sum(i['metadata']['is_camera_moving']for i in selected.values()))
    print('example',[(i['a'],i['b'],i['c']) for i in out[:2]])
if __name__=='__main__':census()
