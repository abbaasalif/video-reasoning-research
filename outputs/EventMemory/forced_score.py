from score import *
def run(tags):
    refs={r['id']:r for r in records(Path('labels.jsonl')) if r['relation']}
    q={(r['id'],r['arm']):r for r in records(Path('extra.jsonl'))}
    usage=[];rows=[];out=[];changes=[]
    for t in tags:
        raw=records(Path('forced',t+'.jsonl'))
        assert len(raw)==len(q)==104 and {(r['id'],r['arm']) for r in raw}==set(q)
        usage.append(dict(model=t,**cost(t,raw)))
        for r in raw:
            i=r['id'];a=r['arm']
            assert all(r[k]==v for k,v in q[i,a].items())
            pred=parse(r['output'])
            hit=pred==refs[i]['target']
            row=dict(model=t,**refs[i],arm=a,prediction=pred,hit=int(hit),result='correct' if hit else 'invalid' if pred not in r['valid'] else 'wrong',reused=0)
            rows.append(row)
            if a=='forced_direct' and (i,'pointer') not in q:rows.append(dict(row,arm='pointer',reused=1))
    for t in tags+['combined']:
        base=[r for r in rows if t=='combined' or r['model']==t]
        for label,sel in [('events',base),('before',[x for x in base if x['relation']=='before']),('after',[x for x in base if x['relation']=='after']),('N-events',[x for x in base if x['key'][0]=='N']),('M-events',[x for x in base if x['key'][0]=='M']),('retrieved',[x for x in base if (x['id'],'pointer') in q])]:
            for a in ('forced_direct','forced_focus','pointer'):
                out.append(dict(model=t,subset=label,arm=a,**summarize([x for x in sel if x['arm']==a])))
                if a!='forced_direct':changes.append(contrast(sel,'forced_direct',a,label,t))
    for name,items in [('usage',usage),('scores',out),('decisions',rows),('changes',changes)]:csvout('forced/'+name,items)
    for x in out:
        if x['subset']=='events':print(x['model'],x['arm'],x['correct'],x['invalid'])
if __name__=='__main__':run(sys.argv[1:] or MODELS)
