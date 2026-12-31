"""Build the offline viewer and comparison diagnostics."""
from score import *
def view():
    rr=json.loads(Path('viewer.json').read_text())
    group={t:'open' if t in tags[6:] else 'hosted' for t in tags}
    j=json.dumps(dict(names=names,group=group,rows=rr),ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
    html=Path('template.html').read_text(encoding='utf-8-sig').replace('__DATA__',j)
    Path('Study.html').write_text(html,encoding='utf8')
    return rr
def diagnostics(rr):
    summary=[];position=[];clip=[];bias=[];criteria=[]
    for tag in tags+['hosted','open','all']:
        members=[tag] if tag in tags else tags[:6] if tag=='hosted' else tags[6:] if tag=='open' else tags
        selected=[r for r in rr if r['model'] in members]
        if not selected:continue
        for a in arms:
            sub=[r for r in selected if r['arm']==a]
            byposition=[]
            for g in ['Left','Center','Right']:
                gg=[r for r in sub if r['truth']==g]
                byposition.append(sum(x['correct'] for x in gg)/len(gg))
                pc=Counter(r['prediction'] for r in gg)
                position.append(dict(model=tag,arm=a,truth=g,n=len(gg),left=pc['Left'],center=pc['Center'],right=pc['Right'],invalid=pc['Invalid'],accuracy=round(100*byposition[-1],2)))
            mv=Counter(r['prediction'] for r in sub).most_common(1)[0]
            lt=Counter(r['letter'] for r in sub).most_common(1)[0]
            ac=Counter(r['choices'] for r in sub).most_common(1)[0]
            bias.append(dict(model=tag,arm=a,n=len(sub),position_balanced_pct=round(100*statistics.mean(byposition),2),most_position=mv[0],times_position=mv[1],most_letter=lt[0],times_letter=lt[1],most_actions=ac[0],times_actions=ac[1] if ac[0] else ''))
            if tag in tags:continue
            for key in sorted(set(r['clip'] for r in sub)):
                s=[r for r in sub if r['clip']==key]
                clip.append(dict(group=tag,arm=a,clip=key,truth=s[0]['truth'],correct=sum(r['correct'] for r in s),n=len(s),lost_trials=sum(r['lost']>0 for r in s),repeated=sum(r['duplicate'] for r in s)))
            for issue,fn in [('all',lambda r:True),('duplicate',lambda r:r['duplicate']),('any_flow',lambda r:r['flow']),('track_lost',lambda r:r['lost']),('flow_no_loss',lambda r:r['flow'] and not r['lost']),('distinct_windows_only',lambda r:bool(r['choices']) and not r['flow'] and not r['duplicate']),('real',lambda r:r['scene']=='real'),('rotation',lambda r:r['scene']=='rotation'),('ten',lambda r:not r['prior_demo'])]:
                s=[x for x in sub if fn(x)]
                if not s:continue
                hits=sum(x['correct'] for x in s)
                criteria.append(dict(group=tag,arm=a,slice=issue,n=len(s),hits=hits,misses=len(s)-hits,accuracy=round(hits/len(s)*100,2)))
    dump('positions',position);dump('bias',bias);dump('per_clip',clip);dump('diagnostics',criteria)
    for t in tags:
        trials=[r for r in rr if r['model']==t]
        if not trials:continue
        def counts(a):return [r for r in trials if r['arm']==a]
        def total(a):return sum(r['correct'] for r in counts(a))
        def getdiff(a,b):
            fit=lambda a:{r['clip'] for r in counts(a) if r['correct']}
            return sorted(fit(a)-fit(b))
        def short(k):return ('S' if 'rotate' in k else 'R')+k[-2:]
        def fmt(keys):return ' '.join(map(short,keys)) or 'none'
        persistent=[k for k in sorted({r['clip'] for r in trials}) if not any(r['correct'] for r in trials if r['clip']==k)]
        summary.append(dict(model=t,**{a:total(a) for a in arms},rescued=fmt(getdiff('evolve','direct')),regressed=fmt(getdiff('direct','evolve')),always_wrong=fmt(persistent),evolve_wrong=fmt(r['clip'] for r in counts('evolve') if not r['correct'])))
    dump('changes',summary)
    print('Completed',len(summary),'models')
def checks(rr):
    assert len(rr)==len(set((r['model'],r['arm'],r['clip']) for r in rr))
    assert all(len(r['sheets'])=={'direct':1,'tools':3,'memory':4,'evolve':4}[r['arm']] for r in rr)
    for r in rr:
        opts=re.findall(r'\([ABC]\) (Left|Center|Right)',r['question'])
        assert len(opts)==3 and (not r['letter'] or opts[ord(r['letter'])-65]==r['prediction'])
        assert r['correct']==int(r['prediction']==r['truth'])
    print(len(rr),'trials verified')
if __name__=='__main__':
    rows=view();checks(rows);diagnostics(rows)

