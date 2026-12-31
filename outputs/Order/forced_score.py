"""Paired decoding sensitivity check. Never merge these into primary replies."""
from score import *
def forced():
    gold=checkkeys()
    ans=[];table=[]
    for t in ['qwen25','qwen3','qwen35']:
        existing=load_runs(t)
        ff=records(Path('forced',t+'.jsonl'))
        if not ff:continue
        assert len(ff)==len(set((f['id'],f['arm']) for f in ff))==96
        for f in ff:
            uid=f['id'];a=f['arm'];k=gold[uid]
            initial=existing[uid,a]
            assert a in 'YDEG' and f['hash']==initial['hash']
            assert f['prompt']==initial['calls'][-1]['prompt'].replace(formatting,'Give your best guess even if uncertain. Reply with exactly two letters from R G B Y, first BEFORE then AFTER.')
            new=parse(f['output']);old=parse(initial['output'])
            assert re.fullmatch('[RGBY]{2}',new)
            ans.append(dict(tag=t,id=uid,scene=k['scene'],arm=a,target=k['target'],old=old,new=new,primary=int(old==k['target']),forced=int(new==k['target'])))
        for a in 'YDEG':
            arr=[x for x in ans if x['arm']==a and x['tag']==t]
            assert len(arr)==24
            counts=Counter(x['new'] for x in arr)
            both=sum(all(x['forced'] for x in arr if x['scene']==s) for s in range(1,13))
            table.append(dict(tag=t,arm=a,primary=sum(x['primary'] for x in arr),forced=sum(x['forced'] for x in arr),both_orders=both,most_frequent=counts.most_common(1)[0][0],freq=max(counts.values())))
    export('forced_scores',table);export('forced_decisions',ans)
    print('Verified',len(ans),'forced-choice trials')
if __name__=='__main__':forced()
