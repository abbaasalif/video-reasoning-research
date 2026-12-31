"""Transfer test on saved 128-view arrays. Private images stay under work/."""
from sampling import *
from trial import records
import collections,csv
def main():
    study=ROOT.parent/'Intervals'
    data=ROOT.parents[1]/'work'
    coach=Coach(ROOT/'evaluation_v2'/'coach')
    assert len(coach.history())==8
    policy=coach.current()['prior']
    rows=[];cache={}
    for r in records(study/'clocks.jsonl'):
        key=r['key']
        array=next(q for q in [data/n/key/'frames.npy' for n in ('actor','adapt')] if q.is_file())
        imgs=np.load(array,allow_pickle=False)
        assert len(imgs)==128 and sha(imgs.tobytes())==r['frames_hash']
        x=scan_images(imgs);trans=novelty(x['thumb'])
        for k in (12,24,32):
            for mode in ['uniform','adaptive','learned','evolve']:
                if mode=='uniform':idx=np.linspace(0,127,k).round().astype(int).tolist()
                elif mode=='evolve':idx=coach.propose(x,k,dict(key=key))[0]
                else:idx=select(x['sig'],k,DEFAULT if mode=='adaptive' else policy,trans)
                cache[key,k,mode]=idx
    # All frame choices frozen before loading the reference intervals.
    for r in records(study/'intervals.jsonl'):
        if r['status']!='agree':continue
        a,b=r['consensus']
        for (key,k,m),idx in cache.items():
            if key!=r['key']:continue
            rows.append(dict(key=key,group=r['group'],source='NExT-QA' if key[0]=='N' else 'Video-MME',budget=k,mode=m,start=a,end=b,hit=int(any(a<=i<=b for i in idx)),max_gap=max(y-x for x,y in zip(idx,idx[1:])),frames=' '.join(map(str,idx))))
    assert len(rows)==23*12
    with open('interval_check.csv','w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    for k in (12,24,32):
        for m in ['uniform','adaptive','learned','evolve']:
            sub=[r for r in rows if (r['mode'],r['budget'])==(m,k)]
            print(k,m,[sum(r['hit'] for r in sub if r['source']==src) for src in ('NExT-QA','Video-MME')],sum(r['hit'] for r in sub),round(np.mean([r['max_gap'] for r in sub]),2))
    coach.close()
if __name__=='__main__':main()
