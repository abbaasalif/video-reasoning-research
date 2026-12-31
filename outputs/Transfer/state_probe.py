"""Exploratory timestamp sufficiency, after freeze. Perfect poses at retained times only."""
import numpy as np
from score import load,bank,arms,dump
def probe():
    allrows=[]
    for k,row in bank.items():
        if not row['file'].startswith('test/'):continue
        scene=load('scenes/test/'+k+'.json')
        a=np.array(scene['frames']);assert len(a)==row['n'] and row['fps']==25
        pos=a[:,:,:3];rot=a[:,:,3:].reshape(*pos.shape[:2],3,3)
        ticks=np.arange(len(a))
        for m in arms:
            ids=np.array(row['picks'][m])
            idx=np.abs(ticks[:,None]-ids).argmin(1)
            nearest=ids[idx]
            right=ids[np.searchsorted(ids,ticks).clip(1,len(ids)-1)]
            left=ids[np.searchsorted(ids,ticks).clip(1,len(ids)-1)-1]
            w=((ticks-left)/(right-left))[:,None,None]
            linear=pos[left]*(1-w)+pos[right]*w
            pos_error=1000*np.linalg.norm(pos[nearest]-pos,axis=2)
            theta=np.rad2deg(np.arccos(np.clip(((rot[nearest]*rot).sum((2,3))-1)/2,-1,1)))
            lin=1000*np.linalg.norm(linear-pos,axis=2)
            allrows.append(dict(clip=k,family=k.rstrip('0123456789'),method=m,nearest_mm=pos_error.mean(),linear_mm=lin.mean(),nearest_degrees=theta.mean(),p95_linear_mm=np.percentile(lin,95)))
    assert len(allrows)==48
    dump('states',allrows)
    summary=[]
    for family in ['cascade','rotor']:
        for m in arms:
            sub=[r for r in allrows if r['method']==m and r['family']==family]
            summary.append(dict(family=family,method=m,**{n:round(np.mean([r[n]for r in sub]),3)for n in list(sub[0])[3:]}))
    dump('states_summary',summary)
if __name__=='__main__':probe()
