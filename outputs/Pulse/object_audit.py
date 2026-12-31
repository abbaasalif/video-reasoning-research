"""Post-run size, class and apparent-motion breakdown. No additional model calls."""
from evaluate_tracking import gt,assign,match
from score import *
def audit():
    boxes=[];links=[]
    for k,b in bank.items():
        data=load('records/'+k+'.json')
        ann=gt(k,b['n']);classes={int(v['id']):v['label']for v in load('annotations/'+k+'.json')}
        for name,d in data['modes'].items():
            obs=assign(d['tracks'],None,None);ids=np.array(d.get('frame',data['frame']))
            prev={}
            for j,(f,g)in enumerate(ann.items()):
                nearest=int(ids[np.argmin(abs(ids-f))])
                hits=match(g,obs.get(nearest,{}))
                for i,z in g.items():
                    area=z[2]*z[3]/(192*128)
                    size='small'if area<.01 else 'medium'if area<.1 else 'large'
                    typ='person'if classes[i]=='person' else 'other'
                    boxes.append((name,k,size,typ,i in hits))
                    if i in prev and prev[i][0]==j-1:
                        _,h,old,frm=prev[i]
                        disp=np.linalg.norm(old[:2]-z[:2])/np.sqrt(max(1,old[2]*old[3]))
                        speed='low'if disp<.1 else 'moderate'if disp<.5 else 'high'
                        covered=h is not None and i in hits
                        links.append((name,k,speed,typ,nearest==frm,covered,covered and hits[i]==h))
                    prev[i]=(j,hits.get(i),z,nearest)
    out=[]
    for name in ('previous','motion','dino'):
        for pos,levels in [(2,['small','medium','large']),(3,['person','other'])]:
            for lev in levels:
                x=[r[-1]for r in boxes if r[0]==name and r[pos]==lev]
                out.append(dict(mode=name,group=lev,boxes=len(x),matched=sum(x),pct=round(100*sum(x)/max(1,len(x)),2)))
    dump('object_recall',out)
    out=[]
    for name in ('previous','motion','dino'):
        for pos,levels in [(2,['low','moderate','high']),(3,['person','other'])]:
            for lev in levels:
                x=[r for r in links if r[0]==name and r[pos]==lev]
                total=len(x);cover=sum(r[5]for r in x);stable=sum(r[6]for r in x)
                out.append(dict(mode=name,group=lev,links=total,same_sample=sum(r[4]for r in x),covered=cover,retained=stable,conditional=round(100*stable/max(1,cover),2),overall=round(100*stable/max(1,total),2)))
    dump('object_links',out)
    for row in rows('tracking_summary')[:3]:
        z=[r for r in links if r[0]==row['mode']]
        assert len(z)==int(row['links']) and sum(r[6]for r in z)==int(row['same'])
if __name__=='__main__':audit()
