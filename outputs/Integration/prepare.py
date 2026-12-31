import zipfile,sys,json,hashlib,tempfile,concurrent.futures,random,re,os
from pathlib import Path
from integrate import read_video,encode
def digest(b):return hashlib.sha256(b).hexdigest()
def records(path):return [json.loads(line) for line in path.read_text('utf-8-sig').splitlines() if line.strip()]
def write(path,rows):path.write_text(''.join(json.dumps(x)+'\n' for x in rows),encoding='utf8')
def code(path):
    a,b,c,d=re.search(r'strips-(\d+)_repeat-(\d+)_vert-(\w+?)_fps-(\d+)',path).groups()
    return {'64':'s64','256':'s256'}.get(a) or {'12':'r12','48':'r48'}.get(b) or ('horizontal' if c=='False' else 'fps'+d)
variants=['s256','s64','r12','r48','horizontal','fps2','fps8']
def select(root,cache):
    src=json.loads(Path('sources.json').read_text())
    for name,meta in src.items():
        h=hashlib.sha256()
        with (root/name).open('rb') as fp:
            for chunk in iter(lambda:fp.read(4194304),b''):h.update(chunk)
        assert h.hexdigest()==meta['sha'],name
    archive=root/'v2 ablation videos.zip'
    with zipfile.ZipFile(archive) as z:
        files={(code(p),Path(p).name):p for p in z.namelist() if p.endswith('.mp4') and not p.startswith('__')}
    common=set.intersection(*[{n for v,n in files if v==var} for var in variants])
    keys=set();truth=[];tasks=[];catalog=[]
    for group in ['temporal','spatial']:
        rows=records(root/f'next_qa_with_cannot_answer_{group}.jsonl')
        rows=[x for x in rows if x['filename'] in common]
        rows.sort(key=lambda x:digest(('integration-v1|'+x['filename']+'|'+str(x['question_id'])).encode()))
        n=0
        for row in rows:
            fn=row['filename']
            keep=n<25 and fn not in keys
            catalog.append(dict(group=group,filename=fn,qid=row['question_id'],selected=keep))
            if not keep:continue
            keys.add(fn);n+=1;i=group[0].upper()+str(n).zfill(2)
            assert row['answer'] in range(5) and row['options'].endswith('F. cannot answer')
            tasks.append(dict(id=i,question=row['question'],options=row['options']))
            truth.append(dict(id=i,group=group,filename=fn,qid=row['question_id'],kind=row['question_type'],answer='ABCDE'[row['answer']],legacy_native_correct=row['final_answer']))
        assert n==25
    assert len(keys)==50
    print('Files',len(files),'complete',len(common),'questions',len(catalog),'selected',len(truth),flush=True)
    write(Path('labels.jsonl'),truth);write(cache/'tasks.jsonl',tasks);write(Path('catalog.jsonl'),catalog)
    return archive,files,truth
def extract(job):
    archive,path,out,primary=job
    if (out/'trace.json').exists():return
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(dir=out) as tmp:
        data=z.read(path)
        file=Path(tmp)/'clip.mp4';file.write_bytes(data)
        pack,trace=read_video(file)
    trace.update(clip_sha256=digest(data),member=path,images={})
    for arm,arr in pack.items():
        if arm=='maxima' and not primary:continue
        hashes=[]
        for j,im in enumerate(arr):
            b=encode(im);hashes.append(digest(b));(out/f'{arm}{j}.jpg').write_bytes(b)
        trace['images'][arm]=hashes
    (out/'trace.json').write_text(json.dumps(trace))
if __name__=='__main__':
    root=Path(sys.argv[1]);cache=Path(sys.argv[2]);cache.mkdir(exist_ok=True,parents=True)
    archive,files,truth=select(root,cache)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for v in variants:
            jobs=[(archive,files[v,t['filename']],cache/v/t['id'],v=='s256') for t in truth]
            for j,_ in enumerate(pool.map(extract,jobs)):
                if j%10==9:print(v,j+1,flush=True)
