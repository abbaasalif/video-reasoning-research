"""Offline verification and scoring. Run in the directory containing the logs."""
from direct import *
from score import save,parse
import math,csv
from native_video import verified_clip

def relaxed(s,k):
    # Supplemental only. No answer key used. Preserve any already parseable answer.
    y=parse(s,k)
    if y!='?' or k not in ['word','code']:return y
    last=s.strip().splitlines()[-1] if s.strip() else ''
    m=re.search(r'(?:\*\*([A-Z]{8})\*\*|^([A-Z](?:-[A-Z]){7}))[. ]*$',last)
    return (m.group(1) or m.group(2)).replace('-','') if m else '?'

def usage(model,arm,records):
    calls=[c for d in records for c in d['calls']]
    u=Counter()
    for c in calls:
        for k,v in c['usage'].items():
            if isinstance(v,int):u[k]+=v
    it=u['input_tokens']+u['promptTokenCount']
    ot=u['output_tokens']+u['candidatesTokenCount']+u['thoughtsTokenCount']
    if model=='claude-sonnet-4-6':
        assert not u['cache_read_input_tokens'] and not u['cache_creation_input_tokens']
    cache=u['cachedContentTokenCount']
    price={'claude-sonnet-4-6':3*it+15*ot,'gemini-3.5-flash-lite':.3*(it-cache)+.03*cache+2.5*ot}
    return dict(model=model,arm=arm,records=len(records),calls=len(calls),input_tokens=it,output_tokens=ot,cached_input=cache,
                estimated_usd=round(price[model]/1e6,7) if model in price else '',
                capped=sum(c['stop'] in ('MAX_TOKENS','max_tokens') for c in calls))

def analyze():
    ref={x['id']:x for x in items()}
    assert len(ref)==32
    for r in ref.values():
        fs=inputs(r,'video')
        im=inputs(r,'whole')[0]
        assert sha(im)==r['sha256'] and np.array_equal(fs,masks(im))
        assert all(sha(recover(p))==r['sha256'] for p in itertools.permutations(fs))
        if r['kind'] in ('split','count'):assert count(recover(fs))==r['answer']
    stats=[];pred=[];cost=[];pairs=[];tools=[]
    if Path('preflight.jsonl').exists():cost.append(usage('claude-sonnet-4-6','preflight_excluded',read(Path('preflight.jsonl'))))
    for path in sorted(Path('.').glob('*.jsonl')):
        if path.name=='preflight.jsonl' or path.name.endswith('.events.jsonl'):continue
        data=read(path)
        data+=read(Path('video',path.name))
        if not data:continue
        model=path.stem
        seen=set()
        d={}
        for x in sorted(data,key=lambda y:(y['id'],y['arm'])):
            i,a=x['id'],x['arm']
            assert (i,a) not in seen and model==x['model']
            seen.add((i,a))
            r=ref[i];k=r['kind'];gt=r['answer']
            calls=x['calls'];t=x['tool']
            src='video' if a=='native_video' else a
            if a=='native_video':
                clip,_=verified_clip(r)
                assert calls[0]['clip_sha256']==hashlib.sha256(clip).hexdigest() and calls[0]['fps']==2
                assert any(z['modality']=='VIDEO' for z in calls[0]['usage']['promptTokensDetails'])
            fs=[] if a in programs else inputs(r,'video' if src in toolset else src)
            assert calls[0]['prompt']==question(k,src) and [sha(f) for f in fs]==calls[0]['hashes']
            assert x['output']==calls[-1]['output']
            assert calls[0]['mode']==('auto' if a in ('auto','api_equal') else 'required' if a=='required' else 'none')
            assert len(calls)==1+int(t!='direct')
            if t!='direct':
                assert t in desc and a in toolset
                assert calls[-1]['mode']=='none'
                assert t==(calls[0]['functions'][0] if x['via']=='function' else norm(calls[0]['output']))
                if t in ('FUSE','GRID'):
                    assert calls[-1]['hashes']==[x['result']]==[sha(recover(fs) if t=='FUSE' else grid(fs))]
                else:
                    assert not calls[-1]['hashes'] and x['result'] in calls[-1]['prompt']
                    if t=='COMPONENTS':assert x['result']==count(recover(fs))
                    if t=='SUM':assert x['result']==','.join(map(str,np.sum([list(map(int,count(f).split(','))) for f in fs],axis=0)))
            if a in programs:
                if model in ('claude-sonnet-4-6','gemini-3.5-flash-lite'):
                    prefix='gemini_' if model.startswith('gemini') else ''
                    assert x['output'].strip().strip(chr(96)).removeprefix('python').strip()==Path('reviewed',prefix+a+'.py').read_text().strip()
                continue
            y=parse(x['output'],k);z=relaxed(x['output'],k)
            row=dict(model=model,id=i,arm=a,kind=k,answer=gt,prediction=y,correct=int(y==gt),strict=int(norm(x['output'])==gt),
                     invalid=int(y=='?'),relaxed_prediction=z,relaxed=int(z==gt),tool=t,via=x['via'],calls=len(calls),stop=calls[-1]['stop'])
            pred.append(row)
            d.setdefault(a,{})[i]=row
        cost.append(usage(model,'total_scored_and_code',data))
        for a in groups['all']+['native_video']:
            batch=[x for x in data if x['arm']==a]
            if not batch:continue
            cost.append(usage(model,a,batch))
            if a not in d:continue
            rows=list(d[a].values())
            def total(key):return sum(r[key] for r in rows)
            v=dict(model=model,arm=a,n=len(rows),hits=total('correct'),pct=round(total('correct')*100/len(rows),2),
                   strict=total('strict'),invalid=total('invalid'),relaxed=total('relaxed'))
            for kind in ['word','code','count','split']:
                s=[r for r in rows if r['kind']==kind]
                v[kind]=sum(r['correct'] for r in s)
                v[kind+'_n']=len(s)
            stats.append(v)
            if a in toolset:
                tools.append(dict(model=model,arm=a,n=len(rows),native=sum(r['via']=='function' for r in rows),
                                  text=sum(r['via']=='text' for r in rows),**{t:sum(r['tool']==t for r in rows) for t in ['direct',*desc]}))
        for b,a in [('video',q) for q in primary[1:]+controls+toolset+['native_video']]+[('text_equal','api_equal'),('optional','guided'),('auto','required'),('whole','opencv')]:
            if b not in d or a not in d:continue
            ids=d[b].keys()&d[a].keys()
            if not ids:continue
            for key in ('correct','relaxed'):
                c=Counter((d[b][i][key],d[a][i][key]) for i in ids)
                w,l=c[0,1],c[1,0];n=w+l
                p=min(1,2*sum(math.comb(n,k) for k in range(min(w,l)+1))/2**n)
                pairs.append(dict(model=model,metric=key,baseline=b,alternative=a,n=len(ids),both=c[1,1],gains=w,losses=l,neither=c[0,0],
                                  delta_pp=round(100*(w-l)/len(ids),3),mcnemar_two_sided=round(p,9)))
    for name,rows in [('predictions',pred),('summary',stats),('paired',pairs),('tools',tools),('usage',cost)]:
        if rows:save(name,rows)
    print('Verified',len(pred),'scored observations and 32 datasets.')
if __name__=='__main__':analyze()
