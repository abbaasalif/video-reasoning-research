"""Post-hoc, no learned combination. No keys are used to form predictions."""
from diagnose import interval
from tables import *
def vote(answers):
    counts=Counter(x for x in answers if x in ('A','B','C'))
    if not counts:return '?'
    return next(x for x in answers if x in counts and counts[x]==max(counts.values()))
def analyze():
    # Every question-independent matched visual policy in its original order.
    methods=['uniform','novelty','shuffle','simulation','legacy','real']
    examples=read('examples')
    results=[]
    for r in examples:
        v=[r[m] for m in methods]
        pred=vote(v)
        results.append(dict(model=r['model'],id=r['id'],answer=pred,uniform=v[0],distinct=len(set(v)),all_valid=int('?'not in v),unanimous=int(len(set(v))==1 and '?'not in v),key=r['gold'],correct=int(pred==r['gold']),any_correct=int(r['gold']in v)))
    write('votes',results)
    out=[]
    for m in ['all']+list(dict.fromkeys(r['model']for r in results)):
        s=[r for r in results if m in ('all',r['model'])]
        base=[int(r['uniform']==r['key'])for r in s]
        diff=[r['correct']-b for r,b in zip(s,base)]
        ids=sorted(set(r['id'][:-1]for r in s))
        avg,low,high=interval([100*np.mean([a for a,r in zip(diff,s) if r['id'][:-1]==c])for c in ids])
        out.append(dict(model=m,n=len(s),uniform=sum(base),vote=sum(r['correct']for r in s),delta=avg,low=low,high=high,wins=diff.count(1),losses=diff.count(-1),any_right=sum(r['any_correct']for r in s),unanimous=sum(r['unanimous']for r in s),unanimous_wrong=sum(r['unanimous']*(1-r['correct'])for r in s)))
    write('consensus',out)
    ks=load('keys.json')
    bytag=[]
    for t,n in Counter(t for q in ks.values()for t in q['original']['tag']).most_common():
        sub=[r for r in examples if t in ks[r['id']]['original']['tag']]
        bytag.append(dict(tag=t,questions=n,answers=len(sub),**{a:sum(r[a]==r['gold']for r in sub)for a in arms}))
    write('tags',bytag)
    d=out[0]
    section=f"""## Can several views compensate for a weak selector?

In a post-hoc check each model voted across its own six 16-frame answers from the question-independent visual methods. We used the most frequent valid choice. Ties went to the first tied answer in the original order, beginning with uniform. This costs six answer calls, can expose more distinct frames and has no matched repeat-call baseline. It uses no reviewer, plan or action text.

{table(['Reader','Uniform','Vote','Change','95% interval','Fixes','Losses','Unanimous','Unanimous errors','Any right'],[[titles.get(r['model'],'All'),pc(r['uniform'],r['n']),pc(r['vote'],r['n']),point(r['delta']),ci(r),r['wins'],r['losses'],r['unanimous'],r['unanimous_wrong'],r['any_right']] for r in out])}

In {d['unanimous_wrong']} reader–question pairs all six answers agreed on the wrong option. An answer selector restricted to these six outputs has no correct candidate in {d['n']-d['any_right']} pairs. A different representation, higher resolution or a new inference pass could still change the answer. [All votes](votes.csv) · [Summary](consensus.csv)

## Benchmark skill tags

Each question may have multiple tags. Counts are question counts before multiplying by the number of readers. Small groups make these descriptive results sensitive to individual recordings.

{table(['Tag','Questions']+names,[[r['tag'],r['questions']]+[pc(r[a],r['answers'])for a in arms]for r in bytag])}

[Tag counts](tags.csv)
"""
    p=Path('Tables.md')
    p.write_text(p.read_text(encoding='utf8').split('## Can several views')[0].rstrip()+'\n\n'+section,encoding='utf8')
if __name__=='__main__':analyze()
