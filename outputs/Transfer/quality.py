from indexer import *
import csv
from prepare import verify
def evaluate(row,w):
    x,fps=decode(row['file']);n=len(x);assert row['sha']==digest(row['file']) and len(x)==row['n']
    # Same queries under all conditions, selected among frames never shown in any arm.
    unseen=sorted(set(range(n))-set(sum(row['picks'].values(),[])))
    queries=np.array(unseen)[np.linspace(0,len(unseen)-1,min(40,len(unseen))).round().astype(int)]
    for name,a in row['picks'].items():
        ids=np.array(a);near=ids[np.argmin(abs(np.arange(n)[:,None]-ids),1)]
        errors=[]
        for i in range(0,n,32):
            s=slice(i,i+32)
            e=np.abs(x[s].astype('f')-x[near[s]])
            errors.extend(e.mean((1,2,3)).tolist())
        loss=loss_target(x,np.arange(n),near)
        result=dict(method=name,n=n,mae=np.mean(errors),detail_loss=np.mean(loss),tail=np.percentile(loss,95),gap_seconds=max(np.diff(ids))/fps,queries=len(queries))
        for mode,matches in zip(['pixel','encoder'],retrieve(x[queries],x[ids],w)):
            offset=np.abs(ids[matches]-queries)/n
            result[mode+'_recall']=np.mean(offset<=1/12)
            result[mode+'_time_error']=offset.mean()
        yield result
if __name__=='__main__':
    verify();bank=json.loads(Path('bank.json').read_text());w=dict(np.load('encoder.npz'))
    names=json.loads(Path('labels.json').read_text())
    with open('quality.csv','w',newline='')as f:
        for k,r in bank.items():
            group=names[k]['family'] if k in names else k.rstrip('0123456789')
            for res in evaluate(r,w):
                row=dict(clip=k,family=group,split='VSTAT' if k in names else 'simulation',**res)
                if not f.tell():out=csv.DictWriter(f,row.keys());out.writeheader()
                out.writerow(row);f.flush()
            print(k,flush=True)

