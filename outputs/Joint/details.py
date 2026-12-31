from score import *
def validation():
    rows=load('validation.json')
    assert [(r['window'],r['index']) for r in rows]==[(w,i) for w in range(4)for i in range(36)]
    vals=np.asarray([[r[k] for k in ['base','joint','swap_hits']] for r in rows])
    perclip=vals.reshape(4,36,3).mean(0)
    means=perclip.mean(0)
    draw=perclip[np.random.default_rng(1689).integers(36,size=(20000,36))].mean(1)
    low,hi=np.percentile(100*(1-draw[:,1]/draw[:,0]),[2.5,97.5])
    v=dict(improvement_percent=100*(1-means[1]/means[0]),lower=low,upper=hi,mean_hits=means[2],both=int((vals[:,2]==2).sum()),improved_clips=int((perclip[:,1]<perclip[:,0]).sum()))
    print(v);dump('development.json',v)
def find_examples():
    rows=list(csv.DictReader(open('answers.csv',encoding='utf8')))
    cases=[r for r in rows if r['screen']=='footage'and r['kind']=='published']
    metrics=[]
    for key in ['gain','loss','joint only gain','joint only loss','same miss','correct']:
        def include(r):
            a=r['original']==r['answer'];b=r['joint']==r['answer'];c=r['static']==r['answer']
            return {'gain':b and not a,'loss':a and not b,'joint only gain':b and not a and not c,'joint only loss':a and c and not b,'same miss':not a and r['original']==r['joint']==r['static'],'correct':a and b}[key]
        matches=[r for r in cases if include(r)]
        print(key,len(matches))
        for r in matches:
            metrics.append(dict(outcome=key,id=r['id'],video=r['video'],task=r['task'],question=r['question'],truth=r[r['answer']],original=r[r['original']],joint=r[r['joint']],static=r[r['static']]))
    save('review',metrics)
    order=[r for r in cases if r['task']=='order']
    clips=sorted(set(r['video']for r in order))
    print('order clips',len(clips),[sum(all(r[m]==r['answer']for r in order if r['video']==v)for v in clips)for m in models])
    pairs=[r for r in csv.DictReader(open('pairs.csv',encoding='utf8'))if r['screen']=='footage']
    print('both models failed pairs',sum(r['joint']!=r['answer']and r['original']!=r['answer']for r in pairs))
    print('same choices all',sum(r['joint']==r['original']==r['static']for r in cases))
    print('ties among correctness flips',sum((len(r['joint_ties'])>1 or len(r['original_ties'])>1)and r['original_ok']!=r['joint_ok']for r in cases))
    print('same answer both directions and originally right',sum(r['joint'][0]==r['joint'][1]and r['joint'][0]==r['answer'][0] for r in pairs))
if __name__=='__main__':
    validation()
    if Path('answers.csv').exists():find_examples()
