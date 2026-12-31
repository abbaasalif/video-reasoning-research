"""Exploratory global locator and stricter identity recovery. Operates on scores and original point seeds only."""
from real import *
import zipfile
def search(s,c):
    # 64 samples at 1,3,...127. Use a weak prior for the initial point.
    raw=np.array(s,dtype=float);raw=(raw-raw.mean())/max(raw.std(),1e-6)
    y=np.pad(raw,1,mode='edge')
    smooth=.2*y[:-2]+.6*y[1:-1]+.2*y[2:]
    prior=.35*np.exp(-.5*((np.arange(64)*2+1-c)/12)**2)
    peak=int((smooth+prior).argmax())
    lo=hi=peak
    threshold=max(.25,smooth[peak]-1.0)
    while lo>0 and peak-lo<6 and smooth[lo-1]>=threshold:lo-=1
    while hi<63 and hi-peak<6 and smooth[hi+1]>=threshold:hi+=1
    return 2*peak+1,[lo*2,hi*2+1]
def checked(z,scores,lookup):
    tracks={}
    for kind,seq in z['tracks'].items():
        tracks[kind]=[]
        for side in (-1,1):
            allow=True
            for p in sorted([x for x in seq if (x['i']-z['point'])*side>0],key=lambda x:abs(x['i']-z['point'])):
                if p['state']=='reentry':
                    allow=scores[lookup[z['group'],kind,p['i']]]>=.75
                if allow and p['box']:tracks[kind].append(p)
    return tracks
def create():
    v=json.loads(Path('similarities.json').read_text())
    scores={r['group']:r['scores'] for r in v['matches']}
    entries={(r['group'],r['kind'],r['frame']):r['id'] for r in records(Path('reentries.jsonl'))}
    prior=index('trajectory','group');basejobs={(r['id'],r['arm']):r for r in records(Path('real.jsonl'))}
    jobs=[];audit=[]
    for x in records(Path('selection.jsonl')):
        g=x['group'];z=prior[g];a=inputs(x['key']);r=x['relation']
        c,span=search(scores[g],z['point']) if g in scores else (0,[0,0])
        ix=select(span,r)
        if not ix:ix=window(c,r)
        if not ix:ix=x['views']
        ix=[ix[round(j*(len(ix)-1)/15)] for j in range(16)]
        tracked=checked(z,v['check'],entries)
        marked,vis=render(a,ix,tracked)
        first=basejobs[x['id'],'extent']
        prompt=re.sub(r'with \d+ distinct chronological',f'with {len(set(ix))} distinct chronological',first['prompt'])
        jobs.append(dict(first,arm='semantic',prompt=prompt,hashes=[first['hashes'][0],save(marked)]))
        audit.append(dict(id=x['id'],key=x['key'],group=g,center=c,span=span,views=ix,visible=vis))
    put('retrieval.jsonl',audit);put('extra.jsonl',jobs)
    with zipfile.ZipFile('../Search-answer.zip','w') as z:
        z.write('extra.jsonl','requests.jsonl')
        for h in {j['hashes'][1] for j in jobs}:z.write('cache/'+h+'.jpg')
if __name__=='__main__':create()
