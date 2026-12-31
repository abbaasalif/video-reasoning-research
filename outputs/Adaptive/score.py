"""Paired score tables. Only the scoring stage reads reference answers."""
from metrics import *
from build import ARMS
from routing import *
def read(f):return records(Path(f+'.jsonl'))
def indexed(f):return {r['id']:r for r in read(f)}
def score(tags):
    ref=indexed('labels');tasks=indexed('tasks');sel=indexed('selection')
    audit={x['id']:x for x in csv.DictReader(Path('inspection.tsv').read_text('utf8').splitlines(),delimiter='\t')}
    assert len(ref)==40 and set(ref)==set(sel)==set(tasks)==set(audit)
    req={(r['id'],r['arm']):r for r in read('requests')}
    assert len(req)==320
    usage=[];rows=[];changes=[];summary=[];transition=[];cases=[];clips=[]
    for stage in ['find','verify']:
        assert len(read(stage))==39
        usage.append(dict(model='gpt/'+stage,**cost('gpt',read(stage))))
    for i,x in sel.items():
        s=x['seconds']['adaptive']
        b=x['reference_view'];needed=32-b if x['direction']=='after' else b-1
        clips.append(dict(id=i,key=x['key'],source=ref[i]['source'],direction=x['direction'],phrase=x['phrase'],first_rating=x['proposal_status'],second_rating=x['status'],initial_sec=x['proposal_sec'],refined_sec=x['refined_sec'],start_sec=s[0],end_sec=s[-1],reference_tile=b,views_on_requested_side=needed,changed_window=int(x['indices']['proposal']!=x['indices']['adaptive']),review=audit[i]['review'],comment=audit[i]['comment'],evidence=x['observation'],adjacent=x['neighbor']))
    for tag in tags:
        logs=read('runs/'+tag)
        assert len(logs)==320 and set(req)=={(r['id'],r['arm']) for r in logs},tag
        usage.append(dict(model=tag,**cost(tag,logs)))
        old=[r for r in read('prior') if r['tag']==tag]
        assert len(old)==120
        for r in logs+old:
            i=r['id'];a=r['arm'];k=r['key'];truth=ref[i]
            assert truth['key']==k and truth['relation']==sel[i]['direction']
            if 'tag' in r:
                assert req[i,'direct']['hashes']==r['hashes']
                if a=='direct':assert r['prompt']==req[i,'direct']['prompt']
                a='old_'+a
            else:
                assert all(r[key]==v for key,v in req[i,a].items())
            pred=parse(r['output']);hit=int(pred==truth['target'])
            status='correct' if hit else 'invalid' if pred not in r['valid'] else 'abstain' if pred==('F' if k[0]=='N' else 'E') else 'wrong'
            rows.append(dict(model=tag,**truth,arm=a,prediction=pred,result=status,hit=hit,question=tasks[i]['question'],options=tasks[i]['options'],rating=sel[i]['status'],review=audit[i]['review']))
    raw={(x['model'],x['id'],x['arm']):x for x in rows}
    routing=[]
    for tag in tags:
        for i in ref:
            answers={a:raw[tag,i,a]['prediction'] for a in ARMS}
            abstain='F' if i.startswith('N') else 'E'
            for name,pred in replay(answers,abstain).items():
                a,b=POLICIES[name];used=answers[a]==abstain
                src=raw[tag,i,b if used else a]
                assert pred==src['prediction']
                rows.append(dict(src,arm=name))
                routing.append(dict(model=tag,id=i,policy=name,first=a,second=b,consulted=int(used),first_answer=answers[a],second_answer=answers[b],final=pred,outcome=src['result']))
    csvout('routing',routing)
    index={(x['model'],x['id'],x['arm']):x for x in rows}
    pairs=[('direct','uniform'),('uniform','proposal'),('uniform','adaptive'),('proposal','adaptive'),('direct','adaptive'),('adaptive','guide'),('direct','guide'),('uniform','guide'),('forced_uniform','forced_adaptive'),('forced_adaptive','forced_guide'),('forced_uniform','forced_guide'),('old_direct','direct'),('old_memory','adaptive'),('old_focus','adaptive')]
    pairs+= [('direct','retry_uniform'),('direct','retry_adaptive'),('retry_uniform','retry_adaptive'),('uniform','wide_first'),('adaptive','close_first'),('direct','wide_first'),('close_first','wide_first')]
    for tag in tags:
        for i,t in tasks.items():
            data={a:index[tag,i,a] for a in ARMS+list(POLICIES)+['old_direct','old_memory','old_focus']}
            cases.append(dict(model=tag,**ref[i],**{a:y['prediction'] for a,y in data.items()},vs_direct=data['adaptive']['hit']-data['direct']['hit'],vs_uniform=data['adaptive']['hit']-data['uniform']['hit'],question=t['question'],options=t['options']))
    for tag in tags+['combined']:
        base=[x for x in rows if x['model']==tag or tag=='combined']
        groups={'all':base}
        for w,v in [('relation',['before','after']),('source',['NExT-QA','Video-MME']),('rating',['visible','partial']),('review',['supported','unclear']),('kind',['TN'])]:
            for a in v:groups[a]=[x for x in base if x[w]==a]
        groups['window_changed']=[x for x in base if sel[x['id']]['indices']['proposal']!=sel[x['id']]['indices']['adaptive']]
        groups['same_window']=[x for x in base if sel[x['id']]['indices']['proposal']==sel[x['id']]['indices']['adaptive']]
        for label,group in groups.items():
            for a in ARMS+list(POLICIES)+['old_direct','old_memory','old_focus']:
                part=[x for x in group if x['arm']==a]
                summary.append(dict(model=tag,subset=label,arm=a,**summarize(part)))
            for b,a in pairs:
                c=contrast(group,b,a,label,tag)
                rel=[(index[x['model'],x['id'],b],x) for x in group if x['arm']==a]
                c['prediction_changes']=sum(x['prediction']!=y['prediction'] for x,y in rel)
                changes.append(c)
                if label=='all':
                    counts=Counter((x['result'],y['result']) for x,y in rel)
                    for (x,y),n in sorted(counts.items()):transition.append(dict(model=tag,base=b,arm=a,previous=x,current=y,n=n))
    for f,d in [('scores',summary),('changes',changes),('decisions',rows),('cases',cases),('retrieval',clips),('transitions',transition),('usage',usage)]:csvout(f,d)
    print('Hosted estimate',sum(float(x['estimated_usd'] or 0) for x in usage))
    print(ARMS)
    for t in tags+['combined']:
        print(t,[x['correct'] for x in summary if x['model']==t and x['subset']=='all' and x['arm'] in ARMS])
if __name__=='__main__':score(sys.argv[1:] or MODELS)
