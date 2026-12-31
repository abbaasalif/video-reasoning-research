"""Post-render checks only. This code never participates in inference."""
from world import *
import cv2 as cv
import csv
def read_crossings(k):
    cap=cv.VideoCapture('videos/'+k+'.mp4')
    # Localize colored regions on the encoded image, independently of the simulated poses.
    eye=np.array([0,-.39,1.82]);v=np.array([0,0,.012])-eye;v/=np.linalg.norm(v)
    right=np.array([1.,0,0]);up=np.cross(right,v);f=384/math.tan(math.radians(21))
    times=np.full((4,2),np.nan)
    last=[None]*4
    for i in range(N):
        ok,im=cap.read();assert ok
        hsv=cv.cvtColor(im,cv.COLOR_BGR2HSV)
        hue,sat,val=cv.split(hsv)
        checks=[((hue<8)|(hue>170))&(sat>125)&(val>100), (hue>102)&(hue<132)&(sat>100)&(val>100), (hue>=16)&(hue<36)&(sat>126)&(val>138), (sat<56)&(val>162)]
        for c,mask in enumerate(checks):
            if np.isfinite(times[c]).all():continue
            mask[:46]=False;mask[442:]=False;mask[:,:57]=False;mask[:,711:]=False
            d=cv.distanceTransform(mask.astype('uint8'),cv.DIST_L2,5)
            _,size,_,(u,h)=cv.minMaxLoc(d)
            if size<7:continue
            ray=v+(u+.5-384)/f*right+(240-h-.5)/f*up
            x=ray[0]*(R-eye[2])/ray[2]
            if last[c]is not None:
                t0,x0=last[c]
                for b,g in enumerate(GATES):
                    if x0<g<=x and np.isnan(times[c,b]):
                        times[c,b]=(t0+(i-t0)*(g-x0)/(x-x0))/FPS
            last[c]=i,x
    cap.release()
    return times
def main():
    rows=[]
    for k,w in load('labels.json').items():
        tr=load('truth/'+k+'.json')
        t=np.array(tr['crossings']);fine=np.array(tr['half_step'])
        obs=read_crossings(k)
        check=bool(np.isfinite(obs).all()and answer(obs,w['query'],w['ref'])==w['expected'])
        for (c,j),v in np.ndenumerate(t):
            rows.append(dict(clip=k,marble=COLORS[c],gate=['first','finish'][j],time=v,finer=fine[c,j],decoded=obs[c,j],difference_ms=round(1000*abs(v-obs[c,j]),2),agrees=check))
        if not check or not np.isfinite(obs).all()or np.max(abs(obs-t))>.04:print(k,check,np.round(obs-t,3))
    with open('crossings.csv','w',newline='')as f:
        writer=csv.DictWriter(f,list(rows[0]));writer.writeheader();writer.writerows(rows)
    print('Pixel check',len(rows),'crossings, matching clips',sum(r['agrees']for r in rows)//8)
if __name__=='__main__':main()
