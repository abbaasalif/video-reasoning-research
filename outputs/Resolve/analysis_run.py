"""Reconstruct every available call and report paired differences without imputation."""
from score import *
from review import read as annotations
from collections import Counter
groups=['initial']+arms
def verify_run(full=True):
    lock=load('inference.json')
    for path,h in lock['files'].items():assert digest(path)==h,path
    data=load('requests.json')
    assert data['questions']==load('questions.json') and len(data['bank'])==32
    if full:check(data)
    inventory=[]
    for t in planned:
        log=records(Path('runs',t+'.jsonl'))
        rows={(r['id'],r['arm']):r for r in log}
        assert len(log)==len(rows)<=832
        found=0
        for phase in [1,2,3]:
            jobs=list(generate(data,rows,phase));n=0
            for expected in jobs:
                k,a=expected['id'],expected['arm']
                if (k,a) not in rows:continue
                r=rows[k,a]
                assert all(r[key]==v for key,v in expected.items()),(t,k,a)
                assert isinstance(r['output'],str) and r['utc']>=lock['utc']
                found+=1;n+=1
            if n<len(jobs):break
        assert len(log)==found
        errors=[r for r in records(Path('events',t+'.jsonl'))if r['utc']>=lock['utc']]
        last=errors[-1]if errors else {}
        inventory.append(dict(model=t,reader=titles[t],calls=len(log),finals=sum(r['phase']==3 for r in log),complete=int(t in tags),last_error=str(last.get('status',''))+' '+last.get('reason','') if t not in tags else '',invalid_final=sum(r['phase']==3 and not parse(r)for r in log),invalid_plan=sum(r['phase']!=3 and r['arm']!='initial' and not parse(r)for r in log),models=' | '.join(sorted({r['model']for r in log}))))
    write('inventory',inventory)
def audit(qs):
    x=annotations('claude')
    backup=annotations('sonnet')
    other='gemini'if len(annotations('gemini'))==64 else 'sonnet'
    y=annotations(other)
    spans={};txt={};out=[]
    for k in qs:
        a=x.get(k,'missing');b=y.get(k,'missing')
        data=load('review/'+k[:-1]+'.json')
        if type(a)==type(b)==list:
            l=max(a[0],b[0]);r=min(a[1],b[1])
            if l<=r:
                spans[k]=[data['first'][l-1],data['last'][r-1]]
                status='local'
            else:status='disjoint'
        else:status=a if a==b else 'mixed'
        txt[k]='Blinded model review: '+('shared interval F%d–F%d.'%tuple(spans[k]) if k in spans else status+'.')
        out.append(dict(id=k,first_reader='claude',first_label=str(a),second_reader=other,second_label=str(b),agreement=status,start=spans.get(k,['',''])[0],end=spans.get(k,['',''])[1],supplementary_sonnet56=str(backup.get(k,'missing'))))
    write('audit',out)
    return spans,txt
