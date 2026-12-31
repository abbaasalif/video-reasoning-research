"""Offline replay of fixed, label-free routing rules for the two Qwen4 inputs."""
from review import *
def replay():
    labels={x['id']:x for x in load('labels')}
    items=[]; summaries=[]; comparisons=[]; matches=[]
    for run,base in [('earlier',prior),('rerun',Path('.'))]:
        opts={ix(x):x for t in ['qwen4','native'] for x in records(base/L4/(t+'.jsonl'))}
        for i,l in labels.items():
            choices={}
            for arm in ['global32','native']:
                x=opts[i,arm]
                p=parse(x['output'])
                if p not in x['valid']:p='?'
                choices[arm]=p
            for arm,a,b in [('wide','global32',None),('video','native',None),('wide_then_video','global32','native'),('video_then_wide','native','global32')]:
                abstain=opts[i,a]['valid'][-1]
                retry=int(bool(b and choices[a] in (abstain,'?')))
                pick=b if retry else a
                p=choices[pick]
                items.append(dict(**l,model='qwen4',run=run,arm=arm,pick=pick,retry=retry,pred=p,result='abstain' if p==abstain else 'invalid' if p=='?' else 'correct' if p==l['target'] else 'wrong',hit=int(p==l['target'])))
        group=[x for x in items if x['run']==run]
        for cohort,arr in subsets(group).items():
            for arm in ['wide','video','wide_then_video','video_then_wide']:
                rows=[r for r in arr if r['arm']==arm]
                s=summarize(rows)
                paired=''
                if cohort=='paired':
                    after={r['key']:r for r in rows if r['relation']=='after'}
                    paired=sum(r['hit']*after[r['key']]['hit'] for r in rows if r['relation']=='before')
                summaries.append(dict(run=run,subset=cohort,arm=arm,**s,both=paired,wrong=s['n']-s['correct']-s['abstain']-s['invalid'],calls=s['n']+sum(x['retry'] for x in rows)))
            for a,b in [('wide','video'),('wide','wide_then_video'),('video','video_then_wide'),('video','wide_then_video')]:
                comparisons.append(dict(run=run,**contrast(arr,a,b,cohort,'qwen4')))
            if cohort=='paired':
                grouped=defaultdict(list)
                for x in arr:grouped[x['arm'],x['key']].append(x)
                for (arm,key),g in grouped.items():
                    b,a=sorted(g,key=lambda x:x['relation'],reverse=True)
                    assert b['relation']=='before' and a['relation']=='after' and b['target']!=a['target']
                    matches.append(dict(run=run,model='qwen4',arm=arm,key=key,id=key,source=a['source'],before=b['pred'],after=a['pred'],before_target=b['target'],after_target=a['target'],hit=b['hit']*a['hit']))
                pairs=[m for m in matches if m['run']==run]
                for a,b in [('wide','video'),('wide','wide_then_video'),('video','video_then_wide'),('video','wide_then_video')]:
                    comparisons.append(dict(run=run,**contrast(pairs,a,b,'both','qwen4')))
    csvout('routing',summaries);csvout('routing_effects',comparisons);csvout('routed_pairs',matches);csvout('routed_decisions',items)
if __name__=='__main__':replay()
