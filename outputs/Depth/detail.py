"""Additional analyses without pooling the follow-up with the main scores."""
from score import *
from build import state,owner,A,K
def overlap_order(log,anchor):
    ref=next(x for x in log['events'] if x[0]==anchor)
    others=[(min(x[1],ref[1])-max(anchor,x[0]),x[0],x[3]) for x in log['events'] if x[0]!=anchor]
    return sorted(((d,t,a) for d,t,a in others if d>0),key=lambda x:(-x[0],x[1]))
def breakdown(tag,primary,follow):
    z={x['id']:x for x in primary+follow};lab={x['id']:x for name in ('labels','stress_labels') for x in data(name)}
    logs={x['key']:x['base'] for x in data('logs')};logs.update({x['key']:x['log'] for x in data('stress_logs')})
    tracks=[];tie=[];refs=[];dist=[]
    for k,l in lab.items():
        if k not in z:continue
        r=z[k];j=l['kind'];log=logs[l['key']]
        if j in ['tie','near','overlap']:
            anchor=l['args'][0] if j=='overlap' else l['details']['reference'][0]
            d=overlap_order(log,anchor)
            assert d[0][2]==l['answer']
            tie.append(dict(tag=tag,id=k,kind=j,anchor=anchor,correct=int(r['hit']),gap=d[0][0]-d[1][0],top=d[0][0],ties=sum(x[0]==d[0][0] for x in d),chose_later_equal=int(not r['hit'] and any(y[0]==d[0][0] and y[2]==r['prediction'] for y in d[1:])),ranked=json.dumps(d)))
        if j in ['invariant','ambiguous']:
            refs.append(dict(tag=tag,id=k,kind=j,source_sender_equal=l['same_sender'],possible=' / '.join(l['possible']),prediction=r['prediction'],status=r['status']))
        if j=='joint':
            p,q=[next(x for x in log['events'] if x[0]==s) for s in l['path']]
            assert state(log,p[0])[p[3]]==l['tracked']
            gold=owner(log,l['tracked'],q[1]);assert gold==r['answer']
            d={a:z[l['key']+'-'+a]['prediction'] for a in ['joint','times','states','both']}
            tracks.append(dict(tag=tag,key=l['key'],size=l['size'],p_start=p[0],p_sender=p[3],q_start=q[0],q_end=q[1],key_color=l['tracked'],handoffs=len(l['transfers']),owner_at_q_start=owner(log,l['tracked'],q[0]),owner_at_q_end=gold,**d))
    for sub,y in [('core',[x for x in primary if x['primary']]),('reference',[x for x in primary if x['kind'] in ('ambiguous','invariant')]),('follow',follow)]:
        if y:
            dist.append(dict(tag=tag,subset=sub,n=len(y),**{a:sum(x['choice']==a for x in y) for a in 'ABCDE'},invalid=sum(x['choice']=='-' for x in y),undetermined=sum(x['prediction']=='?' for x in y),literal=sum(x['literal'] for x in y)))
    return tracks,tie,refs,dist
def main():
    lab={x['id']:x for name in ('labels','stress_labels') for x in data(name)}
    req={x['id']:x for name in ('requests','stress_jobs') for x in data(name)}
    assert len(req)==len(lab)==840
    tracks=[];ties=[];refs=[];dist=[];fs=[];ff=[];flat=[];follow=[];coverage=[];sensitivity=[];rr=[];usage=[]
    for tag in names:
        a,b,c=[data(d+'/'+tag) for d in ['runs','stress','retries']]
        first=a+b
        assert len(first)==len({r['id'] for r in first})
        assert len(c)==len({r['id'] for r in c})
        for x in first+c:
            assert all(x[k]==v for k,v in req[x['id']].items())
        cut={x['id'] for x in first if x['stop'] in ('MAX_TOKENS','max_tokens','incomplete')}
        retry={x['id']:x for x in c};assert retry.keys()<=cut
        coverage.append(dict(tag=tag,model=a[0]['model'] if a else names[tag],main=len(a),stress=len(b),unique=len(first),planned=840,cutoffs=len(cut),retried=len(c),complete=int(len(first)==840)))
        for name,rows in [('main',a),('followup',b),('retries',c)]:
            if not rows:continue
            usage.append(dict(tag=tag,stage=name,n=len(rows),model=rows[0]['model'],stops=json.dumps(Counter(x['stop'] for x in rows)),inputs=sum(r.get('input_tokens',r.get('usage',{}).get('input_tokens',r.get('usage',{}).get('promptTokenCount',0))) for r in rows),outputs=sum(r.get('output_tokens',r.get('usage',{}).get('output_tokens',r.get('usage',{}).get('candidatesTokenCount',0)))+r.get('usage',{}).get('thoughtsTokenCount',0) for r in rows),first=min(r['utc'] for r in rows),last=max(r['utc'] for r in rows)))
        if len(a)!=720 or len(b)!=120:continue
        assert len({x['model'] for x in first+c})==1
        primary=[];extra=[]
        for raw in first:
            l=lab[raw['id']]
            r=dict(tag=tag,**dec(raw,l))
            again=retry.get(raw['id'])
            alt=dec(again,l) if again else r
            r.update(retried=int(again is not None),long_pred=alt['prediction'],long_hit=alt['hit'],long_stop=alt['stop'])
            if again:rr.append(r)
            (primary if l['size']<192 else extra).append(r)
        flat.extend(primary+extra);follow.extend(extra)
        t,u,v,w=breakdown(tag,primary,extra);tracks+=t;ties+=u;refs+=v;dist+=w
        for k,y in [('primary',[x for x in primary if x['primary']]),*group(primary+extra,'kind').items()]:
            sensitivity.append(dict(tag=tag,task=k,n=len(y),first=sum(x['hit'] for x in y),longer=sum(x['long_hit'] for x in y),cutoffs=sum(x['retried'] for x in y),invalid=sum(x['choice']=='-' for x in y),invalid_after=sum(x['long_pred']=='-' for x in y)))
    for tag,v in group(follow,'tag').items():
        zz=group(v,'kind');p={(x['world'],x['kind']):x for x in v}
        for k,g in zz.items():fs.append(stats(tag,k,g))
        for k in ['tie','near','union','live','blocks']:
            assert len(zz[k])==24
        ff.append(pair(tag,'live_blocks',[(x,p[x['world'],'blocks']) for x in zz['live']]))
        print(tag,*(sum(x['hit'] for x in zz[k]) for k in ['tie','near','union','live','blocks']),'invalid',sum(x['choice']=='-' for x in v))
    for n,rows in [('tracks',tracks),('overlaps',ties),('references',refs),('distributions',dist),('stress_scores',fs),('stress_effects',ff),('all_trials',flat),('failures',[x for x in flat if not x['hit']]),('completion',coverage),('budget',sensitivity),('cutoffs',rr),('all_usage',usage)]:table(n,rows)
if __name__=='__main__':main()
