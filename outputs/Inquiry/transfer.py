"""Post hoc label-free diagnostic. No training or routing changes. Requires cached DINO features."""
from pathlib import Path
from retrieval import distance,np
import csv,json
def run():
    rows=[]
    for p in sorted(Path('records').glob('v*.json')):
        m=json.loads(p.read_bytes());s=m['sheets'];ids=m['frame'];anchors=list(range(0,148,21))
        z=np.load('../../work/inquiry/encoded/'+p.stem+'.npz')
        assert json.loads(z['meta'].item())['sha']==m['sha']
        d=distance(z['tokens'])
        for phase in '12':
            for i,c in enumerate('ABCDEFGH'):
                # Score only the complementary partition of candidates, never considered on this turn.
                hidden=[j for j in range(148) if j%21 and j%21%2!=int(phase)%2 and (i==7 or j//21==i)]
                selected=[[ids.index(j)for j in s[a+phase+c]['frames']]for a in 'ES']
                assert not set(hidden)&set(anchors+sum(selected,[]))
                nearest=lambda mem:float(d[np.ix_(hidden,mem)].min(1).mean())
                denom=nearest(anchors)
                gains=[1-nearest(anchors+r)/max(1e-9,denom)for r in selected]
                rows.append(dict(clip=p.stem,scope='global' if c=='H'else'gap',phase=phase,action=c,n=len(hidden),base_error=denom,even=gains[0],learned=gains[1],delta=gains[1]-gains[0]))
    with open('transfer.csv','w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    results={}
    for scope,n in [('gap',14),('global',2)]:
        m=np.array([[r[t]for t in ['even','learned','delta']]for r in rows if r['scope']==scope]).reshape(32,n,3).mean(1)
        sample=np.random.default_rng(701).integers(0,32,size=(20000,32))
        delta=m[:,2];lo,hi=np.percentile(delta[sample].mean(1),[2.5,97.5])
        results[scope]=dict(zip(['even','learned','delta','lo','hi','clips_up'],[*m.mean(0).tolist(),float(lo),float(hi),int((delta>0).sum())]))
    print(results)
    Path('transfer.json').write_text(json.dumps(results,indent=1))
if __name__=='__main__':run()
