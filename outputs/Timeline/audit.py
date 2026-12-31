"""Independent checks on the actual compressed sheets, prompt integrity and temporal inversions."""
from build import *
def check():
    ep=records(Path('timeline.jsonl'))
    assert len({x['sha256'] for x in ep})==64
    for f,b in zip(ep[::2],ep[1::2]):
        assert f['events']==[[19-t,c] for t,c in reversed(b['events'])]
        assert f['flashes']==[19-t for t in reversed(b['flashes'])]
    for x in ep:
        p=Path('cache',x['sheet']+'.jpg')
        img=cv.imread(str(p));hits=[];fl=[]
        assert img.shape==(672,820,3)
        for t in range(20):
            u,v=t%5*164+2,t//5*168+21
            im=img[v:v+144,u:u+160].astype(float)
            if (im[1:20,4:23].min(2)>222).sum()>210:fl.append(t)
            gx=np.median(np.where((im[22:].min(2)>155)&(im[22:].max(2)<225))[1])
            for c,bgr in zip('RGBY',[(40,40,245),(60,220,35),(250,90,35),(25,220,250)]):
                iy,ix=np.where(np.linalg.norm(im-bgr,axis=2)<50)
                assert len(ix)>155
                if abs(np.median(ix)-gx)<=2:hits.append([t,c])
        assert hits==x['events'] and fl==x['flashes'],(x['key'],hits,fl)
    jobs=records(Path('requests.jsonl'))+records(Path('lookup.jsonl'))
    lookup={(r['id'],r['arm']):r for r in jobs}
    assert len(lookup)==len(jobs)==1054
    for r in jobs:
        assert bool(r['hashes'])==(r['arm']=='image')
        for h in r['hashes']:assert hashlib.sha256(Path('cache',h+'.jpg').read_bytes()).hexdigest()==h
    lab=records(Path('labels.jsonl'))
    for z in lab:
        k=z['id']
        im,o,s=[lookup[k,arm]['prompt'] for arm in ('image','ordered','shuffled')]
        assert im.split(z['question'])[1]==o.split(z['question'])[1]==s.split(z['question'])[1]
        e1,e2=[[line for line in txt.splitlines() if re.match(r'\d\d \|',line)] for txt in (o,s)]
        assert sorted(e1)==sorted(e2) and e1!=e2
        if z['source']=='controlled':
            assert len(e1)==13 and e1==sorted(e1,key=lambda line:line[:2])
            text=lookup[k,'lookup']['prompt']
            assert text==o.replace(z['question'],f"Which color made the crossing at time {z['time']:02d}?")
            assert f"{z['time']:02d} | {colors[z['color']]} crossing" in e1
            assert f"{z['target']}. {colors[z['color']]}" in o
    print('Verified JPEG events and flashes, time reversal, input pairing, answer mappings and hashes.')
if __name__=='__main__':check()

