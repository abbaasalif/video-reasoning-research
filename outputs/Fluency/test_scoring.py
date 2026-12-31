"""Deterministic unit tests with miniature response examples. No evaluation predictions written."""
from collections import Counter
from itertools import product
from math import isclose
from responses import checks
from policies import routes
from questions import OPS,FIELDS,BIGGER,NAMES,CORE,FOLLOW,LEGACY,plan,expected,build
from score import evaluate,pair_rows
from inference import flips,adjust,contrast
from panel import load
from references import labeled
def example(x,fmt,mode):
    args=x
    q,o,part=args[3],args[4],args[6]
    if part in ('amount','ask_min','ask_max'):return NAMES[q]
    if part=='order':return BIGGER[o]
    if part=='joint':return BIGGER[o]+' '+NAMES[q]
    if part in OPS:return ' '+NAMES[q]
    if part=='word_o':return o
    if part=='word_q':return q
    if part=='o_first':return o+' '+q
    if part.startswith('given_'):return ' '+q
    raise ValueError(args)
def run():
    checks()
    sample=load('assignment.json')[16]
    x=load('selected.json')[sample['id']]
    sample.update(frames=x['metadata']['num_frames'],sheet='test',other='unrelated')
    ref={play:labeled(x,sample,play=='reverse')for play in ('forward','reverse')}
    for tag in ['qwen','smol']:
        for fmt in ('phrase','sentence'):
            schedule=list(plan(tag,'test',fmt));assert len(set(schedule))==expected(tag,'test')
            rows=[];bucket=None
            for ix,args in enumerate(schedule):
                media,play,w,q,o,style,part=args
                body,pfx,opts=build(sample,args)
                label=max(ref[play],key=lambda k:ref[play][k][q])if o=='max'else min(ref[play],key=lambda k:ref[play][k][q])
                ans=label if style=='id'else example(args,fmt,None)
                if style=='sentence':
                    if not pfx:ans='Use the '+ans+(' value'if part=='order'else '')
                    ans+='.'
                scores=[2.0 if word.strip()in(q,o) else 1.0 for word in opts]
                rows.append(dict(key=list(args),slot=ix,prefix=pfx,options=opts,scores=scores,stop='eos',reply=ans,generated=[42],tokens=77))
            rec=dict(rows=rows,tag=tag)
            pairs=list(pair_rows(evaluate(sample,rec,ref,x['cell'])))
            assert all(r['answer_ok']==1 and r['exact']in (1,'')for r in pairs)
            assert sum(1 for r in pairs if r['method']=='conditional'and r['media']=='matched'and r['field']=='start'and r['parser']=='main'and r['family']=='natural')==6
            slots={z['key'][-1]:z for z in rows[:7]}
            assert set(slots)==set(CORE+FOLLOW)
            slots['min']['reply']=' count.'
            arms={k:(q,o)for k,q,o,d,s in routes(slots,(),fmt)}
            assert arms['independent']==arms['joint']==('start','min')and arms['conditional']==('count','min')
            slots['order']['stop']='cap'
            arms={k:(q,o)for k,q,o,d,s in routes(slots,(),fmt)}
            assert arms['conditional']==(None,None)and arms['independent']==('start',None)
            assert arms['joint']==('start','min')
            slots['order'].update(stop='eos',reply='larger')
            assert next(t for t in routes(slots,(),fmt)if t[0]=='conditional')[1:3]==('start','max')
    for v in [[0],[1,-1,2,3,-1,0],[-2,2,-3,2,-4,-5,0,4,2]]:
        assert flips(v)==sum(abs(sum(t*k for t,k in zip(seq,v)))>=abs(sum(v)) for seq in product([-1,1],repeat=len(v)))/2**len(v)
    scores=[dict(p=v,delta_pp=6,lo=.01,hi=12)for v in [.03,.16,.009,.02]]
    adjust(scores)
    assert all(isclose(d['holm'],r)for d,r in zip(scores,[.06,.16,.036,.06]))
    pair=[(('v1','s'),(1,),(1,)),(('v1','s'),(1,),(0,)),(('v2','s'),(0,),(1,)),(('v2','s'),(1,),(1,))]
    assert contrast(pair,0,True)['fixed']==1 and contrast(pair,0,True)['lost']==1
    print('Independent, joint, conditional, direct, constraints, invalid replies and statistical tests passed.')
if __name__=='__main__':run()
