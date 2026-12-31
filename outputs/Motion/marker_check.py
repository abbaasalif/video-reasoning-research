"""Sensitivity to marker size, added after inspection of mask geometry. No changes to the test."""
from corpus import cv,np,load,write_table
from score import table,ARMS
from analysis import contrast
def geometry():
    rows=[];labels=load('labels.json')
    for m in load('movies.json'):
        k=m['id'];g=labels[k];v=g['video']
        target=np.load('masks/'+v+'.npz')['m'][7]==g['object']
        a,b=m['anchor'];assert target[b,a]
        im=np.zeros_like(target,dtype='uint8')
        cv.circle(im,(a,b),4,1,-1);cv.circle(im,(a,b),3,2,-1)
        rows.append(dict(video=v,id=k,inside=int(target[b,a]),target_pixels=int(target.sum()),
                         dot_outside=int(29-np.count_nonzero((im==2)&target)),
                         dot_and_edge_outside=int(49-np.count_nonzero((im>0)&target)),
                         marked_target_fraction=round(float(np.mean(im[target]>0)),6)))
    write_table('markers.csv',rows)
    print('All centers inside',len(rows),'magenta extends beyond target',sum(r['dot_outside']>0 for r in rows),
          'including black outline',sum(r['dot_and_edge_outside']>0 for r in rows))
def sensitivity():
    rows=table('markers.csv');cases=table('cases.csv');result=[]
    for field in ['dot_outside','dot_and_edge_outside']:
        bad={r['video']for r in rows if int(r[field])>0}
        for panel in ['main','opposite']:
            keep=[r for r in cases if r['panel']==panel and r['video']not in bad]
            for a,b in [('estimate','exact'),('image','estimate'),('estimate','guided')]:
                result.append(contrast(panel+' without '+field,'strict',keep,a,b))
    write_table('marker_sensitivity.csv',result)
if __name__=='__main__':
    geometry()
    from pathlib import Path
    if Path('cases.csv').is_file():sensitivity()
