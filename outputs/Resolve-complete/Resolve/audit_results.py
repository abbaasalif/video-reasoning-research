"""Independent paired arithmetic and diagnostic checks on the exported tables."""
from score import *
from collections import Counter
def run():
    meta=load('neon_resume.json')
    raw=Path('runs/neon.jsonl').read_bytes().splitlines(keepends=True)
    assert hashlib.sha256(b''.join(raw[:meta['previous_count']])).hexdigest()==meta['prefix_sha256']
    assert all(digest('runs/'+m+'.jsonl')==h for m,h in meta['other_completed'].items())
    if 'neon' in tags:assert len(raw)==meta['previous_count']+meta['added_expected']
    tr=csvrows('trials')
    if Path('restore.json').is_file():
        info=load('restore.json')
        initial=b''.join(Path('runs/muse.jsonl').read_bytes().splitlines(keepends=True)[:info['rows']])
        assert hashlib.sha256(initial).hexdigest()==info['sha256_prefix']
    data={(r['model'],r['id'],r['arm']):r for r in tr}
    assert len(data)==len(tr)==384*len(tags)
    keys=load('keys.json');qs=load('questions.json')
    for p in csvrows('contrasts'):
        models=[p['model']] if p['model']!='all'else tags
        def ok(m,k,a):
            pred=data[m,k,'active']['initial']if a=='initial' else data[m,k,a]['answer']
            return int('ABC'[keys[k]['original']['answer_id']]==pred)
        vals=[ok(m,k,p['test'])-ok(m,k,p['control'])for m in models for k in qs]
        assert vals.count(1)==int(p['wins']) and vals.count(-1)==int(p['losses'])
        assert abs(sum(vals)*100/len(vals)-float(p['delta']))<1e-5
    diag={(r['model'],r['id']):r for r in csvrows('diagnostics')}
    output=[];moves=[]
    for m in ['all']+tags:
        models=tags if m=='all'else[m]
        rows=[(u,k)for u in models for k in qs]
        one=lambda u,k,a:data[u,k,a]
        for a in ['swap','shuffled','coverage','uniform','blind']:
            for name,sub in [('all',rows),('same_sheets',[(u,k)for u,k in rows if one(u,k,'active')['sheets']==one(u,k,a)['sheets']]),('different_sheets',[(u,k)for u,k in rows if one(u,k,'active')['sheets']!=one(u,k,a)['sheets']])]:
                if not sub:continue
                old=[one(u,k,a)for u,k in sub];new=[one(u,k,'active')for u,k in sub]
                changes=[int(x['ok'])-int(y['ok'])for x,y in zip(new,old)]
                output.append(dict(reader=m,other=a,condition=name,n=len(sub),changed_answer=sum(x['answer']!=y['answer']for x,y in zip(new,old)),repairs=changes.count(1),regressions=changes.count(-1)))
        for step in ['first','second']:
            for a in ['active','shuffled','coverage']:
                freq=Counter(one(u,k,a)[step]for u,k in rows)
                moves.append(dict(reader=m,method=a,stage=step,n=len(rows),**{l:freq[l]for l in 'ABCDEFGHIJKL'}))
    write('sensitivity',output);write('requests_by_action',moves)
    checks=[]
    for k in qs:
        for u in tags:
            r=one(u,k,'active')
            assert r['sheets']==one(u,partner(k),'swap')['sheets']
            assert len(set(r['frames'].split()))==16
            assert r['initial']==one(u,k,'uniform')['initial']
            assert r['first']==one(u,k,'coverage')['first']
            assert r['second']in'ABCDEFGHIJKL'
            checks.append(r)
    print('Independent checks passed for',len(checks),'paired predictions')
if __name__=='__main__':run()
