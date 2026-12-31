from score import *
def inspect(k):
    r=logs[k]
    cap=cv.VideoCapture(str(src/'videos'/(k+'.mp4')))
    seq=r['track'];idx=np.linspace(0,len(seq)-1,12).astype(int)
    picks={int((j+r['offset'])*r['stride']):j for j in idx}
    fs=[]
    for i in range(max(picks)+1):
        cap.grab()
        if i not in picks:continue
        f=cv.resize(cap.retrieve()[1],(384,216) if real(k) else (240,240),interpolation=cv.INTER_AREA)
        for j,(x,y) in enumerate(seq[picks[i]]):
            pt=(int(x),int(y)) if real(k) else (round(x*1.5),round(y*1.5))
            cv.circle(f,pt,8,(25,25,25),4)
            cv.circle(f,pt,8,(100,240,245) if j==r['start'] else (255,175,10),2)
        cv.putText(f,str(i),(5,18),cv.FONT_HERSHEY_PLAIN,1,(10,10,230),2)
        fs.append(f)
    cv.imwrite('audit/'+k+'.jpg',sheet(fs,3 if real(k) else 4))
Path('audit').mkdir(exist_ok=True)
for k in sys.argv[1:]:inspect(k)
