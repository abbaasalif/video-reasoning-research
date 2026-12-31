"""Replay and validate logs, including interrupted runs. Complete-reader paired statistics."""
from stage import *
from collections import Counter
import numpy as np,csv
titles=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
def write(name,rows):
    with Path(name+'.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(name):
    with Path(name+'.csv').open('r',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def verify(full=True):
    lock=load('inference.json');data=load('requests.json')
    if full:
        for p,h in lock['files'].items():assert digest(p)==h,p
        check(data)
    logs={};inventory=[]
    for m in tags:
        log=records(Path('runs',m+'.jsonl'));rows={(r['id'],r['arm']):r for r in log}
        assert len(rows)==len(log)<=1024,m
        found=0
        for phase in (1,2):
            jobs=list(generate(data,rows,phase));done=0
            for r in jobs:
                k=r['id'],r['arm']
                if k not in rows:continue
                assert all(rows[k][a]==b for a,b in r.items()),(m,k)
                assert rows[k]['utc']>=lock['utc']
                found+=1;done+=1
            if done<len(jobs):break
        assert found==len(rows)
        events=[r for r in records(Path('events',m+'.jsonl'))if r['utc']>=lock['utc']]
        inventory.append(dict(model=m,name=titles[m],responses=len(log),answers=sum(r['arm']!='plan'for r in log),complete=int(len(rows)==1024),invalid_plans=sum(r['arm']=='plan'and not parse(r)for r in log),invalid_answers=sum(r['arm']!='plan'and not parse(r)for r in log),endpoint=' | '.join(sorted(set(r['model']for r in log))),last_error=events[-1]['reason'] if events and len(log)<1024 else ''))
        logs[m]=rows
    return inventory,logs
def compute(full=True):
    inv,logs=verify(full);write('inventory',inv)
    models=[r['model']for r in inv if r['complete']]
    ks=load('keys.json');qs=load('questions.json');meta=load('labels.json')
    states={v:load('records/'+v+'.json')for v in meta}
    source=[];idx={}
    for v,d in meta.items():
        s=states[v]
        source.append(dict(clip=v,source=d['source'],frames=s['n'],seconds=round(s['seconds'][-1],3),moving_camera=int(d['metadata']['is_camera_moving']),sha256=s['sha'],credit='Google DeepMind / Perception Test',license='https://creativecommons.org/licenses/by/4.0/',url='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip',changes='Renamed videos and selected, resized, timestamped images. Original choices in original order.'))
        idx[v]=s['routes']
    write('sources',source)
    events=load('intervals.json')
    calls=[];tr=[];plans=[];items=[];out={};groups={}
    for k,q in qs.items():
        v=k[:-1];key=ks[k];a=key['original']
        assert key['source']==meta[v]['source'] and 'ABC'[a['answer_id']]==key['answer']
        groups[k]=[meta[v]['stratum'],a['area'],a['reasoning'],'moving camera'if meta[v]['metadata']['is_camera_moving']else'static camera']+['tag '+x for x in a['tag']]
        items.append(dict(id=k,source=key['source'],key=key['answer'],question=q['stem'],stratum=meta[v]['stratum'],area=a['area'],reasoning=a['reasoning'],tags=' | '.join(a['tag'])))
    write('items',items)
    for m,rows in logs.items():
        if m in models:out[m]={k:{}for k in qs}
        for (k,a),r in rows.items():
            ans=parse(r)or'?';v=k[:-1];truth=ks[k]['answer']
            u=r.get('usage',r)
            calls.append(dict(model=m,id=k,arm=a,answer=ans,utc=r['utc'],seconds=r['seconds'],hashes=' '.join(r['hashes']),input_tokens=u.get('input_tokens',u.get('promptTokenCount',0)),output_tokens=u.get('output_tokens',u.get('candidatesTokenCount',0))))
            if a=='plan':
                plans.append(dict(model=m,id=k,segment=ans));continue
            code=route(rows,k,a);path=idx[v][code];fr=path['frames']
            assert r['hashes']==path['hashes'] and len(fr)==len(set(fr))==16
            spans=[e['frame_ids'] for e in events[v]]
            short=[(l,h)for l,h in spans if (h-l+1)/states[v]['fps']<=1.]
            hit=lambda spans:sum(any(l<=i<=h for i in fr)for l,h in spans)
            ok=int(ans==truth)
            tr.append(dict(model=m,complete=int(m in models),id=k,clip=v,source=ks[k]['source'],arm=a,key=truth,answer=ans,correct=ok,route=code,actions=len(spans),hits=hit(spans),short=len(short),short_hits=hit(short),frames=' '.join(map(str,fr)),times=' '.join(f'{t:.3f}'for t in path['seconds']),hashes=' '.join(r['hashes'])))
            if m in models:out[m][k][a]=dict(answer=ans,ok=ok,route=code)
    write('calls',calls);write('plans',plans);write('trials',tr)
    if not models:return
    keys=list(qs)
    assert all(keys[2*i:2*i+2]==['v%02dx'%i,'v%02dy'%i]for i in range(64))
    assert all(meta['v%02d'%i]['stratum']==('random'if i<32 else'temporal')for i in range(64))
    rng=np.random.default_rng(471001)
    draws=np.concatenate([rng.integers(0,32,(20000,32)),rng.integers(32,64,(20000,32))],axis=1)
    scores=[];diff=[];slices=[];fail=[];details=[];coverage=[]
    combos=[('adapter',a)for a in ['simulation','uniform','raw','permuted']]+[('adaptguide',a)for a in ['guided','adapter','uniform']]+[('guided','simulation'),('simulation','uniform'),('raw','uniform'),('permuted','uniform')]
    for tag in ['all','hosted','open']+models:
        selected=[m for m in models if tag=='all' or tag==m or tag==('hosted' if m in tags[:6] else 'open')]
        if not selected:continue
        cases=[(m,k)for m in selected for k in qs]
        y={a:np.array([out[m][k][a]['ok']for m,k in cases]) for a in arms}
        scores.append(dict(model=tag,total=len(cases),**{a:int(z.sum())for a,z in y.items()}))
        for a,b in combos:
            d=y[a]-y[b];per=d.reshape(len(selected),64,2).mean((0,2))
            same=np.array([idx[k[:-1]][out[m][k][a]['route']]['hashes']==idx[k[:-1]][out[m][k][b]['route']]['hashes']for m,k in cases])
            for name,l,h in [('all',0,64),('random',0,32),('temporal',32,64)]:
                use=np.tile(np.repeat((np.arange(64)>=l)&(np.arange(64)<h),2),len(selected))
                z=d[use];sub=same[use];lo,hi=np.percentile(100*per[draws[:,l:h]].mean(1),[2.5,97.5])
                diff.append(dict(model=tag,stratum=name,test=a,reference=b,n=len(z),wins=int((z>0).sum()),losses=int((z<0).sum()),delta=round(z.mean()*100,4),low=round(lo,4),high=round(hi,4),same_pixels=int(sub.sum()),same_pixels_changed=int(np.sum(sub&(z!=0)))))
        for g in sorted(set(t for group in groups.values()for t in group)):
            mask=np.array([g in groups[k]for m,k in cases])
            slices.append(dict(model=tag,group=g,n=int(mask.sum()),**{a:int(z[mask].sum())for a,z in y.items()}))
        for a in arms:
            subset=[r for r in tr if r['model']in selected and r['arm']==a]
            coverage.append(dict(model=tag,method=a,**{k:sum(r[k]for r in subset)for k in ['actions','hits','short','short_hits']}))
        votes=[{out[m][k][a]['answer'] for a in arms}for m,k in cases]
        fail.append(dict(model=tag,n=len(cases),all_wrong=int((sum(y.values())==0).sum()),same_wrong=sum(len(v)==1 and ks[k]['answer']not in v for v,(m,k)in zip(votes,cases)),always_correct=int((sum(y.values())==len(arms)).sum()),rescued_only_by_adapter=int(((sum(y.values())==1)&(y['adapter']==1)).sum()),both_wrong=int(((y['simulation']==0)&(y['adapter']==0)).sum())))
    for k,q in qs.items():
        y={a:sum(out[m][k][a]['ok']for m in models)for a in arms}
        d=[out[m][k]['adapter']['ok']-out[m][k]['simulation']['ok']for m in models]
        details.append(dict(id=k,stem=q['stem'],key=ks[k]['answer'],fixes=d.count(1),losses=d.count(-1),never_correct=sum(not any(out[m][k][a]['ok']for a in arms)for m in models),**y))
    for n,x in [('accuracy',scores),('paired',diff),('slices',slices),('failures',fail),('per_question',details),('coverage',coverage)]:write(n,x)
    state=dict(questions=qs,keys={k:q['answer']for k,q in ks.items()},models={m:titles[m]for m in models},methods=dict(zip(arms,names)),out=out,routes=idx,scores=scores,info={r['id']:r for r in items},events=events,plans={m:{k:parse(logs[m][k,'plan'])or'?'for k in qs}for m in models})
    Path('data.js').write_text('const STUDY='+json.dumps(state,separators=(',',':'))+';',encoding='utf8')
    print(scores[0],diff[0],fail[0])
if __name__=='__main__':compute('--fast'not in sys.argv)
