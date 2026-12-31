"""Sensitivity only. Accept an explicit final option phrase, without scanning intermediate reasoning."""
from score import *
def relaxed(text):
    a=parse(text)
    if a!='?':return a
    s=text.strip().replace('*','').replace(chr(96),'').upper()
    m=re.search(r'\b(?:CORRECT\s+)?(?:OPTION|CHOICE|LETTER|ANSWER)\s*(?:IS|:|=)\s*[: ]*\(?([A-E])\)?[.!\s]*$',s)
    return m[1] if m else '?'
def audit():
    changes=[];sensitivity=[]
    labels={x['id']:x for x in data('labels')}
    for tag in names:
        resp=data('fixed/'+tag)
        if not resp:
            d={(r['id'],r['arm']):r for p in ['runs','control','expanded'] for r in data(p+'/'+tag)}
            resp=list(d.values())
        for stage,arr,lab in [('main',resp,labels),('order',data('direction/'+tag),{r['id']:r for r in data('direction_labels')})]:
            grouped=defaultdict(list)
            for r in arr:
                y=lab[r['id']]
                arm=r['arm'].removeprefix('fixed_')
                s=y.get('source','follow-up')
                first=parse(r['output']);second=relaxed(r['output'])
                if s=='controlled' or stage=='order':
                    if first=='E':first='?'
                    if second=='E':second='?'
                grouped[(s,arm)].append((first,second,y['target']))
                if first!=second:changes.append(dict(tag=tag,id=r['id'],stage=stage,arm=arm,original=first,alternative=second,target=y['target']))
            for (s,a),v in grouped.items():
                sensitivity.append(dict(tag=tag,source=s,arm=a,n=len(v),strict=sum(x==y for x,z,y in v),relaxed=sum(z==y for x,z,y in v),strict_invalid=sum(x=='?' for x,z,y in v),relaxed_invalid=sum(z=='?' for x,z,y in v)))
    table('terminal_changes',changes);table('terminal_sensitivity',sensitivity)
if __name__=='__main__':audit()
