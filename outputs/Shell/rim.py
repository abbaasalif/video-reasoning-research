from core import *
from concurrent.futures import ThreadPoolExecutor
def mask():
    t=np.zeros((15,33),np.float32)
    cv.ellipse(t,(16,1),(15,10),0,10,170,1,1)
    return t/t.sum()
kernel=mask()
def det(f):
    g=cv.resize(cv.cvtColor(f[405:,:,:],cv.COLOR_BGR2GRAY),(384,135),interpolation=cv.INTER_LINEAR)
    # thin, bright, concave-up arc and a mid-tone cup body above it
    q=g.astype(np.float32)
    hi=np.clip(q-cv.blur(q,(3,7)),0,18)
    strength=cv.filter2D(hi,-1,kernel,anchor=(16,11))
    body=cv.blur(q,(17,9));table=cv.blur(q,(17,5))
    strength[12:]-=np.maximum(0,(body[:-12]-220)*.25)+np.maximum(0,(185-body[:-12])*.15)
    strength[:-6]-=np.maximum(0,(204-table[6:])*.13)
    strength[:20]=0;strength[:,:50]=0;strength[:,355:]=0
    for c in cv.findContours((g>241).astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]:
        x,y,w,h=cv.boundingRect(c)
        if 15<=w<=36 and 7<=h<=26 and cv.contourArea(c)>120:
            X=round(192+(x+w/2-192)*.937);Y=round(y+h/2+39)
            if Y>=135:continue
            strength[Y-6:Y+7,X-6:X+7]+=2
            strength[Y,X]=max(strength[Y,X],6)
    out=[]
    for _ in range(6):
        _,s,_,(x,y)=cv.minMaxLoc(strength)
        out.append([x,y+81,round(min(1,s/10),3)])
        cv.circle(strength,(x,y),24,-1,-1)
    return out
def extract(k):
    p=Path('rim',k+'.json')
    if p.exists():return
    cap=cv.VideoCapture(str(src/'videos'/(k+'.mp4')))
    out=[]
    while cap.grab():
        if int(cap.get(1))%2==1:out.append(det(cap.retrieve()[1]))
    p.write_text(json.dumps(out))
    print(k,len(out),flush=True)
if __name__=='__main__':
    Path('rim').mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(extract,[k for k in keys if real(k)]))
