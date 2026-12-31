"""Recreate matched metrics from saved records. Run after the held-out predictions close."""
import hashlib,collections,csv,json,numpy as np
from pathlib import Path
from itertools import product
def load(f):return json.loads(Path(f).read_bytes())
def lines(f):return [json.loads(l)for l in Path(f).read_bytes().splitlines()]
def H(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def save(f,d):
    with open(f+'.csv','w',encoding='utf-8',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=list(d[0]));w.writeheader();w.writerows(d)
def freq(s):return dict(sorted(collections.Counter(s).items()))
arms=['uniform','simulation','adapter']
models=['original','tuned']
def compare(ids,base,new,name,subset):
    def correct(k,g):return ans[k]==results[k,g[0]][g[1]]
    rows=np.array([[correct(k,base),correct(k,new)]for k in ids],int)
    a,b=rows.T
    d=b-a
    groups=np.array([k[:-1]for k in ids])
    u=np.unique(groups)
    sampled=np.random.default_rng(175490).integers(len(u),size=(20000,len(u)))
    sums=np.array([d[groups==v].sum() for v in u])
    counts=np.array([(groups==v).sum()for v in u])
    boot=sums[sampled].sum(1)/counts[sampled].sum(1)
    lo,hi=np.percentile(boot*100,[2.5,97.5])
    return dict(subset=subset,contrast=name,clips=len(u),n=len(ids),left=int(a.sum()),right=int(b.sum()),fixed=int((d==1).sum()),lost=int((d==-1).sum()),switched=sum(results[k,base[0]][base[1]]!=results[k,new[0]][new[1]] for k in ids),change_pp=round(d.mean()*100,2),lo=round(lo,2),hi=round(hi,2))
def validate():
    meta=load('hardware.json')
    assert meta['weights']==H('visual.safetensors')
    assert meta['revision']=='89644892e4d85e24eaac8bacfd4f463576704203'
    train=load('ssl.json');split=load('split.json');validation=lines('validation.jsonl')
    assert len({x['source'] for x in split})==len({x['sha'] for x in split})==196
    assert not {x['source']for x in split}&{x['source']for x in labels.values()}
    hashes={k:load('records/'+k+'.json')['sha']for k in labels}
    assert len(set(hashes.values()))==len(hashes)==64
    assert not {x['sha']for x in split}&set(hashes.values())
    assert set(hashes.values()).isdisjoint(load('boundary.json')['earlier'].values())
    assert set(load('boundary.json')['seen']).isdisjoint({x['source']for x in labels.values()})
    if Path('videos').exists():
        for k,h in hashes.items():assert H('videos/'+k+'.mp4')==h
    assert meta['train']*meta['epochs']==sum(x['n']for x in lines('steps.jsonl'))==2*sum(r['split']=='train' for r in train)
    assert len(validation)==meta['validation']
    for r,t in zip(validation,[t for t in train if t['split']=='validation']):
        assert all(r[k]==v for k,v in t.items())
    assert len(results)==len(preds)==len(ans)*3
    for k in ans:
        for a in arms:
            r=results[k,a]
            assert all(r[f]==v for f,v in req[k,a].items())
            assert r['hashes']==routes[k[:-1]][a]['hashes']
            assert r['visual']>0 and all(H('cache/'+h+'.jpg')==h for h in r['hashes'])
            for m in models:
                assert np.isfinite(r[m+'_logits']).all()
                assert 'ABC'[int(np.argmax(r[m+'_logits']))]==r[m]
        assert len({results[k,a]['prompt']for a in arms})==1
        assert len({results[k,a]['visual']for a in arms})==1
    for k in events:
        if k.endswith('b'):
            ka=k[:-1]+'a';assert ans[k]!=ans[ka] and events[k]['options']==events[ka]['options']
            assert all(results[k,a]['hashes']==results[ka,a]['hashes']for a in arms)
    proxy=[]
    assert all(set(x)=={'frames','source','hash','split','task'} for x in train)
    for r in validation:
        f=r['frames']
        when={'near':f[2],'gap':(f[1]+f[2])/2,'direction':2*f[2]-f[1]}[r['task']]
        assert f[3+r['target']]==min(f[3:],key=lambda t:abs(t-when))
        for j,m in enumerate(models):assert r[m]==int(np.argmax(r['scores'+str(j)]))
    for kind in ['all','gap','near','direction']:
        v=[r for r in validation if r['task']==kind or kind=='all']
        a=np.array([r['target']==r['original'] for r in v]);b=np.array([r['target']==r['tuned'] for r in v])
        groups=np.array([r['source']for r in v]);u=np.unique(groups)
        delta=np.array([b[groups==g].sum()-a[groups==g].sum()for g in u])
        counts=np.array([(groups==g).sum()for g in u])
        draws=np.random.default_rng(537).integers(len(u),size=(20000,len(u)))
        low,high=np.percentile(100*delta[draws].sum(1)/counts[draws].sum(1),[2.5,97.5])
        proxy.append(dict(kind=kind,n=len(v),original=int(a.sum()),tuned=int(b.sum()),fixed=int((b&~a).sum()),lost=int((a&~b).sum()),lo=round(low,2),hi=round(high,2),alignment=round(np.mean([r['alignment']for r in v]),5)))
    save('proxy',proxy)
    print('verified',len(results),'matched inputs',proxy)
if __name__=='__main__':
    keys=load('keys.json');labels=load('labels.json');events=load('events.json')
    routes={v:load('records/'+v+'.json')['routes']for v in labels}
    ans={k:v['answer']for k,v in {**keys,**events}.items()}
    preds=lines('predictions.jsonl')
    results={(r['id'],r['arm']):r for r in preds}
    req={(r['id'],r['arm']):r for r in load('requests.json')}
    validate()
    slices={'published':list(keys)}
    slices['paired events']=list(events)
    for d in ['before','after']:slices['paired '+d]=[k for k,r in events.items()if r['direction']==d]
    for tag in sorted({t for r in keys.values()for t in r['original']['tag']}):
        subset=[k for k,r in keys.items()if tag in r['original']['tag']]
        if len(subset)>=5:slices['tag '+tag]=subset
    stats=[]
    for lab,ids in slices.items():
        for a in arms:stats.append(compare(ids,(a,'original'),(a,'tuned'),a,lab))
    for m in models:
        for a in ['simulation','adapter']:
            stats.append(compare(list(keys),('uniform',m),(a,m),m+' uniform to '+a,'published'))
    stats.append(compare(list(keys),('uniform','original'),('adapter','tuned'),'original uniform to tuned adapter','published'))
    ablated=lines('components.jsonl')
    assert len(ablated)==len(keys)==128
    for row in ablated:
        z=results[row['id'],'adapter']
        for k in ['prompt','hashes','ntokens','visual']:assert z[k]==row[k]
        for feature in ['vision','projection']:
            z[feature]=row[feature]
            assert z[feature]=='ABC'[int(np.argmax(row[feature+'_logits']))]
    for m in ['vision','projection']:
        stats.append(compare(list(keys),('adapter','original'),('adapter',m),m+' only','published'))
    wrong=lines('other_video.jsonl');assert len(wrong)==128
    for row in wrong:
        k=row['id'];assert row['foil']!=k[:-1] and row['hashes']==routes[row['foil']]['adapter']['hashes']
        assert row['prompt']==results[k,'adapter']['prompt'] and row['visual']==results[k,'adapter']['visual']
        results[k,'foil']=row
    for m in models:stats.append(compare(list(keys),('foil',m),('adapter',m),m+' unrelated to correct video','published'))
    save('comparisons',stats)
    pairs=[];bias=[]
    for a,m in product(arms,models):
        p=[(results[k,a][m],results[k[:-1]+'a',a][m],ans[k],ans[k[:-1]+'a'])for k in events if k.endswith('b')]
        pairs.append(dict(selector=a,reader=m,n=len(p),both=sum(b==x and c==y for b,c,x,y in p),same=sum(b==c for b,c,x,y in p),neither=sum(b!=x and c!=y for b,c,x,y in p)))
        bias.append(dict(selector=a,reader=m,truth=freq(ans[k]for k in keys),chosen=freq(results[k,a][m]for k in keys)))
    controls=lines('timelines.jsonl')
    assert len(controls)==len(events)
    assert all(r['visual']==0 and r['prompt']==c['prompt'] for r,c in zip(controls,load('controls.json')))
    assert all(r['original_logits']==r['tuned_logits'] for r in controls)
    for r in controls:results[r['id'],'timeline']=r
    for m in models:
        p=[(results[k,'timeline'][m],results[k[:-1]+'a','timeline'][m],ans[k],ans[k[:-1]+'a'])for k in events if k.endswith('b')]
        pairs.append(dict(selector='timeline',reader=m,n=len(p),both=sum(b==x and c==y for b,c,x,y in p),same=sum(b==c for b,c,x,y in p),neither=sum(b!=x and c!=y for b,c,x,y in p)))
    save('pairs',pairs);save('choices',bias)
    items=[]
    for k,y in ans.items():
        r=keys[k]['original'] if k in keys else events[k]
        outputs={a+'_'+m:results[k,a][m]for a,m in product(arms,models)}
        rec=dict(id=k,source=labels[k[:-1]]['source'],group='published' if k in keys else 'action pair',question=r['question'] if k in keys else r['stem'],**dict(zip('ABC',r['options'])),answer=y,**outputs,vision_only=results[k,"adapter"].get("vision",""),projection_only=results[k,"adapter"].get("projection",""),wrong_all=int(y not in outputs.values()),same_wrong=int(len(set(outputs.values()))==1 and y not in outputs.values()),tags=' / '.join(r.get('tag',[])))
        items.append(rec)
    save('items',items);save('failures',[x for x in items if x['adapter_tuned']!=x['answer']])
    print('all six wrong',sum(x['wrong_all']for x in items[:128]),'same wrong',sum(x['same_wrong']for x in items[:128]))
    print(*stats[:3],sep='\n')
    print(*pairs,sep='\n')
