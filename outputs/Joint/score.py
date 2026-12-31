"""Paired analyses. All inference and training files are read-only inputs."""
import csv,collections,hashlib,math,json,numpy as np,zipfile
from pathlib import Path
def H(b):return hashlib.sha256(b).hexdigest()
def load(k):return json.loads(Path(k).read_bytes())
def lines(k):return [json.loads(x)for x in Path(k).read_bytes().splitlines()]
def dump(k,d):Path(k).write_text(json.dumps(d,indent=1),encoding='utf8')
def save(k,rows):
    with open(k+'.csv','w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
models=['original','joint','static']
def comparison(name,data,a,b):
    grouped=collections.defaultdict(list)
    for r in data:grouped[r['video']].append(int(r[b+'_ok'])-int(r[a+'_ok']))
    diffs=np.array([sum(v) for v in grouped.values()])
    nums=np.array([len(v)for v in grouped.values()])
    draw=np.random.default_rng(48613).integers(0,len(nums),(20000,len(nums)))
    low,high=np.percentile(100*diffs[draw].sum(1)/nums[draw].sum(1),[2.5,97.5])
    ways=collections.Counter({0:1})
    for n in diffs.tolist():
        if n:
            v=collections.Counter()
            for x,m in ways.items():v[x+n]+=m;v[x-n]+=m
            ways=v
    p=sum(m for x,m in ways.items()if abs(x)>=abs(diffs.sum()))/sum(ways.values())
    left=sum(int(r[a+'_ok']) for r in data);right=sum(int(r[b+'_ok'])for r in data)
    fixed=sum(bool(r[b+'_ok'])and not r[a+'_ok']for r in data)
    lost=sum(bool(r[a+'_ok'])and not r[b+'_ok']for r in data)
    return dict(scope=name,left=a,right=b,clips=len(nums),n=len(data),baseline=left,comparison=right,fixed=fixed,lost=lost,
                switched=sum(r[a]!=r[b]for r in data),delta_pp=round((right-left)*100/len(data),3),low=round(low,3),high=round(high,3),
                p=round(p,5),clip_delta_pp=round(float(np.mean(diffs/nums))*100,3),better_clips=int((diffs>0).sum()),worse_clips=int((diffs<0).sum()))
def stats():
    test=load('test.json');bank={r['video']:r for r in test};learn=load('learn.json')
    assert len(set(x['sha'] for x in learn))==196
    assert len({r['sha'] for r in test})==len(bank)==204
    assert not {r['sha'] for r in test}&(set(load('previous.json'))|{r['sha']for r in learn})
    assert not {r['h'] for r in test}&{r['h']for r in learn}
    for v,r in bank.items():
        assert len(set(r['frames']))==16 and sorted(r['frames'])==r['frames']
        if Path('images').exists():assert H(Path('images/'+v+'.jpg').read_bytes())==r['h']
    meta=load('hardware.json');assert meta['weights']==H(Path('joint.safetensors').read_bytes()) and meta['frozen']
    assert meta['steps']==len(lines('steps.jsonl'))==600
    d=lines('predictions.jsonl');keys=load('keys.json');screen=load('screen.json');q=load('questions.json')
    assert len(d)==len(q)==len(keys)==1526
    items=[]
    for r,t in zip(d,q):
        k=r['id'];v=r['video'];l=keys[k]
        assert all(r[a]==b for a,b in t.items()) and l['video']==v and r['h']==bank[v]['h'] and r['visual']==384
        assert r['question'] in r['prompt']
        stem,*choices=r['question'].splitlines()
        assert [x.strip()[2:].strip() for x in choices]==l['options']
        out=dict(id=k,video=v,screen=screen[v],task=l['dim'],kind=l['kind'],reversed=r['rev'],question=stem,answer=l['answer'])
        for c,text in zip('ABCD',l['options']):out[c]=text
        for c in 'ABCD':out.setdefault(c,'')
        for m in models:
            s=np.array(r[m+'_scores'])
            assert np.isfinite(s).all() and len(s)==r['n'] and r[m]=='ABCD'[int(s.argmax())]
            out[m]=r[m];out[m+'_ok']=r[m]==l['answer'];out[m+'_ties']=''.join(c for c,x in zip('ABCD',s)if x==s.max())
        items.append(out)
    save('answers',items)
    published=[r for r in items if r['kind']=='published'];rw=[r for r in items if r['kind']=='paired']
    assert len(published)==946 and len(rw)==580
    pairs=[]
    for a,b in zip(rw[::2],rw[1::2]):
        assert all(a[k]==b[k]for k in ['video','task','question','A','B']) and a['answer']!=b['answer'] and not a['reversed'] and b['reversed']
        z=dict(id=a['id'],reverse_id=b['id'],video=a['video'],task=a['task'],screen=a['screen'],answer=a['answer']+b['answer'])
        for m in models:
            z[m]=a[m]+b[m];z[m+'_ok']=z[m]==z['answer'];z[m+'_same']=a[m]==b[m]
        pairs.append(z)
    save('pairs',pairs)
    stats=[];descriptive=[]
    for lab in ['footage','all']:
        select=lambda rows:[r for r in rows if lab=='all'or r['screen']==lab]
        subset=select(published);paired=select(pairs)
        if lab=='footage':
            assert len(subset)==575 and len(paired)==80
            save('failures',[r for r in subset if not r['joint_ok']])
        slices=[('published',subset),('both directions',paired),('single direction',select(rw))]
        slices.extend((tag,[r for r in subset if r['task']==tag])for tag in sorted(set(x['task'] for x in subset)))
        for cat,rows in slices:
            for a,b in [('original','joint'),('static','joint'),('original','static')]:
                stats.append(comparison(lab+' '+cat,rows,a,b))
        for m in models:
            ties=[r for r in subset if len(r[m+'_ties'])>1]
            descriptive.append(dict(sample=lab,model=m,n=len(subset),correct=sum(r[m+'_ok']for r in subset),tied=len(ties),
                fractional=sum((r['answer']in r[m+'_ties'])/len(r[m+'_ties'])for r in subset),
                pairs=len(paired),both=sum(r[m+'_ok']for r in paired),same=sum(r[m+'_same']for r in paired),
                opposite=sum(not(r[m+'_ok']or r[m+'_same'])for r in paired)))
        print(lab,'all wrong',sum(not any(r[m+'_ok']for m in models)for r in subset),'same wrong',sum(not r['original_ok']and r['original']==r['joint']for r in subset))
    save('contrasts',stats);save('summary',descriptive)
    val=load('validation.json')
    assert len(val)==144
    effects=load('effects.json');assert set(effects)==set(bank)
    assert all(all(np.isfinite(v)and v>0 for v in r.values())for r in effects.values())
    diag={a:float(np.mean([r[a]for r in val]))for a in ['base','joint','alignment','swap_hits']}
    diag.update({a:float(np.median([r[a]for r in effects.values()]))for a in ['change','context','order']})
    for e,r in [('first',lines('steps.jsonl')[:50]),('last',lines('steps.jsonl')[-50:])]:diag[e]=float(np.mean([z['loss']for z in r]))
    dump('diagnostics.json',diag)
    print(diag)
    print(Path('summary.csv').read_text())
    print(*[r for r in Path('contrasts.csv').read_text().splitlines()if ('footage' in r and 'original,joint' in r)or 'published,'in r or 'both directions,'in r],sep='\n')
if __name__=='__main__':stats()
