from score import *
from itertools import combinations
def read(s):return list(csv.DictReader(open(s+'.csv',encoding='utf8')))
o=read('object_summary');p=read('pairs')
q={(r['id'],r['task']):r for r in p}
cand=collections.defaultdict(list)
for r in o:cand[r['video']].append(r)
cases=[];neighbors=[]
for clip,rows in cand.items():
    if len(rows)<2:continue
    for i,r in enumerate(rows):
        axis=r['axis'];k=r['id'];v=float(r['d'+axis]);w=float(rows[(i+1)%len(rows)]['v'+axis])
        neighbors.append(dict(id=k,other=rows[(i+1)%len(rows)]['id'],own=int(r['head_ok']),other_ok=int(w*v>0)))
    for a,b in combinations(rows,2):
        if a['axis']!=b['axis']:continue
        ax=a['axis']
        if float(a['d'+ax])*float(b['d'+ax])>=0:continue
        cases.append(dict(seq=clip,id=a['id'],other=b['id'],head=int(a['head_ok'])*int(b['head_ok']),visual=int(a['tracks_ok'])*int(b['tracks_ok']),numbers=int(a['with_vector_ok'])*int(b['with_vector_ok'])))
print(len(neighbors),'own and wrong target',sum(r['own'] for r in neighbors),sum(r['other_ok']for r in neighbors))
print('opposing targets',len(cases),len(set(x['seq']for x in cases)),[sum(r[k] for r in cases)for k in ['head','visual','numbers']])
if cases:save('opposite',cases)
save('neighbors',neighbors)
for task,ax in [('direction','y'),('endpoint','x'),('endpoint','y')]:
    print(task,ax)
    for arm in ['original','tracks','with_vector','text']:
        print(arm,collections.Counter((r[r[arm][0]],r[r[arm][1]])for r in p if r['task']==task and r['axis']==ax))
for k in ('bear_1','camel_1','boxing-fisheye_2','car-turn_1','schoolgirls_4','dog_1'):
    r=next(r for r in o if r['id']==k)
    x=q[k,'direction'];print(k,[round(float(r[j]),2)for j in ['dx','dy','vx','vy','track_both']],*[x[j]for j in ['A','B','truth','original','tracks','with_vector','text']],q[k,'endpoint']['with_vector'])
print('y good', [r['id']for r in o if r['head_ok']=='1'and r['axis']=='y'])
print('agreements',[(k,sum(int(x[k+'_agrees'])for x in read('trials')if x['task']=='direction' and x['axis']=='x'))for k in ['with_vector','text']])
print('horizontal control',sum(x['head_ok']=='1'and x['with_vector_ok']=='1'for x in o if x['axis']=='x'))
