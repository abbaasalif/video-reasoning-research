"""Package uniform samples and event phrases only, plus unlabeled image crop pairs for identity checks."""
from real import *
import zipfile
def crop_patch(f,b):
    return encode(tile(patch(f,b),180,180))
if __name__=='__main__':
    with zipfile.ZipFile('../Semantic-input.zip','w') as z:
        jobs=records(Path('blind.jsonl'))
        refs=[]
        for r in jobs:
            refs.append(dict(group=r['id'],key=r['key'],phrase=r['phrase'],hashes=r['hashes']))
        z.writestr('search.json',json.dumps(refs))
        for h in sorted({h for r in refs for h in r['hashes']}):
            z.write('annotation_media/'+h+'.jpg','media/'+h+'.jpg')
        tr=index('trajectory','group')
        pairs=[]
        for v in records(Path('reentries.jsonl')):
            a=inputs(v['key'])
            seed=next(i['box'] for i in tr[v['group']]['tracks'][v['kind']] if i['state']=='seed')
            h=v['id']
            z.writestr(h+'_seed.jpg',crop_patch(a[v['seed']],seed))
            z.writestr(h+'_cand.jpg',crop_patch(a[v['frame']],v['predicted']))
            pairs.append(h)
        z.writestr('checks.json',json.dumps(pairs))
    print(Path('../Semantic-input.zip').stat().st_size)
