"""Audit the exploratory matched-endpoint set separately from the main scores."""
from protocol import *
import csv
def control_items():
    return json.loads(Path('control/data/manifest.json').read_text())
def control_frames(r):
    p=Path('control/data',r['id'])
    fs=[cv.imread(str(p/f'{i:02}.png')) for i in range(r['n'])]
    assert [sha(x) for x in fs]==r['hashes']
    return fs
def check_control(pred,usage,save,tokens):
    base={r['id']:r for r in items()}
    ctrl={r['id']:r for r in control_items()}
    assert len(ctrl)==16
    data={i:control_frames(r) for i,r in ctrl.items()}
    for i,r in ctrl.items():
        fs=data[i];o=base[r['matched']];n=r['n']
        assert [j for j in range(n) if sha(fs[j])==o['hashes'][j]]==[0,n-1]
        assert r['crossings']==o['crossings'][::-1] and r['answer']!=o['answer']
        assert r['hashes']==ctrl[i[:-1]+str(1-r['reverse'])]['hashes'][::-1]
        assert crossing(fs)=='First center-line crossing frame (1-based) RED %d, BLUE %d.'%tuple(r['crossings'])
        assert r['answer']==('RED' if r['crossings'][0]<r['crossings'][1] else 'BLUE')
        p=Path('control/data',i,'clip.avi')
        assert sha(p.read_bytes())==r['clip_sha']
        cap=cv.VideoCapture(str(p))
        for f in fs:assert np.array_equal(cap.read()[1],f)
        assert not cap.read()[0];cap.release()
        yr,xr=np.where(colors(fs[0])[0]);yb,xb=np.where(colors(fs[0])[1])
        assert (xr.mean()<128)==(xb.mean()<128)
        # An observed shortcut, derived after inspecting the trajectory generator.
        red=(yr.mean()>yb.mean())==(xr.mean()<128)
        assert ('RED' if red else 'BLUE')==o['answer']
    old={(x['model'],x['arm'],x['id']):x for x in pred}
    pairs=[];summary=[]
    for f in sorted(Path('control/runs').glob('*.jsonl')):
        tag=f.stem;records=read(f)
        arms=['frames'] if tag in ('gpt','claude') else ['frames','video']
        assert len(records)==16*len(arms)
        assert {(x['arm'],x['id']) for x in records}=={(a,i) for a in arms for i in ctrl}
        usage.append(dict(model=tag,experiment='matched motion',trials=len(records),**tokens(tag,[x['calls'][0] for x in records])))
        for a in arms:
            group=[]
            for x in sorted(records,key=lambda t:t['id']):
                if x['arm']!=a:continue
                i=x['id'];r=ctrl[i];canon=old[tag,a,r['matched']]
                msg,im=first(r,a,data[i])
                assert len(x['calls'])==1 and x['tool']=='direct'
                c=x['calls'][0]
                assert msg==c['prompt'] and [sha(y) for y in im]==c['hashes'] and x['output']==c['output']
                y=parse(x['output'],'motion');h=int(y==r['answer']);first_hit=canon['correct']
                row=dict(model=tag,arm=a,id=i,frames=r['n'],matched=r['matched'],original_answer=canon['answer'],
                    original_prediction=canon['prediction'],original_correct=first_hit,answer=r['answer'],prediction=y,
                    correct=h,both_correct=h*first_hit,tool='direct',via='direct',
                    outcome='correct' if h else 'unparsed response' if y=='?' else 'wrong first event')
                pairs.append(row);group.append(row)
            orig=sum(x['original_correct'] for x in group);new=sum(x['correct'] for x in group)
            both=sum(x['both_correct'] for x in group)
            complete=sum(all(x['both_correct'] for x in group if x['id'][:3]=='C%02d'%j) for j in range(1,9))
            summary.append(dict(model=tag,arm=a,original_hits_16=orig,swapped_hits_16=new,pooled_hits_32=orig+new,
                both_hits_16=both,all_four_8=complete,unparsed=sum(x['prediction']=='?' for x in group)))
    save('control/predictions',pairs)
    save('control/failures',[x for x in pairs if not x['correct']])
    save('control/summary',summary)
    print('Verified',len(pairs),'matched motion trials')
