"""Retrospective diagnostic only, kept entirely separate from the transfer experiment."""
from score import *
root=Path('../SelfSupervised')
def check():
    prior=load(root/'labels.json');pack={(q['id'],q['arm']):q for q in load(root/'requests.json')}
    results=[]
    for t in tags[:6]:
        record=records(root/'runs'/(t+'.jsonl'))
        assert len(record)==96 and {(x['id'],x['arm'])for x in record}==set(pack)
        for r in record:
            k=r['id'];a=r['arm']
            assert all(r[f]==v for f,v in pack[k,a].items())
            v=prior[k];p=parse(r)
            results.append(dict(model=t,clip=k,query=v['query'],method=a,truth=v['answer'],prediction=p or '',correct=int(p==v['answer'])))
    dump('race_diagnostic',results)
    print(Counter(x['method']for x in results if x['correct']))
if __name__=='__main__':check()
