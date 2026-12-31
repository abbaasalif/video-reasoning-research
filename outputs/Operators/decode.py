"""Decode all routes from the same saved logits. This module never reads outcomes."""
from math import exp,fsum
from questions import FIELDS,OPS,PROGRAMS,CODE
def best(vals,last=False):
    ks=list(vals)
    if last:ks.reverse()
    return max(ks,key=vals.__getitem__)
def scores(x,menu=None):
    if menu is None:inv={v:v.strip()for v in x['options']}
    else:inv={v:k for k,v in menu.items()}
    assert set(inv)==set(x['options']) and len(inv)==len(x['options'])
    return {inv[t]:s for t,s in zip(x['options'],x['logits'],strict=True)}
def normalize(vals):
    peak=max(vals.values());h={v:exp(s-peak)for v,s in vals.items()};z=fsum(h.values())
    return {v:s/z for v,s in h.items()}
def components(sc):
    p=normalize(sc)
    return [{u:fsum(z for v,z in p.items()if v.split()[j]==u)for u in parts}for j,parts in enumerate([FIELDS,OPS])]
def branches(group,qfirst):
    first='q_first'if qfirst else'o_first'
    root=scores(group[first])
    tail={k:scores(group['given_'+k])for k in root}
    joint={}
    for k,s in normalize(root).items():
        for y,t in normalize(tail[k]).items():
            key=k+' '+y if qfirst else y+' '+k
            joint[key]=s*t
    assert set(joint)==set(PROGRAMS)and abs(fsum(joint.values())-1)<1e-12
    return root,tail,joint
def decode(r,groups,last=False):
    # Each output specifies the method, response book, operation, ID if direct, and used decision slots.
    letters={}
    for book,probes in groups.items():
        def ix(*names):return tuple(probes[n]['slot']for n in names)
        if book in ('A','B'):
            menu=r['menus'][book]
            q,o,p=(scores(probes[stage],menu[stage])for stage in CODE)
            letters[book]=(p,ix('program'))
            yield 'separate',book,best(q,last)+' '+best(o,last),'',ix('quantity','comparison')
            yield 'joint',book,best(p,last),'',ix('program')
            yield 'marginal',book,' '.join(best(v,last)for v in components(p)),'',ix('program')
        else:
            assert book=='words'
            yield 'plain',book,' '.join(best(scores(probes[n]),last)for n in ('word_q','word_o')),'',ix('word_q','word_o')
            if 'direct'not in probes:continue
            yield 'direct',book,'',best(scores(probes['direct']),last),ix('direct')
            for qfirst,key in ((True,'q'),(False,'o')):
                first=key+'_first';root,tail,joint=branches(probes,qfirst)
                a=best(root,last);b=best(tail[a],last)
                program=a+' '+b if qfirst else b+' '+a
                yield first,book,program,'',ix(first,'given_'+a)
                yield key+'_tree',book,best(joint,last),'',ix(first,*('given_'+k for k in root))
    if len(letters)==2:
        (u,a),(v,b)=letters['A'],letters['B']
        yield 'combined','AB',best({k:u[k]+v[k]for k in PROGRAMS},last),'',a+b
