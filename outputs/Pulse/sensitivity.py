from score import *
def inspect_results():
    clips=rows('clips')
    assert len(clips)==48 and len(rows('trials'))==3456
    out=[]
    for excluded in [[],['r15','r26','r46'],[r['clip']for r in clips if bank[r['clip']]['panels']['motion']==bank[r['clip']]['panels']['dino']],[k for k in labels if labels[k]['family']=='object permanence']]:
        c=[r for r in clips if r['clip']not in excluded]
        n=len(c)
        diffs=np.array([int(r['delta'])/12 for r in c])
        counts={a:sum(int(r[a])for r in c)for a in arms}
        out.append(dict(removed=' '.join(excluded) or 'none',clips=n,answers=n*12,**counts,delta=round(diffs.mean()*100,2)))
    dump('sensitivity',out)
    # Audited question-level failure list. The raw ledger has one row per checkpoint, arm and clip.
    records=rows('trials')
    q=[]
    for k,m in labels.items():
        for t in tags:
            v={r['method']:r for r in records if r['model']==t and r['clip']==k}
            p=v['burst']
            if p['correct']=='1':continue
            x=p['prediction'];j='ABC'.find(x)if x else -1
            q.append(dict(clip=k,source=m['source'],model=models[t],camera=m['camera'],tag=m['family'],question=m['original']['question'],truth=m['choices']['ABC'.index(m['answer'])],choice=m['choices'][j]if j>=0 else 'INVALID',previous_correct=int(v['previous']['correct']),all_failed=int(all(r['correct']=='0'for r in v.values())),answered_correctly_with=' '.join(a for a in arms if v[a]['correct']=='1'),sheet='cache/'+p['evidence']+'.jpg'))
    dump('mistakes',q)
    print(out);print('Burst misses',len(q),'all six missed',sum(x['all_failed']for x in q))
if __name__=='__main__':inspect_results()
