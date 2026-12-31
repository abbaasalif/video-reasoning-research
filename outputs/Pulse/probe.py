"""Controlled identity tests. Synthetic input directly to the association stage."""
from links import *
from tracker import Affinity,follow
import csv
def probes():
    m=np.eye(2,3,dtype='f');out=[]
    b=np.array([[82,65,14,13]],'f')
    col=np.linspace(.2,.8,48,dtype='f')[None]
    d=np.column_stack([unit(np.linspace(.1,.9,384,dtype='f')[None]),col])
    net=Affinity()
    for steps in [1,2,5,15,35]:
        for gap in [.02,.0333,.0667,.10,.12,.30,.59,.61,1.,2.,3.84,4.01]:
            clock=np.r_[np.arange(steps)*.1,(steps-1)*.1+gap];ids=np.arange(steps+1)
            for mode in ['previous','motion','dino']:
                if mode=='previous':tracks=follow([(b,col,m)]*len(ids),ids,clock,net,'persistent')[0].tracks
                else:tracks=link([(b,d,m,np.ones(1))]*len(ids),ids,clock,mode)['tracks']
                out.append(dict(mode=mode,history=steps,gap=gap,preserved=int(len(tracks)==1)))
    with open('probe.csv','w',newline='')as f:
        w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
    for mode in ['previous','motion','dino']:
        rows=[v for v in out if v['mode']==mode and v['gap']<4]
        print(mode,sum(x['preserved']for x in rows),len(rows))
if __name__=='__main__':probes()
