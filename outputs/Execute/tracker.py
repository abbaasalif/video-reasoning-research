"""Time-symmetric crossing detection from observed pixels only."""
import cv2 as cv
import numpy as np
from engine import Event,nth
ranges=dict(R=((0,0,185),(110,115,255)),G=((0,160,0),(120,255,115)),B=((180,0,0),(255,145,115)),Y=((0,160,170),(125,255,255)))
def trajectory(x,bounds):
    coords=[]
    for f in x:
        m=cv.moments(cv.inRange(f,*bounds),binaryImage=True)
        coords.append(m['m10']/m['m00'] if m['m00']>=8 else np.nan)
    known=np.flatnonzero(np.isfinite(coords))
    if not len(known):return np.full(len(x),np.nan)
    return np.interp(np.arange(len(x)),known,np.array(coords)[known])
def crossings(offset):
    # Zero-band contacts plus sign changes that skip the zero band.
    events=[]
    for t,v in enumerate(offset):
        if abs(v)<=6:
            if (not t or abs(offset[t-1])>=abs(v)) and (t==len(offset)-1 or abs(offset[t+1])>=abs(v)):events.append(float(t))
        elif t and abs(offset[t-1])>6 and v*offset[t-1]<0:
            events.append(t-abs(v)/(abs(v)+abs(offset[t-1])))
    return events
def detect(x,moving=True):
    flashes=[t for t,f in enumerate(x) if cv.countNonZero(cv.inRange(f[:22,:24],(225,225,225),(255,255,255)))>8]
    if len(flashes)!=(3 if moving else 1):return '??',None,[]
    ref=Event('flash',flashes[len(flashes)//2])
    line=trajectory(x,((188,188,188),(192,192,192))) if moving else 80
    events=[Event(k,float(t)) for k,bounds in ranges.items() for t in crossings(trajectory(x,bounds)-line)]
    ans=[nth(events,ref,r,2 if moving else 1) for r in ('before','after')]
    return ''.join(e.name if e else '?' for e in ans),ref.t,sorted((round(e.t,4),e.name) for e in events)
