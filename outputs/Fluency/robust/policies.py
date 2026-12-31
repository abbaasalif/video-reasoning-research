"""Compose predictions from saved model calls without looking at the reference field or comparison."""
from responses import read_reply
def unpack(a):
    return a or (None,None)
def limited(r,last=False):
    sc=r['scores']
    best=max(sc);i=next(i for i in (reversed(range(len(sc)))if last else range(len(sc)))if sc[i]==best)
    return r['options'][i].strip()
def routes(group,ids,fmt,strict=False):
    """Each result = (method, quantity, comparison, direct ID, raw slots)."""
    def val(k):return read_reply(group[k],ids,strict)
    def route(name,a,b,*keys):return name,a,b,None,[group[k]['slot']for k in keys if k]
    if fmt=='id':
        yield 'direct',None,None,val('direct'),[group['direct']['slot']]
        return
    if fmt=='legacy':
        for suffix,reverse in [('first',False),('last',True)]:
            def choose(k):return limited(group[k],reverse)
            o,j=choose('word_o'),choose('o_first')
            yield route(suffix+'_independent',choose('word_q'),o,'word_o','word_q')
            yield route(suffix+'_conditional',choose('given_'+o),o,'word_o','given_'+o)
            yield route(suffix+'_joint',choose('given_'+j),j,'o_first','given_'+j)
        o=val('word_o')
        yield route('free_independent',val('word_q'),o,'word_o','word_q')
        key='given_'+o if o else None
        yield route('free_conditional',unpack(val(key))[0]if key else None,o,'word_o',key)
        qj,oj=unpack(val('o_first'))
        yield route('free_joint',qj,oj,'o_first')
        return
    o=val('order')
    yield route('independent',val('amount'),o,'order','amount')
    q=unpack(val(o))[0]if o else None
    yield route('conditional',q,o,'order',o)
    qj,oj=unpack(val('joint'))
    yield route('joint',qj,oj,'joint')
    if 'ask_min'in group:
        k='ask_'+o if o else None
        yield route('followup',val(k) if k else None,o,'order',k)
def groups(rows):
    by={}
    for i,r in enumerate(rows):
        assert r['slot']==i
        part=r['key'][-1]
        bucket=by.setdefault(tuple(r['key'][:-1]),{})
        assert part not in bucket
        bucket[part]=r
    return by
