from score import *
def analyze():
    current={(r['model'],r['clip'],r['method']):r for r in rows('trials')}
    history={(r['model'],r['clip'],r['method']):r for r in rows('historical')}
    res=[]
    for name,ms in [('all',tags),('hosted',tags[:6]),('open',tags[6:])]+[(t,[t])for t in tags]:
        cases=[(m,k)for m in ms for k in labels]
        answers=[[current[m,k,a]['prediction']for a in arms]for m,k in cases]
        valid=[x for x in answers if all(x)]
        prior=[history[m,k,'direct']['prediction']for m,k in cases]
        new=[x[0]for x in answers]
        v=[(p,n)for p,n in zip(prior,new)if p and n]
        res.append(dict(model=name,n=len(cases),valid_all=len(valid),same_all=sum(len(set(x))==1 for x in valid),valid_repeat=len(v),changed_repeat=sum(p!=n for p,n in v),**{a:sum(int(history[m,k,a]['correct'])for m,k in cases)for a in ['blind','direct','dense']}))
    dump('stability',res)
    part=[]
    for k,l in labels.items():
        results={a:sum(int(current[m,k,a]['correct'])for m in tags)for a in arms}
        learned=bank[k]['picks']['learned'];raw=bank[k]['picks']['raw']
        part.append(dict(clip=k,family=l['family'],**results,delta=results['learned']-results['raw'],overlap=len(set(learned)&set(raw)),raw_gap=max(np.diff(raw))/bank[k]['fps'],learned_gap=max(np.diff(learned))/bank[k]['fps']))
    dump('clips',part)
    return res
if __name__=='__main__':analyze()
