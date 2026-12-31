from frames import *
from collections import Counter
def build():
    qs=load('all.json')
    ids=sorted({r['video_id']for r in qs if r['video_id'].isdigit()})
    hist=set(load('../Vision/boundary.json')['earlier'].values())
    hist.update(x['sha256']for x in __import__('csv').DictReader(open('../Vision/sources.csv')))
    hist.update(x['sha']for x in load('../Vision/split.json'))
    dump('previous.json',sorted(hist))
    print('sources',len(ids),'past',len(hist))
    out=Path('images');out.mkdir(exist_ok=True)
    rows=[];keys={};prompts=[];seen=set();excluded=[]
    def parse(r):
        stem,*opts=r['question'].splitlines()
        assert all(o.strip()[:2]==c+'.'for o,c in zip(opts,'ABCD'))and 2<=len(opts)<=4
        return stem,[o.strip()[2:].strip() for o in opts],r['answer'][0]
    with zipfile.ZipFile(base/'tempcompass_videos.zip')as src,zipfile.ZipFile(base/'exam.zip','w')as z:
        for i,v in enumerate(ids):
            path=base/('test'+v+'.mp4')
            path.write_bytes(src.read('videos/'+v+'.mp4'))
            c=cv.VideoCapture(str(path));n=int(c.get(7));fps=c.get(5);c.release()
            if n<16:excluded.append(v);continue
            if (out/(v+'.jpg')).is_file():
                b=(out/(v+'.jpg')).read_bytes()
                row=dict(n=n,fps=fps,frames=np.rint(np.linspace(0,n-1,16)).astype(int).tolist(),h=H(b),sha=H(path.read_bytes()))
            else:row,b=read(path,16)
            assert row['sha']not in hist|seen
            seen.add(row['sha'])
            rows.append(dict(**row,video=v))
            (out/(v+'.jpg')).write_bytes(b)
            z.writestr(row['h']+'.jpg',b)
            if i%20==0:print(i,flush=True)
    def add(kind,v,q,dim,y,opts,rev=False,src=None):
        k='q%04d'%len(keys)
        keys[k]=dict(video=v,dim=dim,kind=kind,answer=y,options=opts,source=src)
        prompts.append(dict(id=k,video=v,question=q,rev=rev,n=len(opts)))
    import random
    for j,r in enumerate(qs):
        if r['video_id'] not in ids or r['video_id']in excluded:continue
        v=r['video_id'];stem,opts,y=parse(r)
        add('published',v,r['question'],r['dim'],y,opts,src=j)
    used=set()
    for j,r in enumerate(qs):
        v=r['video_id']
        if v not in ids or v in excluded:continue
        stem,opts,y=parse(r)
        for l,t in enumerate(qs):
            if t['video_id']!=v+'_reverse' or t['dim']!=r['dim']:continue
            stem2,opts2,y2=parse(t)
            if stem2!=stem or (v,stem)in used:continue
            a=opts[ord(y)-65];b=opts2[ord(y2)-65]
            if a.casefold()==b.casefold():continue
            choices=[a,b];random.Random(8943+j).shuffle(choices)
            q=stem+'\nA. '+choices[0]+'\nB. '+choices[1]
            used.add((v,stem))
            for rev,truth in [(False,a),(True,b)]:add('paired',v,q,r['dim'],'AB'[choices.index(truth)],choices,rev,[j,l])
            break
    dump('test.json',rows);dump('questions.json',prompts);dump('keys.json',keys);dump('excluded.json',excluded)
    with zipfile.ZipFile(base/'exam.zip','a')as z:
        for f in ['test.json','questions.json']:z.write(f)
    print('clips',len(rows),'excluded',excluded,'tasks',Counter((r['kind'],r['dim']) for r in keys.values()))
if __name__=='__main__':build()
