"""Post hoc comparison of decisions under changes that preserve the required rule.

Added after seeing Qwen primary results. Uses no model or new labels.
The question wording, pictures, or response instructions change in isolation
as far as the available conditions allow. The log and expected ID stay fixed.
"""
from collections import Counter,defaultdict
from itertools import groupby,combinations,product
from panel import table
from score import data
from questions import WORDS,FIELDS,OPS,PLAYS

def records(path):
    for (who,clip),items in groupby(data(path+'trials.csv.gz'),key=lambda z:(z['reader'],z['id'])):
        series={}
        for r in items:
            if r['family']!='natural' or r['method']not in ('independent','conditional','joint')or r['parser']!='main':continue
            k=tuple(r[key]for key in ('method','play','wording','field','op','media'))
            assert k not in series and r['media']in ('matched','other','text')
            series[k]=r
        assert len(series)==(144 if path else 432)
        yield who,clip,series

def comparisons(main,extra,method,play,field,op):
    def find(w,t='matched',d=main):return d[method,play,w,field,op,t]
    for a,b in combinations(WORDS,2):
        yield 'wording',find(a),find(b)
    for w in WORDS:
        first=find(w)
        for name,media in [('swap','other'),('remove','text')]:
            yield name,first,find(w,media)
        yield 'format',first,find(w,d=extra)

def link(r,mode):
    return 'Explore.html#'+'/'.join([r['id'],r['reader'],mode,r['media'],r['play'],r['wording'],r['field'],r['op']])

def compare(r,t):
    assert all(r[k]==t[k]for k in ('reader','id','play','field','op','expected','method'))
    a,b=(int(g['valid']) for g in (r,t))
    if not(a and b):
        yield 'one_unreadable'if a or b else 'both_unreadable'
        return
    yield 'both_readable'
    x,y=[int(g['exact'])for g in (r,t)]
    q=r['selected_field']!=t['selected_field']; o=r['selected_op']!=t['selected_op']
    if q or o:
        yield 'different_rule'
        yield 'both_changed' if q and o else 'quantity_only' if q else 'comparison_only'
        yield 'different_id' if r['answer']!=t['answer']else 'same_id_different_rule'
        yield 'one_correct' if x!=y else 'both_wrong_different_rules'
        assert not(x and y)
    else:
        assert r['answer']==t['answer']and x==y
        yield 'same_correct'if x else 'same_wrong'

def run():
    counts=defaultdict(Counter);examples={};seen=set()
    for (tag,k,main),(who,key,extra)in zip(records(''),records('robust/'),strict=True):
        assert (tag,k)==(who,key) and (tag,k)not in seen
        seen.add((tag,k))
        for method,p,q,o in product(('independent','conditional','joint'),PLAYS,FIELDS,OPS):
            for change,r,t in comparisons(main,extra,method,p,q,o):
                flags=list(compare(r,t))
                for quantity in (q,'all'):
                    for op in (o,'either'):
                        a=counts[tag,method,quantity,op,change]
                        a['n']+=1;a.update(flags)
                if q=='start':
                    for event in ('different_id','same_id_different_rule','one_unreadable','same_wrong'):
                        if event not in flags:continue
                        tok=tag,method,change,event
                        if tok not in examples:
                            examples[tok]=[link(r,'main'),link(t,'extra'if change=='format'else 'main')]
    assert len(seen)==320 and len(counts)==2*3*5*3*4
    out=[]
    fields=('n both_readable one_unreadable both_unreadable same_correct same_wrong different_rule '
            'quantity_only comparison_only both_changed different_id same_id_different_rule '
            'one_correct both_wrong_different_rules').split()
    for key,a in sorted(counts.items()):
        assert a['n']==(1920 if key[3]=='either'else 960)*(4 if key[2]=='all'else 1)
        assert a['n']==a['both_readable']+a['one_unreadable']+a['both_unreadable']
        assert a['both_readable']==a['same_correct']+a['same_wrong']+a['different_rule']
        assert a['different_rule']==a['quantity_only']+a['comparison_only']+a['both_changed']
        assert a['different_rule']==a['different_id']+a['same_id_different_rule']==a['one_correct']+a['both_wrong_different_rules']
        out.append(dict(zip('reader method quantity op change'.split(),key),**{name:a[name]for name in fields}))
    table('stability.csv',out)
    table('stability_examples.csv',[dict(zip('reader method change outcome'.split(),tok),first=pair[0],second=pair[1])for tok,pair in sorted(examples.items())])
    print('Stability on identical logs',len(seen),'reader/recording groups',len(out),'rows',len(examples),'linked comparisons')
if __name__=='__main__':run()
