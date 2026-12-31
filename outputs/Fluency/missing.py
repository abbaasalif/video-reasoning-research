"""Descriptive bounds for the unknown decisions behind unparsed natural replies.

Keep valid components fixed. For each missing component consider every legal value.
For the main contrast, require the same interpretation of a shared comparison reply.
An unparseable first comparison makes the conditional arm fail in deployed scoring.
Even when that happens, an optimistic upper bound lets the continuation choose a field.
This is a bound on how much error could be attributed to response interpretation.
"""
from itertools import groupby,product
from collections import Counter,defaultdict
from panel import load,table
from questions import OPS,FIELDS,facts
from score import data
from execute import compare
def outcomes(t,u,source,objective):
    """Return the attainable joint pattern (independent, conditional) on one question."""
    assert t['selected_op']==u['selected_op']
    x=t['selected_field'];y=u['selected_field'];o=t['selected_op']
    def correct(a,b):
        if objective=='exact':return int((a,b)==(t['field'],t['op']))
        return int(compare(facts(source,t['play']),a,b,*source['pair'])==t['expected'])
    pairs={(correct(q,c),correct(m,c))for q,m,c in product([x]if x else FIELDS,[y]if y else FIELDS,[o]if o else OPS)}
    assert pairs
    return pairs
def both(a,b):
    return {(i*k,j*l)for (i,j),(k,l)in product(a,b)}
def run(folder=''):
    src={t['id']:t for t in load('test.json')}
    results=defaultdict(Counter)
    for (tag,k),block in groupby(data(folder+'trials.csv.gz'),key=lambda r:(r['reader'],r['id'])):
        chosen=defaultdict(dict)
        for r in block:
            if r['family']!='natural' or r['parser']!='main'or r['media']!='matched'or r['method']not in('independent','conditional'):continue
            chosen[r['play'],r['wording'],r['field']][r['op'],r['method']]=r
        assert len(chosen)==24
        for (_,_,f),v in chosen.items():
            assert len(v)==4
            good=all(int(x['valid'])for x in v.values())
            for endpoint in ['exact','answer_ok']:
                feasible=[outcomes(v[o,'independent'],v[o,'conditional'],src[k],endpoint)for o in OPS]
                reachable=both(*feasible)
                actual=tuple(min(int(v[o,m][endpoint]) for o in OPS)for m in ('independent','conditional'))
                if good:assert reachable=={actual}
                lower=min(j-i for i,j in reachable);upper=max(j-i for i,j in reachable)
                for field in (f,'all'):
                    d=results[tag,field,endpoint];d['n']+=1;d['valid_both']+=good
                    d['independent']+=actual[0];d['conditional']+=actual[1]
                    d['both_valid_independent']+=int(good)*actual[0];d['both_valid_conditional']+=int(good)*actual[1]
                    d['lower_net']+=lower;d['upper_net']+=upper;d['incomplete_reply_pairs']+=not good
                    d['best_independent']+=max(i for i,j in reachable);d['best_conditional']+=max(j for i,j in reachable)
    rows=[]
    for (tag,f,e),a in sorted(results.items()):
        assert a['n'] in (960,3840)
        rows.append(dict(reader=tag,field=f,endpoint=e,**a,observed_pp=100*(a['conditional']-a['independent'])/a['n'],
            paired_valid_pp=(100*(a['both_valid_conditional']-a['both_valid_independent'])/a['valid_both']) if a['valid_both']else '',
            lower_if_resolved=100*a['lower_net']/a['n'],upper_if_resolved=100*a['upper_net']/a['n']))
    table(folder+'missing.csv',rows)
if __name__=='__main__':
    run();run('robust/')
