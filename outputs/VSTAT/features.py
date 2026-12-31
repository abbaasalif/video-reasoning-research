from prepare import *
def feature(f,k,ctx):
    if k=='dice':
        mask=cv.inRange(f,(0,0,0),(85,85,85))
        x,y,w,h=cv.boundingRect(max(cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0],key=cv.contourArea))
        d=cv.countNonZero(cv.absdiff(mask,ctx.get('prev',mask)))
        ctx['prev']=mask
        hsv=cv.cvtColor(f[y:y+int(w*.43),x+int(w*.22):x+int(w*.78)],cv.COLOR_BGR2HSV)
        H,S,V=cv.split(hsv)
        hue=H[(S>100)&(V>120)]
        a=np.bincount(hue,minlength=180)
        c=[sum(a[:12])+sum(a[168:]),sum(a[12:39]),sum(a[39:80]),sum(a[80:126]),sum(a[126:168])]
        return [x,y,w,h,d,*map(int,c)]
    if k=='tilt_v2':
        b,g,r=cv.split(f)
        m=((r>150)&(cv.subtract(r,b)>14)).astype('uint8')
        x,y,w,h=cv.boundingRect(m)
        p=[np.where(m[:,j])[0] for j in [138,182]]
        return [x,y,w,h]+[int(np.median(v)) if len(v) else 0 for v in p]
    if k=='shell_game_rotate':
        f=cv.resize(f,(160,160))
        if not ctx:
            ctx['tpl']=f[48:92,63:97].copy()
        a=cv.matchTemplate(f,ctx['tpl'],cv.TM_CCOEFF_NORMED)
        out=[]
        for z in range(5):
            _,val,_,(x,y)=cv.minMaxLoc(a)
            out.append([x+17,y+22,round(val,3)])
            cv.circle(a,(x,y),20,-1,-1)
        return out
def extract(r):
    id=r['id'];k=r['source_task']
    path=Path('measure',id+'.json')
    if path.exists():return
    if k=='shell_game':return
    ctx={};ff=[]
    for f in frames(id):ff.append(feature(f,k,ctx))
    path.write_text(json.dumps(ff))
    print(id,len(ff),flush=True)
def sparse(j,k):
    ctx={};out=[]
    for h in j['hashes']:
        a=cv.imread('cache/'+h+'.jpg')
        for row in np.vsplit(a,4):
            for f in np.hsplit(row,5):
                out.append(feature(cv.resize(f,(320,320)),k,ctx))
    return out
if __name__=='__main__':
    Path('measure').mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(extract,sorted(rows,key=lambda r:(not dev(r),not subset(r),r['video_id']))))
