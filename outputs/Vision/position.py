from score import *
d=lines('rotations.jsonl');rot=load('rotations.json')
assert len(d)==len(rot)==256
orig={r['id']:r for r in lines('predictions.jsonl') if r['arm']=='adapter'}
keys=load('keys.json');variants={}
for r,t in zip(d,rot):
    k=r['id']
    assert r['hashes']==orig[k]['hashes'] and orig[k]['visual']==r['visual']
    assert all(r[f]==v for f,v in t.items())
    variants[k,r['shift']]=r
rows=[]
for k in keys:
    for m in models:
        picks=orig[k][m]+variants[k,1][m]+variants[k,2][m]
        meanings=''.join('ABC'[('ABC'.index(p)+i)%3]for i,p in enumerate(picks))
        y=keys[k]['answer']
        rows.append(dict(id=k,reader=m,letters=picks,answers=meanings,correct=y,hits=meanings.count(y),constant_answer=int(len(set(meanings))==1),constant_letter=int(len(set(picks))==1)))
save('rotated_answers',rows)
summary=[]
for m in models:
    x=[r for r in rows if r['reader']==m]
    summary.append(dict(reader=m,correct=sum(r['hits']for r in x),out_of=len(x)*3,stable=sum(r['constant_answer']for r in x),same_letter=sum(r['constant_letter']for r in x),robustly_correct=sum(r['hits']==3 for r in x),never_correct=sum(r['hits']==0 for r in x),choices=str(freq(''.join(r['letters']for r in x)))))
save('order_summary',summary)
diff=np.array([rows[2*i+1]['hits']-rows[2*i]['hits'] for i in range(128)]).reshape(64,2).sum(1)/6
means=diff[np.random.default_rng(10989).integers(64,size=(20000,64))].mean(1)
Path('rotation_delta.json').write_text(json.dumps(dict(pp=diff.mean()*100,ci=np.percentile(means*100,[2.5,97.5]).tolist())))
print(summary,load('rotation_delta.json'))
