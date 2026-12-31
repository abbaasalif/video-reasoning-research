"""Offline diagnostics for the selected evidence and content of repeated answers."""
from score import *
def run():
    models=[r['model']for r in read('inventory')if r['complete']=='1']
    qs=load('questions.json')
    valid=[t for t in read('trials')if t['complete']=='1']
    actual={(r['model'],r['id'],r['arm']):r for r in valid}
    results=[];distinct=[]
    for m in models:
        for k in qs:
            r={a:actual[m,k,a]for a in arms}
            results.append(dict(model=m,id=k,stem=qs[k]['stem'],key=r['uniform']['key'],right=sum(int(t['correct'])for t in r.values()),correct_methods=' '.join(a for a in arms if int(r[a]['correct'])),**{a:t['answer']for a,t in r.items()}))
    write('examples',results)
    for method,base in [('adapter','simulation'),('adapter','permuted'),('adapter','raw'),('adapter','uniform'),('adaptguide','guided'),('adaptguide','adapter')]:
        for m in ['all']+models:
            src=[(actual[t,k,method],actual[t,k,base])for t in models if m in ['all',t]for k in qs]
            for condition in ['same','different','all']:
                sub=[(a,b)for a,b in src if condition=='all'or (a['hashes']==b['hashes'])==(condition=='same')]
                if not sub:continue
                shared=[len(set(a['frames'].split())&set(b['frames'].split()))for a,b in sub]
                assert min(shared)>=8
                ds=[int(a['correct'])-int(b['correct'])for a,b in sub]
                distinct.append(dict(model=m,test=method,reference=base,pixels=condition,n=len(sub),shared=np.mean(shared),changed=sum(a['answer']!=b['answer'] for a,b in sub),wins=ds.count(1),losses=ds.count(-1)))
    write('shared',distinct)
    per=[]
    for v in load('labels.json'):
        x=load('records/'+v+'.json');p=x['routes']
        row=dict(clip=v,group=load('labels.json')[v]['stratum'])
        for a in ['simulation','uniform','raw','permuted','adapter']:
            fr=p[a]['frames']
            row[a+'_gap']=round(float(np.max(np.diff([0]+fr+[x['n']-1]))/x['fps']),3)
            row[a+'_correct']=sum(int(actual[m,v+i,a]['correct'])for m in models for i in 'xy')
        per.append(row)
    write('recordings',per)
    print('Rebuilt',len(results),'reader-question cases')
if __name__=='__main__':run()
