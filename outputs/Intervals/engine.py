"""Deterministic temporal operations over events. No model or key dependency."""
import re,math
from dataclasses import dataclass
@dataclass(frozen=True)
class Event:
    name:str
    t:float
    end:float=None
    def __post_init__(self):
        if self.end is None:object.__setattr__(self,'end',self.t)
        if not math.isfinite(self.t) or not math.isfinite(self.end) or self.t>self.end:raise ValueError('invalid interval')
def between(events,left,right):
    if left>=right:raise ValueError('unordered endpoints')
    return sorted((e for e in events if e.t>left and e.end<right),key=lambda e:e.t)
def duration(e):return e.end-e.t
def side(events,anchor,relation):
    if relation=='before':return sorted((e for e in events if e.end<anchor.t),key=lambda e:-e.end)
    if relation=='after':return sorted((e for e in events if e.t>anchor.end),key=lambda e:e.t)
    raise ValueError(relation)
def nth(events,anchor,relation,n=1):
    if n<1:raise ValueError(n)
    choices=side(events,anchor,relation)
    if len(choices)<n:return None
    key=lambda e:e.end if relation=='before' else e.t
    pick=choices[n-1]
    # An ordinal cannot be resolved within a simultaneous group.
    if sum(key(x)==key(pick) for x in choices)>1:return None
    return pick
def before(events,anchor,n=1):return nth(events,anchor,'before',n)
def after(events,anchor,n=1):return nth(events,anchor,'after',n)
def window(center,relation,count=16,length=128):
    # Eight immediate neighbors and the remainder spread across the requested side.
    ordered=side([Event(str(i),i) for i in range(length)],Event('ref',center),relation)
    if len(ordered)<=count:return sorted(x.t for x in ordered)
    near=count//2;far=count-near
    picks=ordered[:near]+[ordered[near+round(j*(len(ordered)-near-1)/max(1,far-1))] for j in range(far)]
    return sorted(x.t for x in picks)
def parse_map(text,k):
    for s in reversed(text.strip().splitlines()):
        s=s.strip().replace('*','').replace('`','')
        if not re.fullmatch(r'[0-9 ,;|\[\]\t]+',s):continue
        vals=list(map(int,re.findall('[0-9]+',s)))
        if len(vals)==k+1 and max(vals)<=32:return vals
    return None
def solve(vals,rel,allowed,start=False):
    if vals is None:return None,'invalid',[]
    if not vals[0] and not start:return None,'no anchor',[]
    anchor=Event('ref',0 if start else vals[0])
    choices=[Event(c,x) for c,x in zip(allowed,vals[1:]) if x]
    ordered=side(choices,anchor,rel)
    pick=nth(choices,anchor,rel)
    if not pick:return None,('tie' if ordered else 'no candidate'),[]
    return pick.name,('unique' if len(ordered)==1 else 'nearest'),[x.name for x in ordered]
def gate(memo,moving=False):
    # Extract measured pixel events only, never the renderer schedule.
    match=re.search(r'Flash candidate frames? (\[[0-9, ]*\]|[0-9]+)',memo)
    flashes=[int(x) for x in re.findall(r'\d+',match[1])] if match else []
    if len(flashes)!=(3 if moving else 1):return '??'
    anchor=Event('white',flashes[len(flashes)//2])
    events=[Event(c,int(x)) for c,group in re.findall(r'([RGBY]) (?:center-line|gate) candidate frames \[([0-9, ]*)\]',memo) for x in re.findall(r'\d+',group)]
    return ''.join(e.name if e else '?' for e in (fn(events,anchor,2 if moving else 1) for fn in (before,after)))
def direction(q):
    v=re.search(r'\b(before|after)\b',q,re.I)
    if not v:raise ValueError(q)
    return v[0].lower()
def decide(answer,location,query):
    vals=parse_map(location,len(query['letters']))
    pred,status,order=solve(vals,query['relation'],query['letters'],query['start'])
    # Original questions may require another kind of reasoning. Abstain from overriding those.
    certified=bool(pred and status=='unique' and query['order_only'])
    fallback=pred if certified or (pred and answer not in query['letters'] and query['order_only']) else answer
    return dict(times=vals,execution=pred or '?',status=status,candidates=order,selective=fallback)
