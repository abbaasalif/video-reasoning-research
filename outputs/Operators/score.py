"""Score each prediction and each pair once. Matches the predeclared E38 decoding rules."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import groupby
import csv,json,math,sys
from panel import load,table,read,write
from questions import FIELDS,OPS,schedule,prompt,prefix,CODE,facts
from execute import compare
from references import labeled,winner
from decode import decode,best,scores
REQUEST=('id','play','wording','field','operator','book','method')
FLAGS=('quantity_ok','comparison_ok','exact','answer_ok','accidental')
def groups_for_record(record,r):
    match={}
    for x,expected in zip(record,schedule(),strict=True):
        a,b,q,o,book,part=x['key']
        assert tuple(x['key'])==expected and x['slot']==len(match)
        assert x['id']==r['id']and r['sheet']==x['sheet']
        match[expected]=x
    groups={}
    for (a,b,q,o,book,part),item in match.items():
        groups.setdefault((a,b,q,o),{}).setdefault(book,{})[part]=item
    assert len(groups)==64
    return groups
def scored(r,selected,groups,last=False):
    references={p:labeled(selected,r,p=='reverse')for p in ('forward','reverse')}
    data={p:facts(r,p)for p in references}
    assert data==references
    left,right=r['pair']
    for (play,wording,q,o),decisions in groups.items():
        original=references[play];expected=winner(original,q,o)
        assert compare(data[play],q,o,left,right)==expected
        conflicts={f'conflict_{m}':int(winner(original,m,o)!=expected)for m in FIELDS}
        for method,book,prog,reply,slots in decode(r,decisions,last):
            if prog:
                std,op=prog.split()
                result=compare(data[play],std,op,left,right)
                assert result in (left,right)and result==winner(original,std,op)
                qi=int(q==std);oi=int(o==op);exact=qi*oi
                assert not exact or result==expected
                accidental=int(result==expected and not exact)
            else:
                assert method=='direct'and reply in (left,right)
                std=op=qi=oi=exact=accidental='';result=reply
            yield dict(id=r['id'],cell=selected['cell'],play=play,wording=wording,field=q,operator=o,book=book,method=method,
                left=left,right=right,reference=expected,quantity=std,comparison=op,answer=result,quantity_ok=qi,
                comparison_ok=oi,exact=exact,answer_ok=int(result==expected),accidental=accidental,**conflicts,
                evaluations=len(slots),slots=' '.join(map(str,slots)))
def pairs(single):
    group={}
    for r in single:
        t=tuple(r[k]for k in REQUEST if k!='operator')
        bucket=group.setdefault(t,{})
        assert r['operator']not in bucket
        bucket[r['operator']]=r
    for t,d in group.items():
        a,b=d['min'],d['max']
        assert len(d)==2 and a['reference']!=b['reference']
        keys=['id','cell','play','wording','field','book','method']+['conflict_'+f for f in FIELDS]
        assert all(a[k]==b[k]for k in keys)
        out={k:a[k]for k in keys}
        for k in FLAGS[:-1]:
            out[k]=int(a[k] and b[k])if a[k]!=''else''
        out['accidental']=int(out['answer_ok'] and not out['exact'])if out['exact']!=''else''
        out['right_members']=a['answer_ok']+b['answer_ok']
        out['exact_members']=a['exact']+b['exact']if a['exact']!=''else''
        out['different_answers']=int(a['answer']!=b['answer'])
        for label,q in d.items():
            for f in ('reference','quantity','comparison','answer','slots'):out[label+'_'+f]=q[f]
        yield out
def token_rows(r,selected,record):
    for e in record:
        play,word,q,o,book,part=e['key']
        if book in 'AB':menu=r['menus'][book][part]
        else:menu=None
        vals=scores(e,menu);top=best(vals);late=best(vals,True)
        if part=='direct':truth=winner(labeled(selected,r,play=='reverse'),q,o)
        elif part=='program':truth=q+' '+o
        elif part in ('quantity','word_q','q_first','given_min','given_max'):truth=q
        else:truth=o
        # The teacher-forced branch target is the requested other component even if the prefix is wrong.
        expected_idx=list(vals).index(truth);chosen_idx=list(vals).index(top)
        assert e['options'][chosen_idx]==e['choice']
        best_other=max(v for k,v in vals.items()if k!=truth)
        yield dict(id=r['id'],slot=e['slot'],play=play,wording=word,field=q,operator=o,book=book,part=part,
                   forced=prefix(part),expected=truth,meaning=top,meaning_last=late,token=e['choice'].strip(),
                   token_target=e['options'][expected_idx].strip(),position=chosen_idx+1,target_position=expected_idx+1,
                   correct=int(top==truth),late_correct=int(late==truth),tie=int(top!=late),unrestricted_legal=int(e['top_text']in e['options']),
                   margin=vals[truth]-best_other,tokens=e['tokens'])
class Writer:
    def __init__(self,name):
        self.f=Path(name).open('w',encoding='utf-8',newline='')
        self.w=None;self.n=0
    def put(self,rows):
        for r in rows:
            if self.w is None:
                self.w=csv.DictWriter(self.f,fieldnames=list(r),lineterminator='\n')
                self.w.writeheader()
            self.w.writerow(r);self.n+=1
    def close(self):self.f.close()
def main():
    inputs=load('inputs.json');selected=load('selected.json')
    writers={key:Writer(key+'.csv')for key in ('tokens','routes','pairs','routes_last','pairs_last')}
    with open('predictions.jsonl',encoding='utf8')as f:
        for r in inputs:
            record=[json.loads(next(f))for _ in range(720)]
            groups=groups_for_record(record,r)
            x=selected[r['id']]
            writers['tokens'].put(token_rows(r,x,record))
            for last,suffix in [(False,''),(True,'_last')]:
                singles=list(scored(r,x,groups,last))
                doubled=list(pairs(singles))
                # Per recording 32 main x 13, 16 copy x 7, 16 no images x 4.
                assert len(singles)==592 and len(doubled)==296
                writers['routes'+suffix].put(singles);writers['pairs'+suffix].put(doubled)
        assert not f.readline()
    out={k:w.n for k,w in writers.items()}
    for w in writers.values():w.close()
    print(out,flush=True)
if __name__=='__main__':main()
