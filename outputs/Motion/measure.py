"""Spatial verification and motion decomposition. Evaluation masks stay out of the free tracker."""
from pathlib import Path
import sys,json,numpy as np
from collections import defaultdict
from corpus import cv,digest,load,dump,write_table
from analysis import group,tests,contrast
sys.path.insert(0,str(Path('../Tracks').resolve()))
from tracker import follow
NAMES=('stationary','scene','lk','estimate','guided','grid','centroid','centroid_shift','other')
METHODS=('estimate','trajectory','guided','guided_path','grid','lk','scene','stationary','other')
EMPTY=''
def readlines(f):
    return [json.loads(line)for line in Path(f).read_bytes().splitlines()]
def diagnostic(features,labels,movie,clip,diag):
    code=movie['id'];g=labels[code];vid=g['video']
    assert code==features['id']and features['h']==movie['h']
    b=Path('images/'+code+'.jpg').read_bytes()
    assert digest(b)==movie['h']
    anchor=np.array(movie['anchor'])
    frames=cv.imdecode(np.frombuffer(b,'uint8'),0).reshape(3,128,5,192).transpose(0,2,1,3).reshape(15,128,192).copy()
    lk=follow(frames,np.float32([anchor]))[0].astype('float64')
    flow=lk[:,:2]+anchor
    flow[lk[:,2]==0]=np.nan
    stationary=np.broadcast_to(anchor,(15,2)).copy()
    scene=np.array(clip['scene_path'])+anchor if clip['scene_path'] is not None else np.full((15,2),np.nan)
    points={'stationary':stationary,'scene':scene,'lk':flow,'centroid':np.array(g['centers'])}
    # A diagnostic of the overlap criterion. An exactly translated marker can still miss a changing shape.
    points['centroid_shift']=stationary+(points['centroid']-points['centroid'][7])
    vectors={}
    for variant in ('estimate','guided'):
        val=features[variant]
        f=val['forward'];back=val['reverse']
        assert val['max_gap']<.01 and np.max(np.abs(np.add(f['vector'],back['vector'])))<.01
        assert np.allclose(f['path'],back['path'][::-1],atol=.01,rtol=0)
        assert f['path'][7]==[0,0]
        points[variant]=np.asarray(f['path'])+anchor
        vectors[variant]=np.asarray(f['vector'])
    grid=np.float64([[x*32+15.5,y*32+15.5]for y in range(4)for x in range(6)])
    points['grid']=np.asarray(diag['mass'])@grid
    for k,v in points.items():
        field={'estimate':'trajectory','guided':'guided_path','centroid':'exact'}.get(k,k)
        vectors[field]=v[-1]-v[0]
    assert np.allclose(vectors['exact'],diag['exact'])
    return points,vectors
def point_info(points,masks,k):
    valid=np.isfinite(points).all(-1)
    xy=np.rint(np.where(np.isfinite(points),points,0)).astype(int)
    x,y=xy.T
    inbounds=valid&(x>=0)&(y>=0)&(x<192)&(y<128)
    values=np.full(15,-1)
    values[inbounds]=masks[np.arange(15)[inbounds],y[inbounds],x[inbounds]]
    hit=values==k
    other=(values>0)&(values<255)&~hit
    return dict(valid=int(valid.sum()),valid_ends=int(valid[0]and valid[-1]),hit=int(hit.sum()),
        hit_nonmiddle=int(hit.sum()-int(hit[7])),mid_inside=int(hit[7]),first_inside=int(hit[0]),last_inside=int(hit[-1]),
        both=int(hit[0]and hit[-1]),all_frames=int(hit.all()),other_hits=int(other.sum()),
        other_any=int(other.any()),other_end=int(other[0]or other[-1]),offscreen=int((valid&~inbounds).sum())),values
def serialize_path(v):
    return [[round(float(x),4)if np.isfinite(x)else None for x in p]for p in v]
