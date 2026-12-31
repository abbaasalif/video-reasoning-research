"""Reconstruct a denser source timeline independently of questions and predictions."""
from prepare import *
def dense(job):
    path,id,fn,cache=job
    out=cache/'dense'/id;out.mkdir(exist_ok=True,parents=True)
    if (out/'trace.json').exists():return
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory(dir=out) as tmp:
        clip=Path(tmp)/'c.mp4';buf=z.read(fn);clip.write_bytes(buf)
        pack,trace=read_video(clip,32)
    trace.update(clip_sha256=digest(buf),member=fn,images={'local':[]})
    for j,im in enumerate(pack['local']):
        b=encode(im);trace['images']['local'].append(digest(b))
        (out/f'local{j}.jpg').write_bytes(b)
    (out/'trace.json').write_text(json.dumps(trace))
if __name__=='__main__':
    cache=Path(sys.argv[2])
    jobs=[(Path(sys.argv[1])/'v2 ablation videos.zip',id,json.loads((cache/'s256'/id/'trace.json').read_text())['member'],cache) for id in [t['id'] for t in records(cache/'tasks.jsonl')]]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for j,_ in enumerate(pool.map(dense,jobs)):
            if j%10==9:print(j+1,flush=True)