def compute(full=True):
    verify_run(full)
    assert tags
    labels=load('labels.json');truth=load('keys.json');qs=load('questions.json')
    intervals=load('intervals.json');span,notes=audit(qs)
    states={v:load('records/'+v+'.json')for v in labels}
    index={};sources=[];actions=[]
    for v,m in labels.items():
        s=states[v]
        sources.append(dict(clip=v,source=m['source'],frames=s['n'],duration=round(s['n']/s['fps'],3),timing=s['timing'],sha256=s['sha'],credit='Perception Test, Google DeepMind',license='https://creativecommons.org/licenses/by/4.0/',url='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip',changes='Original MP4 renamed, sampled, resized, time-labelled and optionally cropped'))
        index[v]={c:{k:w[k]for k in ['hash','frames','times','track','hits','rects']}for c,w in s['sheets'].items()}
        for e in intervals[v]:
            i,j=e['frame_ids'];actions.append(dict(clip=v,label=e['label'],first=i,last=j,seconds=round((e['timestamps'][1]-e['timestamps'][0])/1e6,4)))
    write('sources',sources);write('actions',actions)
    outputs={};trials=[];calls=[];diag=[];partial=[]
    for t in planned:
        log=records(Path('runs',t+'.jsonl'))
        rows={(r['id'],r['arm']):r for r in log}
        for r in log:
            k,a=r['id'],r['arm']
            planner=a not in groups
            calls.append(dict(model=t,id=k,arm=a,phase=r['phase'],raw=r['output'][:140].replace('\n',' '),parsed=parse(r)or'',valid=int(bool(parse(r))),action=choice(rows,k,a)if planner else '',utc=r['utc'],seconds=r['seconds'],sheets=' '.join(r['hashes'])))
            if t not in tags and not planner:partial.append(dict(model=t,id=k,arm=a,answer=parse(r)or'?',truth=truth[k]['answer'],ok=int(parse(r)==truth[k]['answer'])))
        if t not in tags:continue
        outputs[t]={}
        for k,q in qs.items():
            v=q['clip'];gold=truth[k]['answer']
            assert gold=='ABC'[truth[k]['original']['answer_id']] and truth[k]['source']==labels[v]['source']
            o={};outputs[t][k]=o
            ini=parse(rows[k,'initial'])or'?'
            for a in arms:
                p,b=(partner(k),'active') if a=='swap'else(k,a)
                ra=rows[k,a];codes=route(rows,k,a);sheets=[index[v][c]for c in codes]
                frames=sum([s['frames']for s in sheets],[]);seconds=sum([s['times']for s in sheets],[])
                assert len(frames)==len(set(frames))==16 and [s['hash']for s in sheets]==ra['hashes']
                if a=='swap':assert ra['hashes']==rows[p,'active']['hashes']
                answer=parse(ra)or'?';ok=int(answer==gold)
                first,second=codes[1][-1],codes[2][-1]
                raw=['-','-']
                if b not in ['uniform','blind']:
                    f='permplan'if b=='shuffled'else'plan'
                    ri=rows[p,'inspect_'+b]
                    assert ri['hashes']==ra['hashes'][:2]
                    raw=[parse(rows[p,f])or'?',parse(ri)or'?']
                o[a]=dict(codes=codes,answer=answer,ok=ok,first=first,second=second,donor=p,initial=ini,raw=raw)
                def hits(fs):return sum(span[k][0]<=i<=span[k][1]for i in fs) if k in span else ''
                ac=[e for e in actions if e['clip']==v]
                short=[e for e in ac if e['seconds']<1]
                count=lambda events:sum(any(e['first']<=i<=e['last']for i in frames)for e in events)
                trials.append(dict(model=t,id=k,clip=v,source=labels[v]['source'],arm=a,question=q['stem'],key=gold,initial=ini,initial_ok=int(ini==gold),answer=answer,ok=ok,donor=p,first=first,second=second,printed=' '.join(raw),track_hits=sheets[-1]['hits'],frames=' '.join(map(str,frames)),seconds=' '.join('%.4f'%s for s in seconds),sheets=' '.join(ra['hashes']),overview_hits=hits(frames[:8]),audit_hits=hits(frames),actions=len(ac),action_hits=count(ac),short=len(short),short_hits=count(short)))
            x,y,z=[parse(rows[k,a])for a in ('plan','repeat','permplan')]
            both=lambda h:int(h)if x and y and z else ''
            shared=lambda a,b:len(set(sum([index[v][c]['frames']for c in o[a]['codes']],[]))&set(sum([index[v][c]['frames']for c in o[b]['codes']],[])))
            diag.append(dict(model=t,id=k,canonical=x or'?',repeat=y or'?',shuffled_letter=z or'?',shuffled_action=o['shuffled']['first'],repeat_same=both(x==y),meaning_same=both(x==o['shuffled']['first']),letter_same=both(x==z),identical_partner=int(rows[k,'active']['hashes']==rows[k,'swap']['hashes']),identical_coverage=int(rows[k,'active']['hashes']==rows[k,'coverage']['hashes']),same_uniform=shared('active','uniform'),same_partner=shared('active','swap'),same_coverage=shared('active','coverage'),region=int(o['active']['second']in'IJKL'),first_changes_with_question=int(o['active']['first']!=o['swap']['first'])))
    write('trials',trials);write('decisions',calls);write('diagnostics',diag)
    if partial:write('incomplete',partial)
    elif Path('incomplete.csv').exists():Path('incomplete.csv').write_text('model,id,arm,answer,truth,ok\n')
    lookup={(r['model'],r['id'],r['arm']):r for r in trials}
    def answer(t,k,a):return lookup[t,k,'active']['initial']if a=='initial'else lookup[t,k,a]['answer']
    def entropy(vals):
        freq=Counter(c for c in vals if c in 'ABC');n=sum(freq.values())
        return round(-sum((x/n)*np.log2(x/n)for x in freq.values()),5)if n else ''
    items=[]
    for k,q in qs.items():
        votes=Counter(answer(t,k,'initial') for t in tags if answer(t,k,'initial')in'ABC')
        dis=int(bool(votes) and max(votes.values())*3<=2*sum(votes.values()))
        r=dict(id=k,source=labels[k[:-1]]['source'],stem=q['stem'],key=truth[k]['answer'],disagree=dis,initial_votes=str(dict(votes)),local=int(k in span),anchor_hit=int(bool(lookup[tags[0],k,'active']['overview_hits'])))
        for a in groups:
            ans=[answer(t,k,a)for t in tags]
            r[a]=ans.count(r['key']);r[a+'_bits']=entropy(ans)
        items.append(r)
    write('items',items)
    masks={'all':list(qs),'disagree':[i['id']for i in items if i['disagree']],'agree':[i['id']for i in items if not i['disagree']],'local':list(span),'uncovered':[i['id']for i in items if i['local']and not i['anchor_hit']]}
    summary=[];contrasts=[];behavior=[];evidence=[]
    draws=np.random.default_rng(701).integers(0,len(labels),(20000,len(labels)))
    for t in ['all']+tags:
        readers=tags if t=='all'else[t]
        pairs=[(m,k)for m in readers for k in qs]
        Y={a:np.array([int(answer(m,k,a)==truth[k]['answer'])for m,k in pairs])for a in groups}
        summary.append(dict(model=t,total=len(pairs),**{a:int(x.sum())for a,x in Y.items()}))
        for a,b in [('active',b)for b in ['uniform','swap','coverage','blind','shuffled','initial']]+[(a,'initial')for a in arms if a!='active']+[('blind','uniform'),('coverage','uniform')]:
            d=Y[a]-Y[b]
            clip=d.reshape(len(readers),32,2).mean((0,2))
            l,h=np.percentile(100*clip[draws].mean(1),[2.5,97.5])
            contrasts.append(dict(model=t,test=a,control=b,n=len(pairs),wins=int((d>0).sum()),losses=int((d<0).sum()),delta=round(100*d.mean(),5),low=round(l,5),high=round(h,5)))
        sub=[r for r in diag if r['model']in readers]
        valid=[r for r in sub if r['repeat_same']!='']
        behavior.append(dict(model=t,n=len(sub),valid=len(valid),**{a:sum(r[a]for r in valid)for a in ['repeat_same','meaning_same','letter_same']},**{a:sum(r[a]for r in sub)for a in ['identical_partner','identical_coverage','region','first_changes_with_question']},**{a:round(np.mean([r[a]for r in sub]),3)for a in ['same_uniform','same_partner','same_coverage']}))
        for a in arms:
            for g,subset in masks.items():
                if not subset:continue
                sub=[lookup[m,k,a]for m in readers for k in subset]
                local=[r for r in sub if r['audit_hits']!='']
                evidence.append(dict(model=t,arm=a,group=g,n=len(sub),questions=len(subset),correct=sum(r['ok']for r in sub),local=len(local),covered=sum(bool(r['audit_hits'])for r in local),new=sum(bool(r['audit_hits'])and not r['overview_hits']for r in local),**{k:sum(r[k]for r in sub)for k in ['actions','action_hits','short','short_hits']}))
    for name,table in [('accuracy',summary),('contrasts',contrasts),('behavior',behavior),('evidence',evidence)]:write(name,table)
    viewer=dict(questions=qs,models={t:titles[t]for t in tags},names=dict(zip(arms,names)),out=outputs,index=index,keys={k:q['answer']for k,q in truth.items()},summary=summary,contrasts=contrasts,audit=notes)
    Path('data.js').write_text('const STUDY='+json.dumps(viewer,separators=(',',':'))+';\n',encoding='utf8')
    print(summary[0],contrasts[:2],behavior[0])
if __name__=='__main__':compute('--fast'not in sys.argv)
