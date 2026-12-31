"""Check the information available on the patch grid and at the stationary point without a GPU."""
from pathlib import Path
import numpy as np
from corpus import load,dump,write_table
def controls():
    movies=load('movies.json');labels=load('labels.json');clips=load('clips.json')
    diag=load('diagnostic.json')
    checks=[];summary={}
    for m in movies:
        key=m['id'];g=labels[key];v=g['video'];q=clips[v]
        target=np.load('masks/'+v+'.npz')['m']==g['object']
        a,b=m['anchor']
        mass=np.array(diag[key]['mass']).reshape(15,4,6)
        estimated=np.array([mass.sum(1)@np.arange(6),mass.sum(2)@np.arange(4)])*32
        ref=np.array(g['centers'])
        scene=np.array(q['scene_path'])if q['scene_path'] is not None else np.zeros((15,2))
        for u in g['axes']:
            exact=ref[-1,u]-ref[0,u];grid=estimated[u,-1]-estimated[u,0];pan=scene[-1,u]-scene[0,u]
            checks.append(dict(video=v,id=key,panel=q['group'],axis='xy'[u],exact=exact,grid=grid,
                        grid_sign=int(grid*exact>0),grid_abs_error=abs(grid-exact),
                        scene_found=int(q['scene_path']is not None),scene_sign=int(pan*exact>0),
                        stationary_both=int(target[0,b,a] and target[-1,b,a])))
    write_table('controls.csv',checks)
    for panel in ['main','opposite']:
        for u in ['both','x','y']:
            rows=[r for r in checks if r['panel']==panel and (u=='both'or u==r['axis'])]
            unique={r['id']:r for r in rows}
            summary[panel+' '+u]=dict(axes=len(rows),grid_sign=sum(r['grid_sign']for r in rows),
                                median_grid_error_px=float(np.median([r['grid_abs_error']for r in rows])),
                                shared_scene_sign=sum(r['scene_sign']for r in rows),
                                targets=len(unique),stationary_both=sum(r['stationary_both']for r in unique.values()))
    dump('controls.json',summary)
    for key in ['main both','opposite both']:print(key,summary[key])
if __name__=='__main__':controls()
