"""Supplementary analyses. Run after score.py in each tier."""
from score import *
def tab(f):
    with Path(f+'.csv').open(encoding='utf-8-sig',newline='') as src:return list(csv.DictReader(src))
def audit():
    g=checkkeys()
    main=tab('decisions')
    executed=[];diagnostics=[];sensitivity=[];bill=[];programs=[];changes=[]
    complete={x['model'] for x in tab('completion') if x['done']=='1'}
    for tag in TAGS:
        by=load_runs(tag)
        if not by:continue
        # Retry sensitivity never changes the primary receipts.
        ex={(x['id'],x['arm']):x for x in records(Path('budget',tag+'.jsonl'))}
        before={(x['id'],x['arm']):x for x in records(Path('final',tag+'.jsonl'))}
        for idx,c in ex.items():
            assert by[idx]['calls'][-1]['prompt']==c['calls'][-1]['prompt']
            assert c['hash']==by[idx]['hash'] and c['calls'][:-1]==by[idx]['calls'][:-1]
            assert by[idx]['calls'][-1]['stop']=='max_tokens' and parse(by[idx]['output'])=='--'
        for (uid,a),r in by.items():
            if r['tool']:
                tool=r['tool'];source=tool['source'];obs=tool['feedback'].split('Output:')[-1].strip()
                typ=tool['status']
                if typ=='error':
                    if 'SyntaxError' in obs or 'IndentationError' in obs:typ='syntax'
                    elif 'OpenCV(' in obs:typ='OpenCV'
                    elif 'unsupported' in obs or 'KeyError' in obs:typ='unsupported or key'
                    else:typ='runtime'
                programs.append(dict(tag=tag,id=uid,arm=a,reference_to_cv2=int('cv2.' in source),status=tool['status'],category=typ,printed_chars=len(obs) if typ=='printed' else 0,correct=int(parse(r['output'])==g[uid]['target']),corrected=int(before[uid,a]!=r)))
        for a in arms(tag):
            entries=[(i,x) for i,x in by.items() if i[1]==a]
            if not entries:continue
            if ex:
                out=[ex.get(i,x) for i,x in entries]
                old=sum(parse(x['output'])==g[i[0]]['target'] for i,x in entries)
                hits=sum(parse(x['output'])==g[x['id']]['target'] for x in out)
                sensitivity.append(dict(model=tag,arm=a,n=len(out),original=old,extended=hits,retries=sum(i in ex for i,x in entries),invalid_after=sum(parse(x['output'])=='--' for x in out)))
            if a in 'DE':
                orig=sum(parse(before[i]['output'])==g[i[0]]['target'] for i,x in entries)
                hits=sum(parse(x['output'])==g[i[0]]['target'] for i,x in entries)
                executed.append(dict(model=tag,arm=a,n=len(entries),corrected=sum(x!=before[i] for i,x in entries),initial_correct=orig,final_correct=hits))
            if a in 'DEFG' and tag in complete:
                diffs=[(parse(by[i[0],'Y']['output'])==g[i[0]]['target'],parse(x['output'])==g[i[0]]['target']) for i,x in entries]
                indicators=[x['tool'] and x['tool']['status']=='printed' for _,x in entries]
                changes.append(dict(model=tag,arm=a,gained=diffs.count((False,True)),lost=diffs.count((True,False)),printed_gains=sum(bool(v) and k==(False,True) for k,v in zip(diffs,indicators)),printed_losses=sum(bool(v) and k==(True,False) for k,v in zip(diffs,indicators))))
        if tag in TAGS[:6]:
            calls=records(Path('calls',tag+'.jsonl'))+records(Path('pilot/requests',tag+'.jsonl'))
            usage=[x['usage'] for x in calls]
            inputs=sum(x.get('input_tokens',x.get('promptTokenCount',0))+x.get('cache_read_input_tokens',0) for x in usage)
            outputs=sum(x.get('output_tokens',x.get('candidatesTokenCount',0))+x.get('thoughtsTokenCount',0) for x in usage)
            bill.append(dict(tag=tag,successful_logged_calls=len(calls),tokens_in=inputs,tokens_out=outputs,main_decisions=len(by),main_calls=sum(len(x['calls']) for x in by.values()),sensitivity_calls=len(ex)))
        if tag in complete:
            for arm in ['Y','D','E','G']:
                z=[r for r in main if r['arm']==arm and r['model']==tag]
                n=len(z);hit=sum(int(x['hit']) for x in z)
                strict=sum(int(x['strict']) for x in z)
                valid=sum(x['invalid']=='0' and x['abstain']=='0' for x in z)
                diagnostics.append(dict(model=tag,arm=arm,n=n,exact_pair=hit,strict_reply=strict,substantive_pair=valid,wrong_attempts=valid-hit,withheld=sum(int(x['abstain']) for x in z),invalid=sum(int(x['invalid']) for x in z)))
    for f,z in dict(programs=programs,tool_changes=changes,tool_replay=executed,answer_format=diagnostics,budget_sensitivity=sensitivity,usage=bill).items():export(f,z)
    print(len(programs),'programs,',sum(r['successful_logged_calls'] for r in bill),'hosted responses')
if __name__=='__main__':audit()
