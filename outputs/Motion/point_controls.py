"""Offline sanity check on the endpoint mask criterion, independent of Qwen's answers."""
from pathlib import Path
from corpus import *
from analysis import group
def evaluate():
    labels=load('labels.json');clips=load('clips.json');rows=[];summary=[]
    for m in load('movies.json'):
        key=m['id'];g=labels[key];v=g['video']
        a=np.array(m['anchor']);xy=np.array(g['centers'])
        mr=np.load('masks/'+v+'.npz')['m']==g['object']
        def hits(pts):
            ok=[]
            for mask,(x,y)in zip(mr,np.rint(pts).astype(int)):
                ok.append(bool(0<=x<192 and 0<=y<128 and mask[y,x]))
            return ok
        still=hits([a]*15)
        center=hits(xy)
        aligned=hits(a+(xy-xy[7]))
        assert aligned[7]and still[7]
        row=dict(id=key,video=v,panel=clips[v]['group'])
        for k,vec in [('stationary',still),('centroid',center),('centroid_shift',aligned)]:
            row[k+'_hits']=int(sum(vec));row[k+'_both']=int(vec[0]and vec[14]);row[k+'_all']=int(all(vec))
        rows.append(row)
    write_table('point_controls.csv',rows)
    for (p,),data in group(rows,'panel').items():
        item=dict(panel=p,targets=len(data))
        for metric in ['stationary','centroid','centroid_shift']:
            for outcome in ['both','all']:
                name=metric+'_'+outcome
                item[name]=sum(r[name]for r in data)
        summary.append(item)
    dump('point_controls.json',summary)
    for item in summary:print(item)
if __name__=='__main__':evaluate()
