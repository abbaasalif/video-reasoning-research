from score import *
def read(name):return list(csv.DictReader(open(name+'.csv',encoding='utf8')))
data=read('object_summary')
pairs={(r['id'],r['task']):r for r in read('pairs')}
d=lines('predictions.jsonl')
def ci(rows,key):
    g=collections.defaultdict(list)
    for r in rows:g[r['video']].append(float(r[key]))
    sums=np.array([sum(a)for a in g.values()]);counts=np.array([len(a)for a in g.values()])
    draw=np.random.default_rng(7811).integers(len(g),size=(20000,len(g)))
    return [round(v,2)for v in np.percentile(100*sums[draw].sum(1)/counts[draw].sum(1),[2.5,97.5])]
diag=[]
for grp,pick in [('all',lambda r:True),('large',lambda r:float(r['size'])>=32),('small',lambda r:float(r['size'])<32),('horizontal',lambda r:r['axis']=='x'),('vertical',lambda r:r['axis']=='y'),('tracked',lambda r:r['track_both']=='1'),('drift',lambda r:r['track_both']=='0'),('gap',lambda r:r['gap']=='1')]:
    sub=[r for r in data if pick(r)]
    if not sub:continue
    row=dict(subset=grp,n=len(sub),clips=len(set(r['video']for r in sub)))
    for k in ['head_ok','adapted_ok','residual_ok','difference_ok','path_ok','track_both','still_both','lk_both','lk_return','lk_sign','original_ok','tracks_ok','with_vector_ok','text_ok']:
        row[k]=sum(int(r[k]or 0)for r in sub)
    diag.append(row)
save('breakdown',diag)
print(Path('breakdown.csv').read_text())
print('intervals',{k:ci(data,k)for k in ['head_ok','path_ok','adapted_ok','difference_ok','track_both']})
sub=d[::6]+d[1::6]
print('any logit change',sum(r['tracks_scores']!=r['original_scores']for r in sub),'label flips',sum(r['tracks']!=r['original']for r in sub),'tie flips',sum(r['tracks']!=r['original']and (len(set(r['tracks_scores']))==1 or len(set(r['original_scores']))==1)for r in sub))
for m in arms:
    print(m,'solved both word orders',sum(pairs[x['id'],'direction'][m+'_ok']==pairs[x['id'],'swapped'][m+'_ok']=='1' for x in data),'vs head',collections.Counter((x['head_ok'],x[m+'_ok'])for x in data))
for cond in ['gain','drift','lost','vector','negative','true','aligned']:
    def match(r):
        h,o,t,n,u,v=[r[x]=='1' for x in ['head_ok','original_ok','tracks_ok','with_vector_ok','track_both','adapted_ok']]
        return {'gain':t and not o,'drift':not h and not u and not n,'lost':o and not t,'vector':not t and h and n and u,'negative':not h and o and not n,'true':h and u and not t and not n and v,'aligned':h and u and t and n}[cond]
    print(cond,[r['id']for r in data if match(r)][:10])
