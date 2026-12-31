"""Offline unit tests with constructed logits. No test predictions are written."""
from score import *
from decode import components,branches
from questions import PROGRAMS
from itertools import product
def test_record(j=0):
    if Path('inputs.json').exists():
        r=load('inputs.json')[j]
    else:
        r=load('assignment.json')[j]
        r['frames']=load('selected.json')[r['id']]['metadata']['num_frames']
        r['sheet']='unit'
    return r,load('selected.json')[r['id']]
def constructed(r,selected,policy):
    out=[]
    for slot,args in enumerate(schedule()):
        play,wording,q,o,book,part=args
        body,toks=prompt(r,*args)
        q1,o1=policy(q,o)
        if part=='direct':want=winner(labeled(selected,r,play=='reverse'),q1,o1)
        elif part=='program':want=q1+' '+o1
        elif part in ('quantity','word_q','q_first','given_min','given_max'):want=q1
        else:want=o1
        if part.startswith('given_'):want=' '+want
        if book!='words':want=r['menus'][book][part][want]
        assert want in toks
        out.append(dict(id=r['id'],sheet=r['sheet'],key=list(args),options=toks,slot=slot,logits=[10. if t==want else -1. for t in toks],top_text=want,choice=want,tokens=800))
    return out
def check():
    r,x=test_record()
    for policy,idx in [(lambda q,o:(q,o),0),(lambda q,o:(q,'min'if o=='max'else'max'),1),(lambda q,o:('length',o),2)]:
        raw=constructed(r,x,policy)
        tokens=list(token_rows(r,x,raw))
        assert len(tokens)==720
        if idx==0:assert all(k['correct']and not k['tie']for k in tokens)
        groups=groups_for_record(raw,r)
        for last in (False,True):
            rows=list(scored(r,x,groups,last))
            doubled=list(pairs(rows))
            assert len(rows)==592 and len(doubled)==296
            assert all(int(u['evaluations'])==len(u['slots'].split())for u in rows)
            for a in doubled:
                if idx==0:assert a['answer_ok']==1 and a['exact']in (1,'')and a['accidental']in (0,'')
                if idx==1:assert a['answer_ok']==0 and a['exact']in (0,'')and a['accidental']in (0,'')
                if idx==2 and a['method']!='direct':
                    assert a['exact']==int(a['field']=='length') and a['answer_ok']==1-a['conflict_length']
                    assert a['accidental']==a['answer_ok']-a['exact']
        if idx==0:
            for d in raw:d['logits']=[1.]*len(d['options'])
            groups=groups_for_record(raw,r)
            first=list(scored(r,x,groups));last=list(scored(r,x,groups,True))
            assert all(a['answer']!=b['answer']if a['method']=='direct'else(a['quantity'],a['comparison'])!=(b['quantity'],b['comparison'])for a,b in zip(first,last))
    for k in ('min','max'):
        a,b=r['pair'];data=facts(r,'forward')
        assert compare(data,'start',k,a,a)=='INVALID'and compare(data,'never',k,a,b)=='INVALID'
        assert compare({a:{'n':1},b:{'n':1}},'n',k,a,b)=='X'
    # A large leading component can have a diffuse continuation distribution.
    probes={'q_first':dict(options=['start','end','length','count'],logits=[.1,0,-8,-8])}
    for m in FIELDS:probes['given_'+m]=dict(options=[' min',' max'],logits=[0,5 if m=='end'else 0])
    u,v,w=branches(probes,True)
    assert best(u)=='start'and best(w)=='end max'
    p={k:0. for k in PROGRAMS};p.update({'end min':4.2,'start min':4.1,'start max':4.1})
    assert best(p)=='end min'and best(components(p)[0])=='start'
    print('Constructed tests passed for all routes, both tie rules, coincidental winners and both trees.')
def design():
    items=load('assignment.json');d=load('selected.json')
    seen=Counter();opposed=Counter();pos=Counter();tokens=Counter()
    for r in items:
        k=r['id'];x=d[k];cell=x['cell']
        r.update(frames=x['metadata']['num_frames'])
        for book in 'AB':
            for stage,menu in r['menus'][book].items():
                for ix,(value,letter)in enumerate(menu.items()):
                    tokens[cell,stage,book,value,letter]+=1;pos[cell,stage,book,value,len(menu),ix]+=1
                    assert r['menus']['A'][stage][value]!=r['menus']['B'][stage][value]
        for play in ('forward','reverse'):
            vals=labeled(x,r,play=='reverse')
            assert facts(r,play)==vals
            for m,o in product(FIELDS,OPS):
                seen[play,m,o,sorted(r['pair']).index(winner(vals,m,o))]+=1
                for n in FIELDS:
                    if m!=n:opposed[play,m,o,n]+=int(winner(vals,m,o)!=winner(vals,n,o))
    assert set(seen.values())==set(opposed.values())=={128}
    assert set(tokens.values())=={4}and all(c[-2]*n==32 for c,n in pos.items())
    print('Balanced mappings',len(tokens),len(pos),'Checks of supplied IDs and conflicts',len(seen),len(opposed))
if __name__=='__main__':design();check()
