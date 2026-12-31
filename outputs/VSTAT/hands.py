from features import *
def det(f):
    # Respond to curved bright cup rims across the table
    f=cv.resize(f,(384,216))
    g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
    a=cv.subtract(g,cv.GaussianBlur(g,(11,11),2.4))
    a=np.minimum(a,18)
    t=np.zeros((16,35),np.uint8)
    cv.ellipse(t,(17,3),(15,9),0,0,180,15,2)
    v=cv.matchTemplate(a[81:],t,cv.TM_CCORR_NORMED)
    out=[]
    for j in range(8):
        _,s,_,(x,y)=cv.minMaxLoc(v)
        out.append([17+x,y+93,round(s,3)]);cv.circle(v,(x,y),19,-1,-1)
    col=cv.subtract(f[:,:,2],f[:,:,0])[113:174]
    scores=[int((col[:,x-28:x+28]>27).sum()) for x in (116,207,298)]
    return [scores,out]
def extract(r):
    if r['source_task']!='shell_game':return
    id=r['id'];p=Path('measure',id+'.json')
    if p.exists():return
    cap=cv.VideoCapture('videos/'+id+'.mp4')
    data=[]
    while cap.grab():
        if int(cap.get(1))%2==1:data.append(det(cap.retrieve()[1]))
    p.write_text(json.dumps(data));print(id,len(data),flush=True)
def real_track(m):
    from solve import track
    s=int(np.argmax(np.median([x[0] for x in m[:max(1,len(m)//60)]],axis=0)))
    obs=[x[1] for x in m]
    obs[0]=[[x,149,1] for x in (116,207,298)]
    return track(obs,s,True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(extract,sorted(rows,key=lambda r:not dev(r))))
