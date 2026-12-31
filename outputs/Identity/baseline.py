from score import *
out=[]
for t in tags:
    prev={r['id']:r for r in records(Path('../Compare/runs',t+'.jsonl')) if r['arm']=='direct'}
    now=[r for r in records(Path('runs',t+'.jsonl')) if r['arm']=='direct']
    assert len(prev)==len(now)==12
    for r in now:
        k=r['id'];before=prev[k];old=past[t,k,'direct']
        assert all(before[key]==r[key] for key in ('id','prompt','hashes','allowed','arm','phase'))
        out.append(dict(model=t,clip=k,matched_prompt=1,overview=r['hashes'][0],prompt_sha256=hashlib.sha256(r['prompt'].encode()).hexdigest(),prior_version=before['model'],current_version=r['model'],old_letter=old['letter'],new_letter=parse(r),changed=int(parse(r)!=old['letter'])))
dump('baseline_match',out)
print(len(out),'matched inputs, position changed',sum(r['changed'] for r in out),'version change',sum(r['prior_version']!=r['current_version'] for r in out))
