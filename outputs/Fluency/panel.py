"""Freeze a disjoint panel from the Perception Test validation annotations. No predictions."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations
import sys,csv,json,hashlib,re,zipfile
base=Path(__file__).resolve().parent
work=base.parents[1]/'work'/'fluency'
prev=work.parent/'chronicle'
SEED=390630
DEV=16
TEST=160
N=TEST+DEV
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
    rows.extend(dict(study='E37',source=r['source'],sha256=r['sha256'])for r in read(base.parent/'Relations'/'sources.csv'))
    rows.extend(dict(study='E38',source=r['source'],sha256=r['sha256'])for r in read(base.parent/'Operators'/'sources.csv'))
    assert len(rows)==len({r['source']for r in rows})==len({r['sha256']for r in rows})==788
    return rows
def unpack():
    target=work.parent/'relations'/'all_valid.json'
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
    for a,b in permutations(g,2):
        u,v=g[a],g[b]
        if len(u)<=len(v):continue
        if len({e['label_id']for e in r['events']if e['label']in (a,b)})!=2:continue
        dif=(u[0][0]-v[0][0],u[-1][1]-v[-1][1],frames(u)-frames(v))
        if min(map(abs,dif))<6:continue
        cell='_'.join(t[int(z>0)] for z,t in zip(dif,[('early','late'),('first','last'),('short','long')]))
        yield cell,a,b
def census():
    assert not (base/'preflight.json').exists()
    work.mkdir(exist_ok=True,parents=True)
    rows=prior();old={r['source']for r in rows}
    cuts=load(prev/'cut_frame_mapping_valid.json');idx=load(prev/'directory.json')
    counts=Counter();candidates=defaultdict(list);cases={}
    for k,r in unpack():
        if k in old:counts['prior']+=1;continue
        if cuts[k]!=-1:counts['cut']+=1;continue
        pairs=list(configs(r))
        if not pairs:counts['no_pair']+=1;continue
        counts['eligible']+=1
        record=idx['videos/'+k+'.mp4']
        assert record[2]<=140000000
        seen=set()
        for kind,a,b in sorted(pairs,key=lambda t:key('pair',k,*t[1:])):
            if kind in seen:continue
            seen.add(kind)
            candidates[kind].append(dict(source=k,cell=kind,rank=key('rank',kind,k),pairs=len(pairs),bytes=record[2],a=a,b=b))
        cases[k]=r
    ordered=sorted(candidates,key=lambda x:(len(candidates[x]),x))
    for cell in ordered:candidates[cell].sort(key=lambda d:d['rank'])
    table('prior.csv',rows);table('eligible.csv',[r for cell in ordered for r in candidates[cell]])
    # Keep all six pairwise rank conflicts balanced despite the rare 3-way combinations.
    taken=Counter();out=[];used=set()
    for cell in ordered:
        start,end,length=cell.split('_')
        quota=36 if ((start=='early')==(end=='first'))==(length=='long') else 4
        for r in candidates[cell]:
            if taken[cell]==quota:break
            if r['source']in used:continue
            taken[cell]+=1;out.append(r);used.add(r['source'])
    assert len(out)==len(used)==TEST and len(taken)==8,taken
    out.sort(key=lambda r:key('sequence',r['source']))
    dev=[]
    for agree in (True,False):
        pool=[r for cell in ordered for r in candidates[cell] if (cell.startswith('early')==('first'in cell))==agree]
        for r in sorted(pool,key=lambda r:key('dev',r['source'],r['cell'])):
            if r['source']in used:continue
            dev.append(r);used.add(r['source'])
            if len(dev)%8==0:break
    assert len(dev)==DEV and len(used)==N
    dev.sort(key=lambda r:key('sequence',r['source']))
    selected={f'{prefix}{i:03d}':dict(**r,**cases[r['source']],member=idx['videos/'+r['source']+'.mp4'])for prefix,ls in [('D',dev),('F',out)]for i,r in enumerate(ls,1)}
    # This MP4 escaped the ID and file checks. All 676 frames were identical to
    # an E28 recording. Reproduce the documented next-ranked replacement.
    assert selected['F112']['source']=='video_10156'
    cell=selected['F112']['cell']
    r=next(r for r in candidates[cell]if r['source']not in used)
    assert r['source']=='video_1684'
    selected['F112']=dict(**r,**cases[r['source']],member=idx['videos/'+r['source']+'.mp4'])
    out=list(selected.values())
    write('selected.json',selected)
    counts_by_cell={c:len(candidates[c])for c in ordered}
    write('census.json',dict(seed=SEED,videos=VURL,annotations=AURL,cuts=CURL,credit='Perception Test, Google DeepMind',license='https://creativecommons.org/licenses/by/4.0/',counts=counts,candidates_by_cell=counts_by_cell,retained=taken,panel=N,expected_bytes=sum(i['bytes']for i in out),hashes={p.name:sha(p.read_bytes()) for p in (prev/'directory.json',prev/'cut_frame_mapping_valid.json',prev/'valid_annotations.zip',work.parent/'relations'/'all_valid.json',Path('prior.csv'),Path('selected.json'),Path('eligible.csv'))}))
    report=load('census.json');report['screened_out']=['video_10156'];write('census.json',report)
    print(counts,counts_by_cell,'retained',taken,'GB',round(sum(i['bytes']for i in out)/1e9,3),'moving cameras',sum(i['metadata']['is_camera_moving']for i in selected.values()))
if __name__=='__main__':census()
