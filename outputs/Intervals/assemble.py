from real import *
from tracker import detect
import legacy_motion,legacy_fixed
def synthetic():
    logs=[];items=[]
    for tier,base,source in [('fixed',legacy_fixed,Path('../Order/clips')),('moving',legacy_motion,Path('../Order/Challenge/clips'))]:
        for p in sorted(source.glob('*.npz')):
            with np.load(p,allow_pickle=False) as z:x=z['mask']
            restored=base.restore(x)
            imgs=[save(encode(b)) for b in base.boards(restored)]
            pred,ref,events=detect(x,tier=='moving')
            desc=' '.join(f'{c}@{t:g}' for t,c in events)
            prompt='Sheets show frames 0 through 19, in two rows of five on each sheet. Read left to right, sheet one then sheet two.\n'+base.question+f'\nEstimated crossings (color@frame) {desc}. Reference flash at frame {ref}. The tracking program proposes {pred}. Check and correct it using the visual evidence.\n'+base.formatting
            uid=tier+'_'+p.stem
            logs.append(dict(id=uid,answer=pred,reference=ref,events=events))
            items.append(dict(id=uid,key=p.stem,arm='verify',hashes=imgs,prompt=prompt))
    put('motion_predictions.jsonl',logs)
    return items
if __name__=='__main__':
    v=records(Path('real.jsonl'))+records(Path('gap_jobs.jsonl'))+synthetic()
    assert len(v)==592==len({(x['arm'],x['id']) for x in v})
    assert all(set(r)=={'id','key','arm','hashes','prompt'} for r in v)
    random.Random(2293).shuffle(v)
    put('requests.jsonl',v)
    print(len(v),len(set(h for r in v for h in r['hashes'])))
