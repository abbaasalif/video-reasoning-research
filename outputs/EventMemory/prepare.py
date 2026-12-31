from integrate import *
from trial import records
import json,re,sys,zipfile,hashlib,tempfile,concurrent.futures as cf
def put(f,rows):Path(f).write_text(''.join(json.dumps(x)+'\n' for x in rows),encoding='utf8')
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(path,h):
    a=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(2**22),b''):a.update(b)
    assert a.hexdigest()==h,path
    print('Verified',path.name,flush=True)
def board(frames):
    tiles=[]
    for j,im in enumerate(frames):
        tile=np.zeros((144,224,3),np.uint8)
        h,w=im.shape[:2];k=min(224/w,126/h);h,w=round(h*k),round(w*k)
        x=(224-w)//2;y=18+(126-h)//2
        tile[y:y+h,x:x+w]=cv.resize(im,(w,h),interpolation=cv.INTER_AREA)
        cv.putText(tile,f'{j+1:02d}',(5,14),cv.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv.LINE_AA)
        tiles.append(tile)
    return np.vstack([np.hstack(tiles[j:j+4]) for j in range(0,16,4)])
def process(job):
    archive,member,key,cache=job
    p=cache/key;p.mkdir(exist_ok=True)
    if (p/'trace.json').exists():return
    with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory(dir=p) as tmp:
        buf=z.read(member);v=Path(tmp)/'source.mp4';v.write_bytes(buf)
        pack,trace=read_video(v,16)
    assert len(pack['local'])==16
    trace.update(key=key,member=member,sha=sha(buf),seconds=[round(a['frame']/trace['fps'],3) for a in trace['anchors']])
    for a in ['local','raw']:
        b=encode(board(pack[a]));(p/(a+'.jpg')).write_bytes(b);trace[a]=sha(b)
    (p/'trace.json').write_text(json.dumps(trace))
def build(src,cache):
    cache.mkdir(exist_ok=True,parents=True)
    meta=json.loads(Path('sources.json').read_text())
    files=[src/k for k in meta]
    for f in files:verify(f,meta[f.name]['sha'])
    tasks=[];keys=[];jobs={}
    for kind,archive,rows in [('M',files[3],records(files[4])),('N',files[2],records(files[0])+records(files[1]))]:
        with zipfile.ZipFile(archive) as z:
            ns=[p for p in z.namelist() if p.endswith('.mp4') and not p.startswith('__') and (kind=='M' or 'strips-256_' in p)]
        for x in rows:
            vid=str(x['video_id'])
            matched=[p for p in ns if (p.endswith(vid+'.mp4') if kind=='M' else Path(p).name==x['filename'])]
            if not matched:continue
            assert len(matched)==1
            key=kind+str(sorted(ns).index(matched[0])+1).zfill(3)
            jobs[key]=(archive,matched[0],key,cache)
            q=x['question'].strip();i=key+'-'+str(x['question_id'])
            a='ABCDE'[x['answer']] if kind=='N' else x['answer']
            opts=x['options'] if kind=='N' else '\n'.join(x['options'])
            assert a in ('ABCDE' if kind=='N' else 'ABCD')
            relation=next(iter(re.findall(r'\b(before|after)\b',q.lower())),'')
            event=bool(relation) and not (kind=='M' and x['question_id']=='022-1')
            tasks.append(dict(id=i,key=key,question=q,options=opts))
            keys.append(dict(id=i,key=key,source='NExT-QA' if kind=='N' else 'Video-MME',video=vid,kind=x.get('question_type',x.get('task_type')),relation=relation if event else '',target=a))
    assert len(tasks)==len({x['id'] for x in tasks})==219
    put('tasks.jsonl',tasks);put('labels.jsonl',keys)
    priority={x['key'] for x in keys if x['relation']}
    ordered=sorted(jobs,key=lambda k:(k not in priority,k[0]=='M',k))
    print(len(ordered),len(priority),flush=True)
    with cf.ThreadPoolExecutor(4) as pool:
        for i,_ in enumerate(pool.map(process,[jobs[k] for k in ordered])):
            if i%10==9:print('ready',i+1,flush=True)
    put('trace.jsonl',[json.loads((cache/k/'trace.json').read_text()) for k in sorted(jobs)])
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