def support():
    clips=load('clips.json');labels=load('labels.json');diags=load('diagnostic.json')
    movies={m['id']:m for m in load('movies.json')}
    features={f['id']:f for f in readlines('features.jsonl')}
    assert set(features)==set(movies)
    paths={};stats=[];axes=[]
    for v,(vid,clip)in enumerate(clips.items()):
        maskbank=np.load('masks/'+vid+'.npz')['m']
        keys=[k for k,g in labels.items()if g['video']==vid]
        data={k:diagnostic(features[k],labels,movies[k],clip,diags[k])for k in keys}
        for code in keys:
            points,vectors=data[code];g=labels[code]
            obj=g['object'];panel=clip['group']
            if len(keys)==2:
                other=next(k for k in keys if k!=code)
                points['other']=data[other][0]['estimate']
                vectors['other']=data[other][1]['estimate']
            vals={};details={}
            common=dict(panel=panel,video=vid,source=g['source'],id=code,object=obj)
            for variant,d in points.items():
                item,values=point_info(d,maskbank,obj)
                if variant in ('estimate','guided','stationary'):assert item['mid_inside']
                stats.append({**common,'method':variant,**item})
                vals[variant]=item
                details[variant]=dict(xy=serialize_path(d),mask_id=values.tolist())
            paths[code]=details
            for u in g['axes']:
                y=float(vectors['exact'][u]);assert abs(y)>=9.6
                r={**common,'axis':'xy'[u],'reference':y,'positive':int(y>0),
                   'both_inside':vals['estimate']['both'],'all_inside':vals['estimate']['all_frames'],
                   'hit_nonmiddle':vals['estimate']['hit_nonmiddle'],'other_any':vals['estimate']['other_any'],
                   'lk_valid':vals['lk']['valid_ends'],'scene_valid':vals['scene']['valid_ends']}
                for method in METHODS:
                    x=float(vectors[method][u]) if method in vectors else float('nan')
                    r[method]=x if np.isfinite(x)else EMPTY
                    r[method+'_ok']=int(x*y>0) if method!='other'or method in vectors else EMPTY
                    r[method+'_error']=abs(x-y)if np.isfinite(x)else EMPTY
                for method in ('estimate','guided'):
                    r[method+'_display_ok']=int(float(f'{vectors[method][u]:+.3f}')*y>0)
                r['estimate_to_guided']=r['guided_ok']-r['estimate_ok']
                axes.append(r)
        if v%50==0:print('Scored paths',v,flush=True)
    write_table('tracking.csv',stats);write_table('motion.csv',axes);dump('paths.json',paths)
    return stats,axes
def summarize(stats,axes):
    point_summary=[];direction_summary=[];pairs=[];contrasts=[]
    for (panel,method),rows in group(stats,'panel','method').items():
        n=len(rows)
        keys=['valid_ends','hit_nonmiddle','mid_inside','both','all_frames','other_any','other_end','other_hits','offscreen']
        d={k:sum(r[k]for r in rows)for k in keys}
        point_summary.append(dict(panel=panel,method=method,n=n,**d,nonmiddle_n=14*n))
    for panel in ('main','opposite'):
        rows=[r for r in axes if r['panel']==panel]
        if not rows:continue
        for scope,subset in tests(panel,rows):
            for method in METHODS:
                if method=='other'and panel=='main':continue
                all_errors=[r[method+'_error']for r in subset if r[method+'_error']!=EMPTY]
                n=len(subset);valid=len(all_errors)
                correct=sum(r[method+'_ok']for r in subset)
                direction_summary.append(dict(scope=scope,method=method,axes=n,valid=valid,correct=correct,accuracy=round(100*correct/n,4),
                          median_abs_error_px=round(float(np.median(all_errors)),4)if valid else EMPTY,
                          mean_abs_error_px=round(float(np.mean(all_errors)),4)if valid else EMPTY))
            for a,b in [('estimate','guided'),('estimate','trajectory'),('guided','guided_path'),('guided','grid'),('estimate','grid'),('scene','estimate'),('lk','estimate')]:
                contrasts.append(contrast(scope,'axis sign',subset,a,b,'_ok'))
        tracks=[r for r in stats if r['panel']==panel]
        by_video=[dict(video=g[0]['video'],**{r['method']:r['both']for r in g})for g in group(tracks,'id').values()]
        for a,b in [('stationary','estimate'),('scene','estimate'),('lk','estimate'),('estimate','guided')]:
            contrasts.append(contrast(panel,'inside both endpoint masks',by_video,a,b))
        if panel=='opposite':
            for (video,),pair in group(rows,'video').items():
                assert len(pair)==2 and pair[0]['positive']!=pair[1]['positive']
                p=dict(video=video,source=pair[0]['source'],axis=pair[0]['axis'])
                for method in METHODS:
                    p[method+'_both']=int(all(r[method+'_ok']for r in pair))
                    a,b=(r[method]for r in pair)
                    p[method+'_opposed']=int(a!=EMPTY and b!=EMPTY and a*b<0)
                pairs.append(p)
    write_table('motion_totals.csv',direction_summary);write_table('spatial_totals.csv',point_summary)
    if pairs:write_table('target_pairs.csv',pairs)
    write_table('motion_effects.csv',contrasts)
    for row in direction_summary:
        if row['scope']in ['main','opposite']:print(row['scope'],row['method'],row['correct'],'/',row['axes'],'valid',row['valid'])
if __name__=='__main__':summarize(*support())
