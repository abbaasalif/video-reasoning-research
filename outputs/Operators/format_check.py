"""Descriptive audit of the highest-scoring unrestricted token, added after the primary analysis.
Does not infer a free-form answer. For a path to be top at all steps every scored token must
be the observed argmax under its actual prefix. No unseen continuation is imputed."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import groupby
import json,csv,math
from panel import load,read,table
from questions import OPS,schedule
TESTS=['plain','q_first','o_first','separate','joint','direct']
NATURAL=['short','alternate']
def grouped(path):
    with Path(path).open(encoding='utf8',newline='')as f:
        for name,items in groupby(csv.DictReader(f),key=lambda row:row['id']):
            yield name,list(items)
def tally(t,x):
    token=x['top_text']
    high=max(x['logits'])
    top=x['top_logit']
    supported=token in x['options']
    chosen=x['choice']
    assert high<=top
    if high==top:t['tied_or_best']+=1
    t['n']+=1
    t['top_allowed']+=int(supported)
    t['agrees']+=int(token==chosen)
    t['strictly_below']+=int(top>high)
    t['gap_sum']+=float(top-high)
def summarize():
    by_token=Counter();summary=defaultdict(Counter);calls=defaultdict(Counter)
    subsets=defaultdict(Counter);seen=0
    with Path('predictions.jsonl').open(encoding='utf8')as stream:
        for item,(k,rows)in zip(load('inputs.json'),grouped('pairs.csv'),strict=True):
            assert item['id']==k
            raw=[]
            for i,key in enumerate(schedule()):
                x=json.loads(next(stream))
                assert x['id']==k and x['slot']==i and tuple(x['key'])==key
                raw.append(x);_,w,f,o,b,part=key
                for scope in ([w,'main']if w in NATURAL else[w]):
                    tally(summary[scope,part],x)
                    by_token[scope,part,x['top_id'],json.dumps(x['top_text'],ensure_ascii=True),int(x['top_text']in x['options'])]+=1
                seen+=1
            matrix={}
            for row in rows:
                method=row['method'];w=row['wording'];field=row['field']
                if method not in TESTS:continue
                slots=[int(v)for op in OPS for v in row[op+'_slots'].split()]
                assert len(slots)==len(set(slots))==(2 if method in ['direct','joint']else 4)
                box=[raw[t]for t in slots]
                eq=all(x['top_text']==x['choice']for x in box)
                legal=all(x['top_text']in x['options']for x in box)
                tied=any(x['logits'].count(max(x['logits']))>1 for x in box)
                assert not eq or legal
                for scope in ([w,'main']if w in NATURAL else[w]):
                    for f in [field,'all']:
                        c=calls[scope,method,f]
                        c.update(n=1,allowed=int(legal),same=int(eq),any_tie=int(tied),
                           on_menu_right=int(eq)*int(row['answer_ok']),on_menu_exact=int(eq)*int(row['exact']or 0))
                if method not in ('joint','separate'):continue
                matrix.setdefault((row['play'],w,field,row['book']),{})[method]=row,eq,legal,tied
            assert len(matrix)==56
            for (_,w,q,_),out in matrix.items():
                (a,ea,la,ta),(b,eb,lb,tb)=out['separate'],out['joint']
                cuts={'all':True,'allowed':la and lb,'agrees':ea and eb,'no_ties':not ta and not tb,'agrees_no_ties':ea and eb and not ta and not tb}
                for scope in ([w,'main']if w in NATURAL else[w]):
                    for field in [q,'all']:
                        for label,keep in cuts.items():
                            for measure in ('exact','answer_ok'):
                                c=subsets[scope,field,label,measure]
                                i,j=int(a[measure]),int(b[measure])
                                c.update(total=1,n=int(keep),separate=i*keep,joint=j*keep,fix=int(keep and j and not i),loss=int(keep and i and not j))
        assert seen==184320 and not stream.readline()
    top=[]
    for key,c in sorted(summary.items()):
        assert c['n']==c['tied_or_best']+c['strictly_below']
        assert c['agrees']<=c['top_allowed']<=c['tied_or_best']
        top.append(dict(scope=key[0],probe=key[1],n=c['n'],top_allowed=c['top_allowed'],top_same=c['agrees'],
                   below_unrestricted=c['strictly_below'],mean_logit_gap=c['gap_sum']/c['n']))
    ref={(r['scope'],r['probe']):(int(r['n']),int(r['legal']))for r in read('tokens_summary.csv')}
    assert ref=={(r['scope'],r['probe']):(r['n'],r['top_allowed'])for r in top}
    table('format_tokens.csv',top)
    table('top_choices.csv',[dict(scope=w,probe=p,token_id=code,quoted_text=t,allowed=ok,n=n)
        for (w,p,code,t,ok),n in sorted(by_token.items(),key=lambda x:(x[0][:2],-x[1],x[0]))])
    res={(d['scope'],d['method'],d['field']):d for d in read('results.csv')}
    for k,c in calls.items():
        assert int(res[k]['n'])==c['n']and c['same']<=c['allowed']<=c['n']
        if k[1]=='direct':c['on_menu_exact']=''
    table('format_pairs.csv',[dict(scope=w,method=m,field=f,**d)for (w,m,f),d in sorted(calls.items())])
    for (w,f,k,measure),c in subsets.items():
        assert c['joint']-c['separate']==c['fix']-c['loss']
        for method in ['joint','separate']:
            r=res[w,method,f];assert c['total']==int(r['n'])
            if k=='all':assert c[method]==int(r['exact'if measure=='exact'else'right'])
    table('letter_subsets.csv',[dict(scope=w,field=f,subset=k,endpoint=t,**c)for (w,f,k,t),c in sorted(subsets.items())])
    print('Verified top tokens for',seen,'decisions against every core pair.')
if __name__=='__main__':summarize()
