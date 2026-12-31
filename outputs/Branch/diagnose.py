"""Secondary analyses. All resampling is by recording."""
from score import *
def interval(d,seed=6221):
    d=np.array(d)
    b=np.random.default_rng(seed).choice(d,(20000,len(d))).mean(1)
    return tuple(np.round([d.mean(),*np.percentile(b,[2.5,97.5])],4))
def report():
    acc=read('accuracy')
    models=[q['model'] for q in acc[1:]]
    tr={(r['model'],r['id'],r['arm']):r for r in read('trials') if r['complete']=='1'}
    assert len(tr)==len(models)*960
    qs=read('questions')
    clips=sorted(set(q['clip']for q in qs))
    assert len(clips)==48 and all(q['clip']==clips[j//2]for j,q in enumerate(qs))
    y=lambda m,k,a:int(tr[m,k,a]['correct'])
    for r in acc:
        for a in arms:
            assert int(r[a])==sum(y(m,q['id'],a) for m in models if r['model']in ['all',m] for q in qs)
    for r in read('paired'):
        d=[y(m,q['id'],r['test'])-y(m,q['id'],r['reference']) for q in qs for m in models if r['model']in ['all',m]]
        assert d.count(1)==int(r['wins'])and d.count(-1)==int(r['losses'])
    cohorts=[]
    for g,ms in [('all',models),('hosted',models[:6]),('open',[m for m in models if m in tags[6:]])]:
        if not ms:continue
        for a in arms:
            per=np.array([np.mean([y(m,c+i,a)for m in ms for i in 'xy'])for c in clips])
            if a=='initial':base=np.array([np.mean([y(m,c+i,'uniform')for m in ms for i in 'xy'])for c in clips])
            delta,lo,hi=interval((per-base)*100)
            cohorts.append(dict(panel=g,method=a,correct=round(per.sum()*len(ms)*2),n=len(ms)*96,accuracy=round(per.mean()*100,3),vs_uniform=delta,low=lo,high=hi))
    write('cohorts',cohorts)
    rows=[]
    for q in qs:
        k=q['id']
        ck=lambda m,a:y(m,k,a)
        d=[ck(m,'simulation')-ck(m,'uniform')for m in models]
        rows.append(dict(id=k,question=q['question'],area=q['area'],key=q['answer'],repairs=d.count(1),losses=d.count(-1),all_failed=sum(sum(ck(m,a)for a in arms)==0 for m in models),**{a:sum(ck(m,a)for m in models)for a in arms}))
    write('per_question',rows)
    offset=[]
    for a in ['simulation','uniform','novelty','shuffle','real','legacy']:
        picks=[]
        for c in clips:
            routes=load('records/'+c+'.json')['routes']
            picks.extend(i%16 for i in routes[a]['idx'] if i%16!=4)
        assert len(picks)==384
        offset.append(dict(method=a,**{'index_'+str(i):picks.count(i)for i in range(16)}))
    write('offsets',offset)
    dom=[r for r in read('domains') if r['source']=='t'];proxy=[r for r in read('edit_transfer')if r['source']=='t']
    xx=[]
    for i,c in enumerate(clips):
        assert i==int(dom[i]['id'])==int(proxy[i]['id'])
        rates={a:np.mean([y(m,c+j,a)for j in 'xy' for m in models])*100 for a in arms}
        xx.append(dict(clip=c,distance=float(dom[i]['distance']),change=float(dom[i]['step']),proxy_gain=100*(float(proxy[i]['simulation'])-float(proxy[i]['uniform'])),qa_gain=rates['simulation']-rates['uniform'],**rates))
    write('per_clip',xx)
    cor=[]
    for k in ['distance','change','proxy_gain']:
        x=np.array([r[k]for r in xx])
        for metric in ['qa_gain','uniform']:
            d=np.array([r[metric]for r in xx])
            ids=np.random.default_rng(792).integers(48,size=(20000,48))
            a=x[ids];b=d[ids]
            r=np.mean((a-a.mean(1,keepdims=True))*(b-b.mean(1,keepdims=True)),axis=1)/a.std(1)/b.std(1)
            lo,hi=np.nanpercentile(r,[2.5,97.5])
            cor.append(dict(feature=k,outcome=metric,r=round(np.corrcoef(x,d)[0,1],4),low=round(lo,4),high=round(hi,4)))
    write('correlations',cor)
    t=load('training.json')['test']
    out=[]
    for table in ['paired','edited']:
        data=list(t.values())if table=='paired' else proxy
        for ref in ['uniform','novelty','shuffle','legacy','real']:
            d=[100*(float(r['simulation'])-float(r[ref]))for r in data]
            avg,l,h=interval(d)
            out.append(dict(dataset=table,ref=ref,delta=avg,low=l,high=h,n=len(d)))
    write('proxy_effects',out)
    contrasts=[]
    for m in ['all']+models:
        for cond in ['reviewer','guided']:
            for same in [True,False]:
                base='uniform'if cond=='reviewer'else'simulation'
                items=[(tr[t,q['id'],cond],tr[t,q['id'],base])for q in qs for t in models if m in ('all',t)]
                subset=[(a,b)for a,b in items if (a['hashes']==b['hashes'])==same]
                ds=[int(a['correct'])-int(b['correct'])for a,b in subset]
                contrasts.append(dict(model=m,method=cond,base=base,same=same,n=len(ds),changed=sum(a['answer']!=b['answer']for a,b in subset),repairs=ds.count(1),losses=ds.count(-1)))
    write('fallbacks',contrasts)
    print('Checked',len(tr),'answers on',len(clips),'clips')
if __name__=='__main__':report()
