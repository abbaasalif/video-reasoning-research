"""Independent reference expansion. No model calls, prompt module or scoring imports."""
import csv,json,itertools,hashlib,math
from collections import Counter
from pathlib import Path
def load(p):return json.loads(Path(p).read_bytes())
def table(name):
    with Path(name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
def mapping(r,mode):
    letters={t['title']:{k:t[k]for k in ('id','row','letter')}for t in r['events']}
    a,b=(r['events'][i]['title']for i in (r['tie']if mode.startswith('tie')else r['pair']))
    if mode=='mentions':a,b=b,a
    swap={'renamed':'id','reverse_renamed':'id','rows':'row','letters':'letter'}.get(mode)
    if swap:letters[a][swap],letters[b][swap]=letters[b][swap],letters[a][swap]
    return letters,[a,b]
def metrics(row,n,back):
    # Construct actual sets of playback frame numbers, independent of end-minus-start arithmetic.
    groups={}
    for k in 'abc':
        label=row[k]
        spans=[e['frame_ids']for e in row['events']if e['label']==label]
        mask={n-1-f if back else f for a,b in spans for f in range(a,b+1)}
        groups[label]=dict(start=min(mask),length=len(mask),count=sum(j-1 not in mask for j in mask))
        assert len(spans)==groups[label]['count']
    return groups
def target(fields,names,field,rule):
    a,b=names
    if fields[a][field]==fields[b][field]:return 'TIE'
    return sorted(names,key=lambda k:fields[k][field])[int(rule=='max')]
def refs(r,d,mode,field,rule):
    names,pair=mapping(r,mode)
    facts=d[int(mode in ('reverse','reverse_renamed','tie_reverse'))]
    val=target(facts,pair,field,rule)
    return names,pair,facts,val
def verify_inputs():
    rows=load('selected.json');inputs=load('inputs.json');samples=load('samples.json')
    assert len(rows)==len(inputs)==len(samples)==144
    assert len({m['source']for m in rows.values()})==144
    census=load('census.json')
    for file in ('prior.csv','selected.json','eligible.csv'):
        assert sha(Path(file).read_bytes())==census['hashes'][file]
    previous=table('prior.csv');current=table('sources.csv')
    for attr in ('sha256','source'):
        assert len(set(v[attr]for v in previous).union(v[attr]for v in current))==388+144
    assign=Counter();labels={};intervals=0;errs=[];pts=[];counts=Counter();deviations={};midpoints=0;span_guard=[]
    for i,r in enumerate(inputs):
        k=r['id'];assert k==f'R{i+1:03}'
        s=samples[k];x=rows[k];n=s['n']
        assert x['source']==current[i]['source']==x['metadata']['video_id'] and current[i]['id']==k
        assert r['frames']==n and r['sheet']==s['sheet']==current[i]['sheet']==sha(Path('sheets/'+k+'.jpg').read_bytes())
        assert all(t in range(n)for t in s['indices'])and len(set(s['indices']))==15 and s['indices']==sorted(s['indices'])
        if s['nominal']!=n:deviations[k]=[s['nominal'],n]
        for e in r['events']:
            raw=[z for z in x['events']if z['label']==e['title']]
            assert e['spans']==sorted(z['frame_ids']for z in raw)
            for z in raw:
                lo,hi=z['frame_ids']
                assert 0<=lo<hi<n and (lo+hi)//2 in s['indices']
                midpoints+=1
                intervals+=1
                for j,us in zip(z['frame_ids'],z['timestamps'],strict=True):
                    errs.append(abs(j-us*x['metadata']['frame_rate']/1e6))
                    pts.append(abs(j-s['timestamps'][str(j)]*s['fps']))
        fields=[metrics(x,n,back)for back in (False,True)]
        # Different container lengths add one constant to every mirrored start.
        # Confirm explicitly that no question or tie depends on that offset.
        alt=metrics(x,s['nominal'],True)
        for pair in itertools.combinations(fields[1],2):
            for column in ('start','length','count'):
                assert target(alt,pair,column,'min')==target(fields[1],pair,column,'min')
        nm,ab=mapping(r,'forward')
        assert set(ab)=={x['a'],x['b']} and set(mapping(r,'tie')[1])=={x['b'],x['c']}
        assert set(nm)==set(fields[0]) and len(nm)==3
        expected=('longer' if fields[0][x['a']]['length']>fields[0][x['b']]['length'] else 'shorter')+'_'+('earlier' if fields[0][x['a']]['start']<fields[0][x['b']]['start'] else 'later')
        assert x['cell']==expected
        counts[expected]+=1
        for typ in ['id','row','letter']:
            values=[nm[x[u]][typ]for u in 'abc']
            assert len(set(values))==3 and 'X'not in values
            assign[x['cell'],typ,tuple(sorted(range(3),key=lambda ix:values[ix]))]+=1
        for field in ('start','length','count'):
            orig=target(fields[0],ab,field,'min')
            rev=target(fields[1],ab,field,'min')
            assert (orig!=rev)==(field=='start')and 'TIE'not in (orig,rev)
            assert fields[0][ab[0]][field]!=fields[0][ab[1]][field]
            for a,b in ((fields[0],fields[1]),(fields[1],fields[0])):
                assert a[x['b']]['count']==a[x['c']]['count']==1 and a[x['a']]['count']>=2
        span_guard.append(min(abs(fields[0][ab[0]]['length']-fields[0][ab[1]]['length']),abs(fields[0][ab[0]]['start']-fields[0][ab[1]]['start'])))
        labels[k]=fields
    assert max(errs)<.5 and max(pts)<.5 and len(assign)==4*3*6 and set(assign.values())=={6}
    assert len(counts)==4 and set(counts.values())=={36} and min(span_guard)>=6
    report=dict(sources=len(rows),prior=len(previous),cells=counts,intervals=intervals,midpoints=midpoints,
                endpoint_timestamp_checks=len(errs),max_annotation_error_frames=max(errs),max_decode_error_frames=max(pts),frame_count_differences=deviations,
                code_permutation_groups=len(assign),size_per_group=6,sampled_views=sum(len(s['indices'])for s in samples.values()))
    return labels,report
if __name__=='__main__':print(verify_inputs()[1])
