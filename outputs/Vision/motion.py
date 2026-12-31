from score import *
d=lines('motion.jsonl')
assert len(d)==640
clips=sorted(load('labels.json'))
stats=[]
for stride in (0,1,2):
    sample=[r for r in d if stride==0 or r['stride']==stride]
    for a,b in zip(sample[::2],sample[1::2]):
        assert a['frames'][:3]==b['frames'][:3][::-1] and a['frames'][3:]==b['frames'][3:]
        assert a['target']!=b['target']
        for r in (a,b):
            assert len(set(r['frames']))==6 and min(r['frames'])>=0 and max(r['frames'])<=15
            assert r['frames'][3+r['target']]==r['center']+r['sign']*2*r['stride']
    for m in ['pixels','original','tuned']:
        ok=np.array([r[m]==r['target']for r in sample],int)
        both=ok.reshape(-1,2).prod(1)
        stats.append(dict(stride=stride,method=m,correct=ok.sum(),n=len(ok),both=both.sum(),pairs=len(both),same=sum(x[m]==y[m]for x,y in zip(sample[::2],sample[1::2]))))
        if m=='original':base=ok
        if m=='tuned':
            assert [r['clip']for r in sample]==[c for c in clips for i in range(len(ok)//64)]
            delta=(ok-base).reshape(64,-1).mean(1)*100
            draw=np.random.default_rng(3817).integers(64,size=(20000,64))
            print(stride,delta.mean(),np.percentile(delta[draw].mean(1),[2.5,97.5]),'fixed',sum(ok>base),'lost',sum(ok<base))
save('motion',stats)
print(*stats,sep='\n')
