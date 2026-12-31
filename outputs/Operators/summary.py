"""Descriptive diagnostics. One vote per specified pair within a table. No significance selection."""
from collections import Counter,defaultdict
from itertools import groupby,product
import csv,sys
from pathlib import Path
from panel import load,read,table,write
from questions import FIELDS,OPS
from inference import MAIN,MEASURES,match_table,blocks,contrast,pairs_for
def scopes(r):
    if r['wording'] in MAIN:
        yield 'main'
        yield r['wording']
        yield r['play']
        if r['book']in ('A','B'):
            yield 'map_'+r['book']
            if r['wording']=='short':yield 'short_'+r['book']
    else:
        yield r['wording']
        if r['wording']=='copy':yield 'copy_'+r['book']
def collect(items,pair=False):
    stats=defaultdict(Counter);strict=defaultdict(lambda:defaultdict(Counter))
    for x in items:
        isprog=x['method']!='direct'
        hit=int(x['answer_ok'])
        q,o,exact=[int(x[f]or 0)for f in ('quantity_ok','comparison_ok','exact')]
        for mode in scopes(x):
            for field in (x['field'],'all'):
                k=(mode,field,x['method'])
                c=stats[k];c['n']+=1;c['right']+=hit
                if isprog:
                    c['q']+=q;c['op']+=o;c['exact']+=exact;c['accidental']+=hit-exact
                    c['quantity_only']+=q-exact;c['comparison_only']+=o-exact;c['neither']+=1-q-o+exact
                    assert hit-exact==int(x['accidental'])
                if pair:
                    v=strict[k][x['id']];v['n']+=1;v['right']+=hit;v['exact']+=exact
                    c['same_event']+=int(x['different_answers']=='0')
    results=[];alltests=[]
    for (scope,field,method),c in sorted(stats.items()):
        lead=dict(scope=scope,field=field,method=method)
        program=method!='direct'
        t=dict(lead,n=c['n'],right=c['right'],right_pct=100*c['right']/c['n'])
        for col in ['q','op','exact','accidental','quantity_only','comparison_only','neither']:
            t[col]=c[col]if program else ''
        t['exact_pct']=100*c['exact']/c['n']if program else ''
        if pair:
            t['same_event']=c['same_event']
            v=strict[scope,field,method]
            assert len(v)==256 and len(set(x['n']for x in v.values()))==1
            alltests.append(dict(lead,recordings=len(v),required_pairs=next(iter(v.values()))['n'],
                answers=sum(x['right']==x['n']for x in v.values()),exact=sum(x['exact']==x['n']for x in v.values())if program else ''))
        results.append(t)
    return results,alltests
def summarize_pairs(data,last):
    tag='_last'if last else''
    results,strict=collect(data,True)
    table('results'+tag+'.csv',results);table('strict'+tag+'.csv',strict)
    # Descriptive, matched alternatives. A suffix represents which separate mapping was used for consensus.
    wide=match_table(data)
    listing=sorted(set((x['id'],x['cell'])for x in data))
    ix=blocks(listing)
    other=[]
    for a,b,form in [('joint','marginal',None),('separate','combined','A'),('separate','combined','B'),
                     ('q_first','q_tree',None),('o_first','o_tree',None),('plain','q_tree',None),('plain','o_tree',None),
                     ('q_first','o_first',None),('direct','plain',None),('direct','q_first',None),('direct','o_first',None),
                     ('direct','combined',None),('separate','plain','A'),('joint','q_first','A'),('joint','o_first','A')]:
        for scope in ('all',*FIELDS):
            part=list(pairs_for(wide,a,b,scope,form))
            for j in (MEASURES if a!='direct'else ['answer_ok']):
                d=contrast(part,j,ix);d.pop('p')
                other.append(dict(base=a,alternative=b,mapping=form or '',scope=scope,**d))
    table('secondary'+tag+'.csv',other)
def polarity(singles):
    summaries=defaultdict(Counter);freq=Counter();conflicts=defaultdict(Counter)
    for x in singles:
        if x['method']=='direct':continue
        target=x['field'];gold=x['operator'];f=x['quantity'];o=x['comparison']
        ok=int(x['answer_ok']);exact=int(x['exact'])
        for scope in ([x['wording'],'main']if x['wording']in MAIN else [x['wording']]):
            k=(scope,x['method'],target,gold)
            c=summaries[k];c.update(n=1,right=ok,exact=exact,comparison_ok=int(o==gold),quantity_ok=int(f==target),
                        accidental=ok-exact,both_wrong=int(f!=target and o!=gold),cancellation=int(f!=target and o!=gold and ok))
            c['selected_'+f]+=1;c['selected_'+o]+=1
            # Only these diagnostic checks see a true component. If quantity is corrected,
            # a correct operator is necessary and sufficient because no true ties exist.
            c['supply_quantity']+=int(o==gold)
            c['supply_comparison']+=1-int(x['conflict_'+f])
            c['quantity_fixes']+=int(o==gold and not ok);c['quantity_losses']+=int(o!=gold and ok)
            c['comparison_fixes']+=int(x['conflict_'+f]=='0' and not ok);c['comparison_losses']+=int(x['conflict_'+f]=='1' and ok)
            freq[k+(f,o,ok)]+=1
    cols='n right exact comparison_ok quantity_ok accidental both_wrong cancellation supply_quantity supply_comparison quantity_fixes quantity_losses comparison_fixes comparison_losses'.split()+['selected_'+v for v in (*FIELDS,*OPS)]
    table('polarity.csv',[dict(scope=k[0],method=k[1],target=k[2],request=k[3],**{col:c[col]for col in cols})for k,c in sorted(summaries.items())])
    table('confusion.csv',[dict(scope=k[0],method=k[1],target=k[2],request=k[3],chosen_quantity=k[4],chosen_comparison=k[5],right=k[6],n=n)for k,n in sorted(freq.items())])
def conflict_splits(pairs):
    s=defaultdict(Counter)
    for r in pairs:
        if r['wording']not in MAIN or r['field']!='start':continue
        cond={v:int(r['conflict_'+v])for v in ('length','end','count')}
        pattern=''.join('-'if d else'+'for d in cond.values())
        for var,val in list(cond.items())+[('length_end_count',pattern)]:
            for scope in ['main',r['wording']]:
                c=s[scope,r['method'],var,str(val)]
                c.update(n=1,right=int(r['answer_ok']),exact=int(r['exact']or 0),incidental=int(r['accidental']or 0))
    rows=[]
    for (scope,method,var,val),c in sorted(s.items()):
        rows.append(dict(scope=scope,method=method,split=var,value=val,pairs=c['n'],answers=c['right'],exact=c['exact']if method!='direct'else'',
                         accidental=c['incidental']if method!='direct'else''))
    table('conflict.csv',rows)
def main():
    for last in [False,True]:
        rows=read('pairs_last.csv'if last else 'pairs.csv');summarize_pairs(rows,last)
        if not last:conflict_splits(rows)
        del rows
    def stream():
        with Path('routes.csv').open(encoding='utf8',newline='')as f:yield from csv.DictReader(f)
    z,_=collect(stream());table('singles.csv',z);polarity(stream())
    print('Summarized primary and descriptive routes, opposite pairs and strict checks.')
if __name__=='__main__':main()
