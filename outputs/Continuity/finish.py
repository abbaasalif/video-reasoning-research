from score import *
def results(dx,ms):
    clips=[];stability=[];obj={};excluded=[]
    q={(v['clip'],v['method']):v for v in rows('quality')}
    for k,v in bank.items():
        l=labels.get(k,{})
        answers={t:[dx[t,k,a]['prediction'] or '?'for a in arms]for t in ms} if l else {}
        tr=v['trace']
        obj[k]=dict(**{n:v[n]for n in ['n','fps','picks','panels','file']},family=l.get('family',k.rstrip('0123456789')),question=l.get('question',''),truth=l.get('answer',''),predictions=answers,
            signals=tr['signals']['learned'],candidates=tr['candidates'],
            omissions={a:12-len(set(ids)&set(v['picks']['learned'])) for a,ids in tr['omit'].items()},
            quality={a:q[k,a]for a in arms})
        if l:
            n={a:sum(dx[t,k,a]['correct']for t in ms)for a in arms}
            dif=[dx[t,k,'learned']['change_vs_raw']for t in ms]
            clips.append(dict(clip=k,family=l['family'],answer=l['answer'],**n,delta=n['learned']-n['raw'],gains=dif.count(1),losses=dif.count(-1),same=sum(len(set(x))==1 for x in answers.values()),
              overlap_raw=q[k,'learned']['overlap_raw'],gap_s=q[k,'learned']['max_gap'],step_seconds=round((v['n']-1)/(v['fps']*(len(tr['candidates'])-1)),4)))
    dump('clips',clips)
    for part,models_in in [('all',ms),('hosted',ms[:6]),('open',ms[6:])]+[(m,[m])for m in ms]:
        if not models_in:continue
        tests=[(t,k)for k in labels for t in models_in]
        patterns=[[dx[t,k,a]['prediction']for a in arms]for t,k in tests]
        stability.append(dict(group=part,n=len(tests),same=sum(len(set(x))==1 and all(x) for x in patterns),changed_raw=sum(x[1]!=x[-1] for x in patterns),**{s:sum(x[-1]==s for x in patterns)for s in 'ABCD'}))
        for f in families:
            eligible=[(t,k)for t,k in tests if labels[k]['family']!=f]
            n={a:sum(dx[t,k,a]['correct']for t,k in eligible)for a in arms}
            excluded.append(dict(group=part,omitted=f,n=len(eligible),**n,delta_pp=round(100*(n['learned']-n['raw'])/len(eligible),2)))
    dump('excluded',excluded);dump('stability',stability)
    data=dict(clips=obj,models=models,arms=arms,summary=rows('scores'),paired=rows('paired'))
    Path('data.js').write_text('const study='+json.dumps(data)+';\n')
if __name__=='__main__':
    complete=tags[:6] if '--hosted' in sys.argv else tags
    results(summarize(complete),complete)
