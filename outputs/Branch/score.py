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
        assert len(rows)==len(log)<=1056,m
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
        inventory.append(dict(model=m,name=titles[m],responses=len(log),answers=sum(r['arm']!='plan'for r in log),complete=int(len(rows)==1056),invalid_plans=sum(r['arm']=='plan'and not parse(r)for r in log),invalid_answers=sum(r['arm']!='plan'and not parse(r)for r in log),endpoint=' | '.join(sorted(set(r['model']for r in log))),last_error=events[-1]['reason'] if events and len(log)<1056 else ''))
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
    mask={r['id']:r for r in read('domains')if r['source']=='t'}
    median=np.median([float(q['distance'])for q in mask.values()])
    groups={};items=[];calls=[];tr=[];out={};rates=[]
    for k,q in qs.items():
        v=q['clip'];truth=ks[k]['answer'];a=ks[k]['original'];d=meta[v]
        assert truth=='ABC'[a['answer_id']] and ks[k]['source']==d['source']
        j=states[v]['judgments'][k[-1]]
        span=j['eval_span']
        hit=lambda frames:any(span[0]<=i<=span[1]for i in frames) if span else False
        covered=hit(idx[v]['initial']['frames'])
        dist=float(mask[str(int(v[1:]))]['distance'])
        groups[k]=['all',a['area'],a['reasoning'],'farther' if dist>median else'nearer','moving'if d['metadata']['is_camera_moving']else'static']
        if span:groups[k]+=['local','missing' if not covered else'visible']
        if j['plan_span']:groups[k].append('review_selected')
        if j['plan_span']and span and max(span[0],j['plan_span'][0])<=min(span[1],j['plan_span'][1]):groups[k].append('agree')
        if j['planner']==j['evaluator']=='unclear':groups[k].append('unclear')
        items.append(dict(id=k,clip=v,source=d['source'],question=q['stem'],answer=truth,area=a['area'],reasoning=a['reasoning'],distance=round(dist,6),groups=' '.join(groups[k]),**{b:str(c)for b,c in j.items()}))
    write('questions',items)
    for m,rows in logs.items():
        if m in models:out[m]={k:{}for k in qs}
        for (k,a),r in rows.items():
            ans=parse(r)or'?';q=qs[k];v=k[:-1];s=states[v];truth=ks[k]['answer']
            u=r.get('usage',r)
            calls.append(dict(model=m,id=k,arm=a,answer=ans,utc=r['utc'],seconds=r['seconds'],hashes=' '.join(r['hashes']),input_tokens=u.get('input_tokens',u.get('promptTokenCount',0)),output_tokens=u.get('output_tokens',u.get('candidatesTokenCount',0))))
            if a=='plan':continue
            code=route(rows,k,a);path=idx[v][code];fr=path['frames']
            assert r['hashes']==path['hashes']and len(fr)==len(set(fr))==(8 if a=='initial'else 16)
            sp=s['judgments'][k[-1]]['eval_span']
            n=sum(sp[0]<=i<=sp[1] for i in fr) if sp else ''
            ok=int(ans==truth)
            tr.append(dict(model=m,complete=int(m in models),id=k,clip=v,source=ks[k]['source'],arm=a,key=truth,answer=ans,correct=ok,route=code,eval_hits=n,frames=' '.join(map(str,fr)),times=' '.join(f'{t:.3f}'for t in path['seconds']),hashes=' '.join(r['hashes'])))
            if m in models:out[m][k][a]=dict(answer=ans,ok=ok,route=code,hits=n)
    write('calls',calls);write('trials',tr)
    if not models:return
    draws=np.random.default_rng(93281).integers(0,48,(20000,48))
    scores=[];diff=[];subgroups=[];issues=[];mistakes=[];paths=[]
    combos=[('simulation',b)for b in ['uniform','shuffle','novelty','legacy','real','initial']]+[('legacy','real'),('real','uniform'),('guided','simulation'),('guided','uniform'),('reviewer','uniform'),('timeline','uniform'),('uniform','initial')]
    for tag in ['all']+models:
        selected=models if tag=='all'else[tag]
        cases=[(m,k)for m in selected for k in qs]
        y={a:np.array([out[m][k][a]['ok']for m,k in cases])for a in arms}
        scores.append(dict(model=tag,total=len(cases),**{a:int(z.sum())for a,z in y.items()}))
        for a,b in combos:
            d=y[a]-y[b];per=d.reshape(len(selected),48,2).mean((0,2))
            lo,hi=np.percentile(100*per[draws].mean(1),[2.5,97.5])
            same=np.array([out[m][k][a]['route']==out[m][k][b]['route']or idx[k[:-1]][out[m][k][a]['route']]['hashes']==idx[k[:-1]][out[m][k][b]['route']]['hashes']for m,k in cases])
            diff.append(dict(model=tag,test=a,reference=b,total=len(d),wins=int((d>0).sum()),losses=int((d<0).sum()),delta=round(d.mean()*100,4),low=round(lo,4),high=round(hi,4),same_pixels=int(same.sum()),same_pixels_changed=int(np.sum(same&(d!=0)))))
        for g in sorted({j for x in groups.values()for j in x}):
            sub=[(m,k)for m,k in cases if g in groups[k]]
            if not sub:continue
            for a in arms:
                obs=[out[m][k][a]for m,k in sub]
                where=[r for r in obs if r['hits']!='']
                subgroups.append(dict(model=tag,group=g,method=a,n=len(obs),right=sum(r['ok']for r in obs),local=len(where),hits=sum(r['hits']>0 for r in where),correct_hits=sum(r['ok']for r in where if r['hits']),correct_misses=sum(r['ok']for r in where if not r['hits'])))
        for a in ['simulation','guided','reviewer','timeline']:
            sub=[(m,k)for m,k in cases if 'local'in groups[k]]
            hit=miss=unreachable=0
            for m,k in sub:
                if out[m][k][a]['ok']:continue
                if out[m][k][a]['hits']:hit+=1
                else:
                    st=states[k[:-1]];l,h=st['judgments'][k[-1]]['eval_span']
                    if any(l<=j<=h for j in st['frame']):miss+=1
                    else:unreachable+=1
            issues.append(dict(model=tag,method=a,local=len(sub),wrong_despite_hit=hit,wrong_missed=miss,wrong_outside_index=unreachable))
        uu=y['uniform'];ss=y['simulation'];rr=y['reviewer'];tt=y['timeline']
        rates.append(dict(model=tag,n=len(cases),all_visual_fail=int((sum(y[a]for a in arms if a!='timeline')==0).sum()),all_fail=int((sum(y.values())==0).sum()),timeline_only=int(((sum(y.values())==1)&(tt==1)).sum()),oracle_visual=int((sum(y[a]for a in arms if a not in ['timeline','initial'])>0).sum()),wrong_even_with_timeline=int(((uu==0)&(tt==0)).sum()),plan_valid=sum(parse(logs[m][k,'plan'])is not None for m,k in cases)))
    for m in models:
        for k in qs:
            r=out[m][k];matched=[a for a in arms if r[a]['ok']]
            plan=parse(logs[m][k,'plan']) or'?'
            paths.append(dict(model=m,id=k,segment=plan,selected=out[m][k]['guided']['route'],covered=out[m][k]['guided']['hits']))
            mistakes.append(dict(model=m,id=k,stem=qs[k]['stem'],area=ks[k]['original']['area'],gold=ks[k]['answer'],correct_methods=' '.join(matched),solved=len(matched),**{a:r[a]['answer']for a in arms}))
    for n,x in [('accuracy',scores),('paired',diff),('slices',subgroups),('misses',issues),('failure_types',rates),('examples',mistakes),('plans',paths)]:write(n,x)
    state=dict(questions=qs,keys={k:q['answer']for k,q in ks.items()},models={m:titles[m]for m in models},methods=dict(zip(arms,names)),out=out,routes=idx,scores=scores,annotations={k:s['judgments']for k,s in states.items()},actions=load('requests.json')['actions'])
    Path('data.js').write_text('const STUDY='+json.dumps(state,separators=(',',':'))+';',encoding='utf8')
    print(scores[0],diff[0],rates[0])
if __name__=='__main__':compute('--fast'not in sys.argv)
