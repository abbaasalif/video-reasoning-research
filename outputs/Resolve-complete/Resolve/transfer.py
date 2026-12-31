"""Post-hoc test of the timing proxy on the real index, not used to select anything."""
from fit_gain import teacher,features,np,score,readnet,root,distance
from retrieval import stats
from bank import anchors,box
from score import *
def transfer():
    out=[];gain=dict(np.load('gain.npz'));old=readnet()
    for path in sorted(Path('records').glob('*.json')):
        s=load(path);ts=np.array(s['seconds']);v=path.stem
        tokens=np.load('../../work/resolve/encoded/'+v+'.npz')['tokens'].astype('f')
        d=distance(tokens)
        mem=np.array(anchors)
        for g,letter in enumerate('ABCDEFGH'):
            lo,hi=(0,147)if g==7 else (21*g,21*g+21)
            u=np.array([i for i in range(lo+1,hi)if i%21 and i%21%2==1])
            hidden=np.array([i for i in range(lo+1,hi)if i%21 and i%21%2==0])
            truth=teacher(d,ts,mem,lo,hi,u,hidden,None)
            j=int(score(features(d,ts,u,mem,lo,hi),gain).argmax())
            k=int(score(stats(d,ts,u,mem,lo,hi),old).argmax())
            for m,x in [('S',k),('U',j)]:assert u[x]==s['sheets'][m+'1'+letter]['trace'][0]['index']
            z=int(d[np.ix_(u,mem)].min(1).argmax())
            far=int(np.abs(ts[u,None]-ts[mem][None,:]).min(1).argmax())
            out.append(dict(clip=v,window=letter,choices=len(u),hidden=len(hidden),mean=float(truth.mean()),time_farthest=float(truth[far]),novelty=float(truth[z]),coverage=float(truth[k]),learned=float(truth[j]),best=float(truth.max()),learned_frame=s['frame'][u[j]],coverage_frame=s['frame'][u[k]]))
    write('transfer',out)
    assert len(out)==256
    d={a:float(np.mean([r[a] for r in out]))for a in list(out[0])[4:-2]}
    print(d,flush=True);Path('transfer.json').write_text(json.dumps(d,indent=1))
if __name__=='__main__':transfer()
