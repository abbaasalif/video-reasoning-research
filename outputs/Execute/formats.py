"""Secondary parsing sensitivity. Accept complete ordered labeled rows, with no inference of missing entries."""
from engine import parse_map,decide
from trial import *
from metrics import csvout
import csv
def normalize(s,letters):
    if parse_map(s,len(letters)) is not None:return s
    clean=s.replace('*','').replace(chr(96),'').strip()
    pieces=re.split(r'\s*(?:\n|,|;)\s*',clean)
    labels=['Reference']+list(letters)
    if len(pieces)!=len(labels):return s
    nums=[]
    for name,item in zip(labels,pieces):
        m=re.fullmatch(name+r'\s*[:.)=-]\s*(\d{1,2})',item,re.I)
        if not m or int(m[1])>32:return s
        nums.append(m[1])
    return ' '.join(nums)
if __name__=='__main__':
    qs={v['id']:v for v in records(Path('queries.jsonl'))}
    rows=list(csv.DictReader(open('decisions.csv',encoding='utf-8-sig')))
    reports=[]
    for tag in sorted(set(r['model'] for r in rows)):
        loc={v['id']:v['output'] for v in records(Path('runs',tag+'.jsonl')) if v['arm']=='locate'}
        parsed={g:normalize(s,next(q['letters'] for q in qs.values() if q['group']==g)) for g,s in loc.items()}
        valid=sum(parse_map(s,len(next(q['letters'] for q in qs.values() if q['group']==g)))!=None for g,s in loc.items())
        extra=sum(parsed[g]!=s for g,s in loc.items())
        z=[r for r in rows if r['model']==tag]
        expanded=[decide(r['direct'],parsed[qs[r['id']]['group']],qs[r['id']]) for r in z]
        reports.append(dict(tag=tag,maps=len(loc),original_valid=valid,recovered=extra,strict_hits=sum(r['strict']==r['target'] for r in z),expanded_hits=sum(d['execution']==r['target'] for d,r in zip(expanded,z)),hybrid_hits=sum(r['hybrid']==r['target'] for r in z),expanded_hybrid_hits=sum((d['execution'] if qs[r['id']]['order_only'] and d['status']=='unique' else r['retry'])==r['target'] for d,r in zip(expanded,z))))
    csvout('formats',reports)
