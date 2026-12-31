"""Score from scratch. Invoke in this folder with python audit.py."""
from protocol import *
import csv,math
from collections import Counter,defaultdict
def save(name,rows):
    if not rows:return
    with open(name+'.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def tokens(tag,calls):
    inp=out=cache=0
    for c in calls:
        u=c.get('usage',{})
        inp+=u.get('input_tokens',u.get('promptTokenCount',c.get('input_tokens',0)))+u.get('cache_read_input_tokens',0)
        out+=u.get('output_tokens',u.get('candidatesTokenCount',c.get('output_tokens',0)))+u.get('thoughtsTokenCount',0)
        cache+=u.get('input_tokens_details',{}).get('cached_tokens',u.get('cachedContentTokenCount',u.get('cache_read_input_tokens',0)))
    rate={'gpt':(.75,.075,4.5),'gemini':(.30,.03,2.50),'claude':(3,.30,15)}.get(tag)
    cost=round(((inp-cache)*rate[0]+cache*rate[1]+out*rate[2])/1e6,6) if rate else ''
    return dict(requests=len(calls),input_tokens=inp,cached=cache,output_tokens=out,estimated_USD=cost)
def relaxed(s,k):
    v=parse(s,k)
    if v!='?':return v
    patterns={'motion':r'\b(?:RED|BLUE)\b','code':r'\b[A-Z]{8}\b','count':r'(?<!\d)\d+\s*,\s*\d+(?!\d)'}
    values=set(re.sub(r'\s+','',v.upper()) for v in re.findall(patterns[k],s if k=='code' else s.upper()))
    return next(iter(values)) if len(values)==1 else '?'
def partial_static(pred):
    """Descriptive follow-up after masked exact-match accuracy hit the floor."""
    groups=defaultdict(list)
    for row in pred:
        if row['kind']=='motion':continue
        for n,c in [('all','all'),(row['frames'],row['copies'])]:
            groups[row['model'],row['arm'],n,c].append(row)
    for (m,a,n,c),rows in groups.items():
        codes=[x for x in rows if x['kind']=='code']
        counts=[x for x in rows if x['kind']=='count']
        def valid(rs):return [x for x in rs if x['prediction']!='?']
        same=sum(u==v for x in valid(codes) for u,v in zip(x['prediction'],x['answer']))
        errors=[int(u)-int(v) for x in valid(counts) for u,v in zip(x['prediction'].split(','),x['answer'].split(','))]
        yield dict(model=m,arm=a,length=n,copies=c,codes=len(codes),parseable_codes=len(valid(codes)),
                   letters_in_place=same,letters_total=8*len(codes),count_cases=len(counts),
                   parseable_counts=len(valid(counts)),count_mae=round(sum(map(abs,errors))/len(errors),3) if errors else '',
                   count_mean_signed_error=round(sum(errors)/len(errors),3) if errors else '')
def audit():
    refs={x['id']:x for x in items()}
    data={i:frames(r) for i,r in refs.items()}
    assert len(data)==48
    for i,r in refs.items():
        f=data[i]
        assert sha((root/i/'clip.avi').read_bytes())==r['clip_sha']
        if r['kind']!='motion':
            assert sha(fuse(f))==r['source']
            assert np.all(np.sum(np.any(f,axis=3),axis=0)==r['copies'])
            if r['kind']=='count':assert count(fuse(f))==r['answer']
        else:
            assert crossing(f)=='First center-line crossing frame (1-based) RED %d, BLUE %d.'%tuple(r['crossings'])
            if not r['reverse']:
                i2=r['scene']+'-1'
                assert r['hashes']==refs[i2]['hashes'][::-1] and refs[i2]['answer']!=r['answer']
    pred=[];summ=[];decisions=[];pairs=[];contrasts=[];usage=[];timing=[];probes=[];factors=[];fail=[];route=[]
    for file in sorted(Path('runs').glob('*.jsonl')):
        tag=file.stem;by=defaultdict(dict);calls=[]
        for x in sorted(read(file),key=lambda d:(d['id'],d['arm'])):
            i=x['id'];a=x['arm'];r=refs[i];k=r['kind'];t=x['tool'];cc=x['calls']
            assert i not in by[a]
            fs=data[i];q,im=first(r,a,fs)
            assert cc[0]['prompt']==q and cc[0]['hashes']==[sha(y) for y in im]
            assert t==choose(cc[0]['output'],a,cc[0].get('functions',[]))
            assert len(cc)==1+int(t in ops)
            if t in ops:
                q,im=follow(r,t,fs)
                assert cc[-1]['prompt']==q and cc[-1]['hashes']==[sha(y) for y in im]
            assert x['output']==cc[-1]['output']
            y=parse(x['output'],k);gt=r['answer'];h=int(y==gt)
            limit=int(any(c['stop'] in ['limit','max_tokens','incomplete','MAX_TOKENS'] for c in cc))
            expect={'code':'FUSE','count':'COMPONENTS','motion':'TRACK'}[k]
            why='correct'
            if not h:
                if limit:why='output limit'
                elif y=='?':why='unparsed response'
                elif a=='fuse' and k=='motion':why='order erased by fusion'
                elif t==expect:why='wrong after '+t
                elif t in ops:why='other operation '+t
                elif a in ['menu','native','auto','guided','required']:why='direct answer with tools available'
                elif a=='single':why='incomplete evidence'
                else:why={'code':'string mismatch','count':'count mismatch','motion':'wrong first event'}[k]
            row=dict(model=tag,id=i,scene=r['scene'],arm=a,kind=k,frames=r['n'],copies=r['copies'],answer=gt,prediction=y,correct=h,strict=int(re.sub(r'\s+','',x['output'].strip().strip('* .'+chr(96)).upper())==gt),unparsed=int(y=='?'),capped=limit,tool=t,via=x['via'],reference_tool=expect,requests=len(cc),outcome=why)
            row['relaxed_prediction']=relaxed(x['output'],k)
            row['relaxed']=int(row['relaxed_prediction']==gt)
            by[a][i]=row;pred.append(row);calls+=cc
            if not h:fail.append(row)
        usage.append(dict(model=tag,experiment='main',trials=sum(map(len,by.values())),**tokens(tag,calls)))
        programs=read(Path('code',tag+'.jsonl'))
        if programs:
            usage.append(dict(model=tag,experiment='programs',trials=len(programs),**tokens(tag,programs)))
            for z in programs:
                f=Path('reviewed',tag+'_'+z['task']+str(z['hint'])+'.py')
                assert f.read_text(encoding='utf8').strip()==z['output'].strip().strip(chr(96)).removeprefix('python').strip()
        def hits(g):return sum(v['correct'] for v in g)
        for a,v in by.items():
            rows=list(v.values())
            z=dict(model=tag,arm=a,n=len(rows),hits=hits(rows),accuracy_pct=round(100*hits(rows)/len(rows),2),strict=sum(x['strict'] for x in rows),invalid=sum(x['unparsed'] for x in rows),capped=sum(x['capped'] for x in rows))
            for k in ['code','count','motion']:
                g=[x for x in rows if x['kind']==k]
                z[k]=hits(g);z[k+'_n']=len(g)
                if a in ['menu','native','guided','auto','required']:
                    for t in sorted(set(x['tool'] for x in g)):
                        subset=[x for x in g if x['tool']==t]
                        decisions.append(dict(model=tag,arm=a,kind=k,tool=t,n=len(subset),correct=hits(subset),native_calls=sum(x['via']=='function' for x in subset),wrong=len(subset)-hits(subset)))
                for n in [8,16]:
                    for c in ([0] if k=='motion' else [1,2]):
                        cell=[x for x in g if x['frames']==n and x['copies']==c]
                        if cell:factors.append(dict(model=tag,arm=a,kind=k,length=n,copies=c,n=len(cell),hits=hits(cell)))
            z['relaxed']=sum(x['relaxed'] for x in rows)
            cnt=Counter()
            for j in range(1,9):
                pair=[v.get('T%02d-%d'%(j,b)) for b in (0,1)]
                if None in pair:continue
                h=hits(pair);cnt[h]+=1
                pairs.append(dict(model=tag,arm=a,scene=pair[0]['scene'],forward=pair[0]['prediction'],reverse=pair[1]['prediction'],target_forward=pair[0]['answer'],target_reverse=pair[1]['answer'],both_correct=int(h==2),hits=h))
            z['both_motion']=cnt[2];z['n_pairs']=sum(cnt.values());summ.append(z)
        for b,a in [('frames',a) for a in by if a!='frames']+[('menu','native'),('menu','guided'),('auto','required')]:
            if b not in by or a not in by:continue
            for k in ['all','code','count','motion']:
                ids=[i for i in by[b].keys()&by[a].keys() if k=='all' or refs[i]['kind']==k]
                if not ids:continue
                d=Counter(by[a][i]['correct']-by[b][i]['correct'] for i in ids)
                contrasts.append(dict(model=tag,base=b,alternative=a,kind=k,n=len(ids),gains=d[1],losses=d[-1],ties=d[0],delta_pp=round(100*(d[1]-d[-1])/len(ids),2)))
        for i,x in by.get('fuse',{}).items():
            r=refs[i];f=data[i]
            result=x['prediction'] if r['kind']=='code' else count(fuse(f)) if r['kind']=='count' else ('RED' if int(crossing(f).split()[6].rstrip(','))<int(crossing(f).split()[-1].rstrip('.')) else 'BLUE')
            route.append(dict(model=tag,id=i,task=r['kind'],source='model on fused image' if r['kind']=='code' else 'deterministic OpenCV',answer=r['answer'],prediction=result,correct=int(result==r['answer'])))
        checks=read(Path('timing',tag+'.jsonl'))
        if checks:
            assert len(set((x['id'],x['blue_first'],x['explicit']) for x in checks))==len(checks)
            usage.append(dict(model=tag,experiment='timing',trials=len(checks),**tokens(tag,checks)))
            for x in checks:
                r=refs[x['id']];gt=r['answer'];y=parse(x['output'],'motion')
                timing.append(dict(model=tag,id=r['id'],blue_first=x['blue_first'],explicit=x['explicit'],answer=gt,prediction=y,correct=int(y==gt)))
            for b in [0,1]:
                for e in [0,1]:
                    g=[x for x in timing if x['model']==tag and x['blue_first']==b and x['explicit']==e]
                    probes.append(dict(model=tag,first_listed='BLUE' if b else 'RED',explicit=e,n=len(g),hits=hits(g),red_answers=sum(x['prediction']=='RED' for x in g)))
    for name,rows in [('predictions',pred),('failures',fail),('summary',summ),('choices',decisions),('motion_pairs',pairs),('paired',contrasts),('usage',usage),('timing_items',timing),('timing_summary',probes),('factors',factors),('fixed_route',route)]:
        save(name,rows)
    if Path('control/data/manifest.json').exists():
        from matched import check_control
        check_control(pred,usage,save,tokens)
        save('usage',usage)
    save('partial_static',list(partial_static(pred)))
    print('Verified',len(pred),'main observations and',len(timing),'timing trials')
if __name__=='__main__':audit()
