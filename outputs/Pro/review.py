"""Read-only validation and matched empirical comparison with previous T4 runs."""
from metrics import *
import zipfile
L4=Path('runs');prior=Path('prior')
tags=['qwen25','qwen3','qwen35','qwen4','smol','muse','native']
names=dict(qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B',native='Qwen4 video')
def load(name):return records(Path(name+'.jsonl'))
def ix(r):return r['id'],r['arm']
req={ix(x):x for x in load('requests')+load('native')}
assert len(req)==456
def verify(tag,rows):
    want={k for k in req if (k[1]=='native')==(tag=='native')}
    assert len(rows)==len(want) and set(map(ix,rows))==want,tag
    for r in rows:assert all(r[k]==v for k,v in req[ix(r)].items())
    assert len({(r['model'],r['revision'],r['quant'],r['device']) for r in rows})==1
def unpack(filename):
    with zipfile.ZipFile(filename) as z:
        assert z.testzip()==None
        files=[n for n in z.namelist() if n.endswith(('.log','.json','.jsonl'))]
        hw=json.loads(z.read('hardware.json'))
        assert hw['device'] in hw['driver'] and any(s in hw['device'].upper() for s in ['L4','H100','A100','RTX PRO 6000'])
        for tag in tags:
            p=L4/(tag+'.jsonl')
            arr=[json.loads(r) for r in z.read(p.as_posix()).splitlines()]
            verify(tag,arr)
            assert all(r['device']==hw['device'] for r in arr)
            print(tag,len(arr),arr[0]['quant'],arr[0]['device'])
        for n in files:
            if n in ['hardware.json']+['runs/'+t+'.jsonl' for t in tags]:
                p=Path(n);p.parent.mkdir(exist_ok=True)
                data=z.read(n)
                assert not p.exists() or p.read_bytes()==data
                p.write_bytes(data)
def subsets(data):
    return dict(all=data,original=[x for x in data if x['origin']=='original'],paired=[x for x in data if x['origin']=='authored'],balanced=[x for x in data if x['suite']=='balanced'],**{d:[x for x in data if x['relation']==d and x['origin']=='authored'] for d in ('before','after')})
def review():
    hardware=json.loads(Path('hardware.json').read_text())
    labels={x['id']:x for x in load('labels')}
    assert len(labels)==104
    decisions=[];changes=[];models=[]
    for tag in tags:
        a=records(L4/(tag+'.jsonl'));b=records(prior/L4/(tag+'.jsonl'))
        verify(tag,a);verify(tag,b)
        assert all(x['device']==hardware['device'] for x in a) and all('T4' in x['device'] for x in b)
        def meta(x):return x.get('quant','none') if x.get('quant')!='none' else x['dtype'].split('.')[-1]
        by={ix(x):x for x in b}
        models.append(dict(tag=tag,checkpoint=a[0]['model'],revision=a[0]['revision'],device=a[0]['device'],format=meta(a[0]),prior_format=meta(b[0]),runtime=a[0].get('engine',a[0].get('transformers')),n=len(a)))
        for x in a:
            y=by[ix(x)];l=labels[x['id']]
            def grade(r):
                pred=parse(r['output'])
                if pred not in r['valid']:pred='?'
                return pred,'invalid' if pred=='?' else 'abstain' if pred==r['valid'][-1] else 'correct' if pred==l['target'] else 'wrong'
            pred,status=grade(x);old,prev=grade(y)
            decisions.append(dict(model=tag,arm=x['arm'],**l,pred=pred,hit=int(status=='correct'),result=status,t4_letter=old,t4_hit=int(prev=='correct'),changed=int(pred!=old)))
    csvout('decisions',decisions);csvout('models',models)
    summaries=[];effects=[];pair_results=[]
    for tag in tags+['pooled']:
        pool=[x for x in decisions if x['model']==tag or (tag=='pooled' and x['model']!='native')]
        for subset,arr in subsets(pool).items():
            for arm in ('global32','phrase','actor','tracked','native'):
                z=[x for x in arr if x['arm']==arm]
                if not z or arm=='phrase' and subset!='original':continue
                stats=summarize(z)
                summaries.append(dict(model=tag,subset=subset,arm=arm,**stats,t4_correct=sum(x['t4_hit'] for x in z),changed_letters=sum(x['changed'] for x in z),gained=sum(x['hit']>x['t4_hit'] for x in z),lost=sum(x['hit']<x['t4_hit'] for x in z)))
                if subset=='paired' and tag!='pooled':
                    byrel={(x['key'],x['relation']):x for x in z}
                    first=[x for x in z if x['relation']=='before']
                    assert len(first)==32
                    second=[byrel[x['key'],'after'] for x in first]
                    pair_results.append(dict(model=tag,arm=arm,before=sum(x['hit'] for x in first),after=sum(x['hit'] for x in second),both=sum(x['hit']*y['hit'] for x,y in zip(first,second)),same=sum(x['pred']==y['pred']!='?' for x,y in zip(first,second)),swapped=sum(x['pred']==y['target'] and x['target']==y['pred'] for x,y in zip(first,second))))
            if tag=='native':
                groups=subsets([x for x in decisions if x['model']=='qwen4'])[subset]
                effects.append(contrast(groups+[dict(x,model='qwen4') for x in arr],'global32','native',subset,tag))
            else:
                for base,other in [('global32','actor'),('global32','tracked'),('actor','tracked')]+([('phrase','tracked')] if subset=='original' else []):
                    effects.append(contrast(arr,base,other,subset,tag))
    csvout('scores',summaries);csvout('effects',effects);csvout('direction',pair_results)
    q={(x['arm'],x['id']):x for x in decisions if x['model'] in ['native','qwen4']}
    overlaps=[]
    for i in labels:
        a=q['global32',i];b=q['native',i]
        yes=lambda r:r['result'] in ('wrong','correct')
        group=('both' if yes(b) else 'wide') if yes(a) else ('video' if yes(b) else 'neither')
        overlaps.append(dict(id=i,origin=a['origin'],key=a['key'],relation=a['relation'],target=a['target'],wide=a['pred'],video=b['pred'],attempted=group,wide_correct=a['hit'],video_correct=b['hit']))
    csvout('video',overlaps)
    print(hardware['device'],'decisions',len(decisions),'changed letters',sum(x['changed'] for x in decisions))
    assert len(decisions)==2216
    for d in effects:
        if d['model'] in ('native','pooled') and d['subset'] in ('original','paired','balanced') and d['base']=='global32' and d['arm']!='actor':print(d)
if __name__=='__main__':
    if len(sys.argv)>1:unpack(sys.argv[1])
    review()

