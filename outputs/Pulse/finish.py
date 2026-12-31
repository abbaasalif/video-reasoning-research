from score import *
def results(dx,ms):
    clips=[];stability=[];obj={};excluded=[];groups=[]
    measured={x['clip']:x for x in rows('tracking')if x['mode']=='dino'}
    for k,v in bank.items():
        l=labels[k]
        answers={t:[dx[t,k,a]['prediction'] or '?'for a in arms]for t in ms}
        r=load('records/'+k+'.json')
        p=r['modes']['dino']
        n={a:sum(dx[t,k,a]['correct']for t in ms)for a in arms}
        dif=[dx[t,k,'burst']['change_vs_previous']for t in ms]
        times=dict(zip(r['frame'],r['seconds']))
        def at(i):return times.get(i,i/v['fps'])
        quality={a:dict(max_gap=round(max(np.diff(list(map(at,ids)))),3),overlap_previous=len(set(ids)&set(v['picks']['previous'])),overlap_dino=len(set(ids)&set(v['picks']['dino'])))for a,ids in v['picks'].items()}
        clips.append(dict(clip=k,family=l['family'],camera=l['camera'],answer=l['answer'],**n,delta=n['burst']-n['previous'],gains=dif.count(1),losses=dif.count(-1),same=sum(len(set(x))==1 for x in answers.values()),
              **quality['burst'],observations=len(r['frame']),ids=len(p['tracks']),relinks=len(p['events']),longest=max([0]+[e['gap']for e in p['events']])))
        boxes={f:[] for f in p['frame']}
        for i,tr in enumerate(p['tracks']):
            for f,t,*b in tr:boxes[f].append([i,*[q for q in b]])
        events=sorted(p['events'],key=lambda x:-x['gap'])[:20]
        obj[k]=dict(actions=load('intervals.json')[k],**{n:v[n]for n in ['n','fps','picks','panels','file']},family=l['family'],question=l['question'],truth=l['answer'],predictions=answers,
            camera=l['camera'],source=l['source'],quality=quality,boxes=boxes,events=events,metrics=measured[k],seconds=r['seconds'],frames=r['frame'],anchors=r['anchors'],bursts=r['bursts'],obs=p['frame'],
            signals={a:t['weights']for a,t in r['modes'].items()},candidates=r['points'])
    dump('clips',clips)
    rng=np.random.default_rng(701)
    for part,models_in in [('all',ms),('hosted',ms[:6]),('open',ms[6:])]+[(m,[m])for m in ms]:
        if not models_in:continue
        tests=[(t,k)for k in labels for t in models_in]
        patterns=[[dx[t,k,a]['prediction']for a in arms]for t,k in tests]
        stability.append(dict(group=part,n=len(tests),same=sum(len(set(x))==1 and all(x) for x in patterns),changed_previous=sum(x[2]!=x[-1] for x in patterns),**{s:sum(x[-1]==s for x in patterns)for s in 'ABC'}))
        for f in families:
            eligible=[(t,k)for t,k in tests if labels[k]['family']!=f]
            n={a:sum(dx[t,k,a]['correct']for t,k in eligible)for a in arms}
            excluded.append(dict(group=part,omitted=f,n=len(eligible),**n,delta_pp=round(100*(n['burst']-n['previous'])/len(eligible),2)))
        for cam in ('moving','stationary'):
            ks=[k for f in families for k,v in labels.items()if v['family']==f and v['camera']==cam]
            assert len(ks)==24
            draws=(rng.integers(0,3,(20000,8,3))+3*np.arange(8)[None,:,None]).reshape(20000,-1)
            n={a:sum(dx[t,k,a]['correct']for k in ks for t in models_in)for a in arms}
            for base in ['previous','dino','motion','uniform','raw']:
                changes=np.array([[dx[m,k,'burst']['change_vs_'+base]for m in models_in]for k in ks])
                ci=np.percentile(changes.mean(1)[draws].mean(1)*100,[2.5,97.5])
                groups.append(dict(group=part,camera=cam,baseline=base,n=changes.size,**n,gains=int((changes>0).sum()),losses=int((changes<0).sum()),delta=round(changes.mean()*100,2),low=round(ci[0],2),high=round(ci[1],2)))
    dump('excluded',excluded);dump('stability',stability);dump('subgroups',groups)
    data=dict(clips=obj,models={m:models[m]for m in ms},arms=arms,summary=rows('scores'),paired=rows('paired'))
    Path('data.js').write_text('const study='+json.dumps(data,separators=(',',':'))+';\n')
if __name__=='__main__':
    complete=tags[:6] if '--hosted' in sys.argv else tags
    results(summarize(complete),complete)
