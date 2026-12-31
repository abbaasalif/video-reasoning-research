"""Paired analyses. All inference and training files are read-only inputs."""
import csv,collections,hashlib,math,json,numpy as np,zipfile
from pathlib import Path
def H(b):return hashlib.sha256(b).hexdigest()
def load(k):return json.loads(Path(k).read_bytes())
def lines(k):return [json.loads(x)for x in Path(k).read_bytes().splitlines()]
def dump(k,d):Path(k).write_text(json.dumps(d,indent=1),encoding='utf8')
def save(k,rows):
    with open(k+'.csv','w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

def comparison(name,data,a,b):
    grouped=collections.defaultdict(list)
    for r in data:grouped[r['video']].append(int(r[b+'_ok'])-int(r[a+'_ok']))
    diffs=np.array([sum(v) for v in grouped.values()])
    nums=np.array([len(v)for v in grouped.values()])
    draw=np.random.default_rng(48613).integers(0,len(nums),(20000,len(nums)))
    low,high=np.percentile(100*diffs[draw].sum(1)/nums[draw].sum(1),[2.5,97.5])
    ways=collections.Counter({0:1})
    for n in diffs.tolist():
        if n:
            v=collections.Counter()
            for x,m in ways.items():v[x+n]+=m;v[x-n]+=m
            ways=v
    p=sum(m for x,m in ways.items()if abs(x)>=abs(diffs.sum()))/sum(ways.values())
    left=sum(int(r[a+'_ok']) for r in data);right=sum(int(r[b+'_ok'])for r in data)
    fixed=sum(bool(r[b+'_ok'])and not r[a+'_ok']for r in data)
    lost=sum(bool(r[a+'_ok'])and not r[b+'_ok']for r in data)
    return dict(scope=name,left=a,right=b,clips=len(nums),n=len(data),baseline=left,comparison=right,fixed=fixed,lost=lost,
                switched=sum(r[a]!=r[b]for r in data),delta_pp=round((right-left)*100/len(data),3),low=round(low,3),high=round(high,3),
                p=float("%.6g"%p),clip_delta_pp=round(float(np.mean(diffs/nums))*100,3),better_clips=int((diffs>0).sum()),worse_clips=int((diffs<0).sum()))
arms=['original','tracks','with_vector','text']
readouts=['raw','adapted','residual','difference','head','path']
def inside(p,mask):
    x,y=np.rint(p).astype(int)
    return int(0<=y<len(mask) and 0<=x<mask.shape[1] and mask[y,x]>0)
def score():
    meta=load('hardware.json')
    for f,h in meta['hashes'].items():assert H(Path(f).read_bytes())==h,f
    assert meta['frozen'] and meta['steps']==len(lines('steps.jsonl'))==800
    val=load('validation.json');assert len(val)==216
    print('dev',{k:sum(x[k]for x in val) for k in val[0]})
    clips={r['seq']:r for r in load('clips.json')}
    labels=load('labels.json');answers=load('answers.json')
    movies=load('movies.json');pred=lines('predictions.jsonl');f=lines('features.jsonl')
    assert len(pred)==len(answers)==804 and len(f)==len(movies)==134
    idx={r['j']:r for r in pred};assert len(idx)==804
    measures=[];items=[];pairs=[];paths={};cv=load('opencv.json')
    for mo,embed in zip(movies,f):
        k=mo['id'];r=labels[k];seq=r['seq'];clip=clips[seq];axis=r['axis']
        assert mo['h']==r['h']==embed['h']==H(Path('images/'+k+'.jpg').read_bytes())
        assert k==embed['id']
        W,Y,x,y=clip['canvas'];w,h=clip['shape']
        gt=np.array([[a[0]*W/w+x,a[1]*Y/h+y]if a else [float('nan')]*2 for a in r['truth']])
        delta=gt[-1]-gt[0]
        assert np.allclose(delta,r['delta']) and axis==np.abs(delta).argmax() and abs(delta[axis])>=9.6
        anchor=np.array(r['anchor']);mask=np.load('masks/'+k+'.npz')['m']
        pts=embed['metrics'];assert len(pts)==2
        assert np.allclose(pts[0]['head'],np.negative(pts[1]['head']),atol=.33)
        motion=np.insert(np.asarray(pts[0]['path']),7,[0,0],axis=0)
        pixel=motion+anchor
        diff=gt-gt[7]
        valid=np.isfinite(diff[:,0]);valid[7]=False
        errors=np.linalg.norm(motion-diff,axis=1)
        still=np.linalg.norm(diff,axis=1)
        lk=np.asarray(cv[k])
        paths[k]=dict(anchor=r['anchor'],measured=[[round(float(x),2)for x in p]if np.isfinite(p[0])else None for p in gt],track=pixel.round(2).tolist(),lk=[list(anchor+q[:2]) if q[2]else None for q in lk])
        flags=[inside(p-[x,y],m) for p,m in zip(pixel,mask)]
        no=[inside(anchor-[x,y],m) for m in mask]
        lkhit=[int(q[2])*inside(anchor+q[:2]-[x,y],m) for q,m in zip(lk,mask)]
        m=dict(id=k,video=seq,axis='xy'[axis],dx=delta[0],dy=delta[1],size=abs(delta[axis]),vx=pts[0]['head'][0],vy=pts[0]['head'][1],
               ratio=pts[0]['ratio'],error=float(errors[valid].mean()),still_error=float(still[valid].mean()),mask_hits=int(np.array(flags)[valid].sum()),visible=int(valid.sum()),
               on_start=flags[0],on_end=flags[-1],track_both=flags[0]*flags[-1],still_both=no[0]*no[-1],lk_both=lkhit[0]*lkhit[-1],
               lk_return=int(lk[0,2]*lk[-1,2]),lk_sign=int((lk[-1,axis]-lk[0,axis])*delta[axis]>0)if lk[0,2]*lk[-1,2] else '',
               mid_inside=inside(anchor-[x,y],mask[7]),gap=int(not valid[:7].all() or not valid[8:].all()))
        for key in readouts:
            def read(z):return z[key][axis] if key!='path'else z['path'][-1][axis]-z['path'][0][axis]
            v0,v1=map(read,pts)
            m[key+'_estimate']=v0;m[key+'_forward']=int(v0*delta[axis]>0);m[key+'_reverse']=int(v1*delta[axis]<0)
            m[key+'_ok']=m[key+'_forward']*m[key+'_reverse']
        measures.append(m)
        for q in mo['q']:
            p=idx[q['j']];a=answers[q['j']]
            assert p['j']==q['j'] and p['rev']==q['rev'] and k==a['id']==p['id'] and a['rev']==q['rev'] and p['h']==mo['h']
            assert q['text'] in p['prompt'] and q['text']in p['expl'] and q['text']in p['only']
            assert 'Estimated change'not in p['prompt']
            sign=-1 if a['rev'] else 1
            assert (a['truth']==a['positive'])==(delta[axis]*sign>0)
            nums=pts[int(a['rev'])]['head']
            for fmt in ('expl','only'):assert f'Horizontal {nums[0]:+.3f}, vertical {nums[1]:+.3f}' in p[fmt]
            line=dict(j=q['j'],id=k,video=seq,task=a['task'],rev=q['rev'],axis=m['axis'],A=a['opts'][0],B=a['opts'][1],answer=a['truth'])
            for key in arms:
                s=p[key+'_scores'];assert np.isfinite(s).all()and p[key]=='AB'[int(np.argmax(s))]
                line[key]=p[key];line[key+'_ok']=int(p[key]==a['truth']);line[key+'_tie']=int(s[0]==s[1])
            line['vector_answer']=a['positive'] if nums[axis]>0 else ('A'if a['positive']=='B'else 'B')
            for key in ['with_vector','text']:line[key+'_agrees']=int(line[key]==line['vector_answer'])
            items.append(line)
    for a,b in zip(items[::2],items[1::2]):
        assert a['id']==b['id']and a['answer']!=b['answer']and a['task']==b['task']and a['A']==b['A']and a['B']==b['B']
        pair=dict(id=a['id'],video=a['video'],task=a['task'],axis=a['axis'],A=a['A'],B=a['B'],truth=a['answer']+b['answer'])
        for key in arms:
            pair[key]=a[key]+b[key];pair[key+'_ok']=a[key+'_ok']*b[key+'_ok']
            pair[key+'_repeat']=int(a[key]==b[key]);pair[key+'_hits']=a[key+'_ok']+b[key+'_ok']
        pairs.append(pair)
    dump('coordinates.json',paths)
    save('trials',items);save('pairs',pairs);save('tracking',measures)
    stats=[];summary=[];lookup={m['id']:m for m in measures}
    primary=[r for r in pairs if r['task']=='direction']
    by={(p['id'],p['task']):p for p in pairs}
    for r in primary:
        m=lookup[r['id']]
        for key in arms:
            m[key+'_ok']=r[key+'_ok'];m[key+'_same']=r[key+'_repeat']
            m[key+'_order_stable']=int(all(a!=b for a,b in zip(r[key],by[r['id'],'swapped'][key])))
    save('failure_modes',[m for m in measures if not m['tracks_ok']])
    save('object_summary',measures)
    for task in ['direction','swapped','endpoint','horizontal','vertical','large','small','tracked','missed']:
        def selected(r):
            m=lookup[r['id']]
            return r['task']==task or (r['task']=='direction' and {'horizontal':r['axis']=='x','vertical':r['axis']=='y','large':m['size']>=32,'small':m['size']<32,'tracked':m['track_both'],'missed':not m['track_both']}.get(task,False))
        rows=[r for r in pairs if selected(r)]
        if not rows:continue
        single=[r for r in items if selected(r)]
        for key in arms:
            summary.append(dict(group=task,method=key,n=len(rows),clips=len(set(r['video']for r in rows)),correct=sum(r[key+'_hits']for r in rows),both=sum(r[key+'_ok']for r in rows),repeat=sum(r[key+'_repeat']for r in rows),ties=sum(r[key+'_tie']for r in single),agree=sum(r[key+'_agrees']for r in single)if key in ['text','with_vector']else ''))
        for a,b in [('original','tracks'),('original','with_vector'),('tracks','with_vector'),('text','with_vector')]:
            stats.append(comparison(task+' both',rows,a,b))
            stats.append(comparison(task+' single',single,a,b))
    save('contrasts',stats);save('summary',summary)
    for key in readouts:
        print(key,*[sum(m[key+'_'+field]for m in measures)for field in ['forward','reverse','ok']])
    print({k:sum(m[k]for m in measures)for k in ['track_both','still_both','lk_both','lk_return','mask_hits','visible','mid_inside','gap']})
    print('LK sign',sum(int(m['lk_sign'] or 0)for m in measures),'medians',[float(np.median([m[k]for m in measures]))for k in ['error','still_error','ratio','size']])
    print('head pair correct but language missed',sum(m['head_ok']and not m['tracks_ok']for m in measures))
    print('position stable',[sum(m[k+'_order_stable']for m in measures)for k in arms])
    print(Path('summary.csv').read_text()[:945]);print(*Path('contrasts.csv').read_text().splitlines()[:7],sep='\n')
if __name__=='__main__':score()
