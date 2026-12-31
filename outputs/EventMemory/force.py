"""Exploratory temporal comparison without the extra abstention option."""
from memory import *
def force():
    req=records(Path('requests.jsonl'))
    retrieval={x['id']:x for x in records(Path('retrieval.jsonl'))}
    forced=[]
    for r in req:
        i=r['id']
        if i not in retrieval or i.startswith('P') or r['arm'] not in ('direct','focus'):continue
        opt=r['valid'][:-1]
        pre=r['prompt'].split('\n'+r['valid'][-1]+'.')[0]
        assert 'evidence is insufficient' not in pre
        post='\nChoose the most likely option even if uncertain. Reply only with one letter from '+opt+'.'
        forced.append(dict(r,arm='forced_'+r['arm'],prompt=pre+post,valid=opt))
        if r['arm']=='direct' and retrieval[i]['neighbors']:
            x=retrieval[i]
            hint='A visual search estimates that the reference event may be near view '+str(x['slots']['pivot'])+'. Inspect views '+', '.join(map(str,x['neighbors']))+' '+x['direction']+' it. Verify the estimate against the images.'
            forced.append(dict(r,arm='pointer',prompt=pre.replace('top to bottom. ','top to bottom. '+hint)+post,valid=opt))
    assert len(forced)==104
    random.Random(443).shuffle(forced)
    put('extra.jsonl',forced)
    put('complete.jsonl',req+forced)
if __name__=='__main__':
    if len(sys.argv)==1:force()
    if len(sys.argv)>1:
        from api import execute
        p=sys.argv[1]
        path=Path('forced',p+'.jsonl')
        done={(r['id'],r['arm']) for r in records(path)}
        tasks=[]
        for r in records(Path('extra.jsonl')):
            if (r['id'],r['arm']) in done:continue
            b=(Path(sys.argv[2])/r['key']/'local.jpg').read_bytes()
            assert [hashlib.sha256(b).hexdigest()]==r['hashes']
            tasks.append((r,[b]))
        execute(p,path,tasks)
