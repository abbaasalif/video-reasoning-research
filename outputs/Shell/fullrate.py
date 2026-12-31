from tracker import *
def real_observations(k):
    m=json.loads(Path('measure',k+'.json').read_text())
    new=json.loads(Path('base',k+'.json').read_text())
    old=combine(k,np.array(m['det']))
    frames=[]
    for i,n in enumerate(new):
        pos=[(x,y,s) for x,y,s in n if 104<y<209 and s>.26]
        for x,y,s in old[i//2]:
            if s<.41 or any(abs(x-a)<18 and 26<b-y<44 for a,b,_ in pos if _>.6):continue
            pos.append((x,y,.85*s))
        chosen=[]
        for x,y,s in sorted(pos,key=lambda t:-t[2]):
            if all((a-x)**2+(b-y)**2>25**2 for a,b,_ in chosen):chosen.append((x,y,s))
            if len(chosen)==6:break
        frames.append((chosen+[(0,0,-4)]*6)[:6])
    return m['start'],np.array(frames,dtype=float)
def dense(k):
    s,d=real_observations(k)
    offset=68
    f,fh,_=sweep(d[offset:],True,velocity=8)
    b,bh,_=sweep(d[offset:][::-1],True,velocity=8)
    b=b[0,::-1];bh=bh[0,::-1];o=order(b[0]);b=b[:,o];bh=bh[:,o]
    selected,diag,diff=stitch(f[0],b,fh[0],bh,True)
    ranks=lambda p:[int(x) for x in order(p[-1])]
    return dict(start=s,forward=ranks(f[0]),reverse=ranks(b),end=ranks(selected),offset=offset,stride=1,segments=diag,disagree=diff,frames=len(d),swaps=swaps(selected),track=selected.round(1).tolist())
if __name__=='__main__':
    Path('fullrate').mkdir(exist_ok=True)
    for k in keys:
        if real(k):
            p=Path('fullrate',k+'.json')
            if p.exists():continue
            while not Path('base',k+'.json').exists():time.sleep(5)
            r=dense(k)
            p.write_text(json.dumps(r))
            print(k,r['end'],flush=True)
