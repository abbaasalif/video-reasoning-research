from core import *
from concurrent.futures import ThreadPoolExecutor
def real_d(f):
    f=cv.resize(f,(384,216),interpolation=cv.INTER_AREA)
    g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
    # A pale textured table and a white rim. Scoring signed high-pass curved edges
    # rejects flat bright regions and rewards a darker interior on their upper side.
    a=np.clip(g.astype('float32')-cv.GaussianBlur(g,(9,9),1.65),-9,16)
    v=np.full(g.shape,-1.,np.float32)
    for w,h in [(15,9),(17,11),(14,8)]:
        t=np.zeros((19,39),np.float32)
        cv.ellipse(t,(19,15-h),(w,h),0,0,180,1,2)
        t=cv.GaussianBlur(t,(5,5),.85)
        t-=cv.GaussianBlur(t,(9,9),2)
        b=cv.matchTemplate(a[76:],t,cv.TM_CCORR_NORMED)
        np.maximum(v[91:91+b.shape[0],19:-19],b,out=v[91:91+b.shape[0],19:-19])
    avg=cv.blur(g,(17,8))
    # A cup bottom has white material immediately above and table just below.
    v[18:]-=np.clip((avg[:-18].astype(float)-230)*.018,0,.38)
    v[14:]-=np.clip((178-avg[:-14].astype(float))*.007,0,.28)
    v[:105,:]=-1
    # High confidence cup tops add a second vote, including when the base is hidden
    for c in cv.findContours((g>241).astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]:
        x,y,w,h=cv.boundingRect(c)
        if not (15<=w<=36 and 8<=h<=26 and y>60 and cv.contourArea(c)>120):continue
        X=round(192+(x+w/2-192)*.937);Y=round(y+h/2+39)
        if Y>=216:continue
        v[max(0,Y-5):Y+6,X-6:X+7]+=.22
        v[Y,X]=max(v[Y,X],.42)
    out=[]
    for _ in range(8):
        _,s,_,(x,y)=cv.minMaxLoc(v)
        out.append([x,y,round(s,4)])
        cv.circle(v,(x,y),21,-1,-1)
    col=cv.subtract(f[:,:,2],f[:,:,0])[112:175]
    return out,[int((col[:,x-28:x+28]>27).sum()) for x in (116,207,298)]
def synth(f,ctx):
    a=cv.resize(f,(160,160),interpolation=cv.INTER_AREA)
    if not ctx:ctx.append(a[48:92,63:97].copy())
    # Perspective changes projected scale with depth. Correlate each band separately.
    a=cv.copyMakeBorder(a,18,18,18,18,cv.BORDER_REPLICATE)
    v=np.zeros((160,160),np.float32)
    for lo,hi,w,h in [(18,57,14,19),(53,94,17,22),(90,148,20,26)]:
        t=cv.resize(ctx[0],(w*2,h*2))
        z=cv.matchTemplate(a[lo+18-h:hi+17+h],t,cv.TM_CCOEFF_NORMED)
        b=v[lo:hi,w-18+max(0,18-w):min(160,179-w)]
        np.maximum(b,z[:,max(0,18-w):max(0,18-w)+b.shape[1]],out=b)
    out=[]
    for _ in range(7):
        _,s,_,(x,y)=cv.minMaxLoc(v)
        out.append([x,y,round(s,4)])
        cv.circle(v,(x,y),21,-1,-1)
    return out,[0,1,0]
def process(k):
    p=Path('measure',k+'.json')
    if p.exists():return
    det=[];start=[];ctx=[]
    for i,f in enumerate(read(k)):
        d,v=real_d(f) if real(k) else synth(f,ctx)
        if i<20:start.append(v)
        det.append(d)
    p.write_text(json.dumps(dict(start=int(np.argmax(np.median(start,axis=0))),det=det)))
    print(k,len(det),flush=True)
if __name__=='__main__':
    Path('measure').mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as th:list(th.map(process,keys))
