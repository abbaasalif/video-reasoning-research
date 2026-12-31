"""Post-hoc localization test. Shuffle the requests, preserving both questions per video."""
from tables import *
def report():
    q=read('questions');plans=read('plans')
    trials={(r['model'],r['id'],r['arm']):r for r in read('trials') if r['arm']in ('guided','uniform','simulation')}
    states={c:load('records/'+c+'.json') for c in set(r['clip']for r in q)}
    target=np.zeros((96,9),dtype=bool)
    for j,row in enumerate(q):
        s=states[row['clip']]
        span=s['judgments'][row['id'][-1]]['eval_span']
        if span:
            l,h=span
            for i,x in enumerate(s['frame']):
                if l<=x<=h and i%16!=4:target[j,i//16+1]=1
    rng=np.random.default_rng(20422)
    ids=rng.permuted(np.tile(np.arange(48),(10000,1)),axis=1)
    result=[]
    for m in tags:
        d={r['id']:r['segment']for r in plans if r['model']==m}
        if not d:continue
        ask=np.array([int(d[r['id']]) if d[r['id']]!='?'else 0 for r in q])
        cnt=Counter(ask[ask>0])
        mx=cnt.most_common(1)[0]if cnt else ('',0)
        x,y=ask[::2],ask[1::2]
        if not cnt:continue
        assert np.all(ask)
        shuffled=ask.reshape(48,2)[ids].reshape(len(ids),96)
        for group in ['local','missing']:
            idx=np.array([i for i,r in enumerate(q) if group in r['groups'].split()])
            true=target[idx,ask[idx]].sum()
            vals=target[idx,shuffled[:,idx]].sum(1)
            p=(1+(vals>=true).sum())/(len(ids)+1)
            opportunities=[q[i]['id']for i in idx if target[i,ask[i]]]
            def counts(method):
                hits=[r for k in opportunities if int((r:=trials[m,k,method])['eval_hits'])>0]
                return {method+'_covered':len(hits),method+'_correct_if_covered':sum(int(r['correct']) for r in hits),method+'_correct':sum(int(trials[m,k,method]['correct'])for k in opportunities)}
            result.append(dict(**counts('guided'),**counts('uniform'),**counts('simulation'),model=m,group=group,mode=mx[0],frequency=mx[1],same_pair=np.sum(x==y),questions=len(idx),hits=true,expected=round(vals.mean(),2),lift=round((true-vals.mean())*100/len(idx),2),permutation_tail=round(p,4)))
    write('localization',result)
    fmt=lambda r:str(r['hits'])+' / '+str(r['questions'])
    out=[]
    for a,b in zip(result[::2],result[1::2]):
        out.append([titles[a['model']],str(a['mode'])+' × '+str(a['frequency']),a['same_pair'],fmt(a),a['expected'],point(a['lift']),fmt(b),b['expected']])
    section=f"""## Does the requested segment locate evidence?

A request hits when that segment contains at least one indexed frame other than its retained view inside Gemini's review interval. This tests whether the reader directed the search to a plausible place. It does not say whether the final frames used that opportunity. We permuted the segment requests across videos 10,000 times, keeping the two questions together in their original order. This preserves each reader's preferred segments. A random reassignment can leave some pairs in place.

{table(['Reader','Top segment × count','Same request / 48 pairs','Hits','Shuffled hits','Lift in points','Overview missed, hits','Shuffled hits'],out)}

Lift is the observed hit rate minus the mean under reassignment. The two rightmost columns restrict the test to localized items missed by the overview. Claude Sonnet 4.6 had no valid plans under the frozen parser. No fallback was scored as a segment choice. This is a post-hoc check against model-estimated spans. Timing alone can depend on the wording of the question, and same-segment requests can be appropriate for two questions. [Permutation details](localization.csv)
"""
    p=Path('Tables.md')
    p.write_text(p.read_text(encoding='utf8').split('## Does the requested segment')[0].rstrip()+'\n\n'+section,encoding='utf8')
if __name__=='__main__':report()
