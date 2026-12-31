"""Shared conditions, prompts and frozen pixel processing. No access to keys."""
from trial import *
import numpy as np,cv2 as cv
from functools import lru_cache
cv.setNumThreads(1)
TAGS=['gpt','astra','claude','sonnet','gemini','neon','qwen25','qwen3','qwen35','qwen4','smol','muse']
def cases():return sorted(p.stem for p in Path('clips').glob('*.npz'))
def arms(tag):
    return list("XYCDEFG")+([] if tag in TAGS[:4] else ['A','B'])
def restore(x):
    # Local nearest pixel fill from up to two steps. Nonblack pixels are observed.
    y=x.copy()
    for dt in [-1,1,-2,2]:
        for t in range(len(x)):
            if 0<=t+dt<len(x):
                miss=(y[t]==0).all(axis=2)
                y[t][miss]=x[t+dt][miss]
    return y
def track(x,r):
    # Estimate each colored track from visible fragments, filling absent observations from the local replay.
    ranges=dict(R=((0,0,185),(110,115,255)),G=((0,160,0),(120,255,115)),B=((180,0,0),(255,145,115)),Y=((0,160,170),(125,255,255)))
    lines=[]; flash=[];gates=[]
    for t,f in enumerate(x):
        flash.append(cv.countNonZero(cv.inRange(f[:22,:24],(225,225,225),(255,255,255))))
        m=cv.moments(cv.inRange(f,(188,188,188),(192,192,192)),binaryImage=True)
        gates.append(m['m10']/m['m00'] if m['m00']>=8 else np.nan)
    times=np.arange(20);ok=np.isfinite(gates)
    gates=np.interp(times,times[ok],np.array(gates)[ok]) if ok.any() else np.full(20,80)
    lines.append('Flash candidate frames '+str([t for t,w in enumerate(flash) if w>8]))
    for c,(lo,hi) in ranges.items():
        pos=[]
        for t,f in enumerate(x):
            m=cv.moments(cv.inRange(f,lo,hi),binaryImage=True)
            if m['m00']<8:m=cv.moments(cv.inRange(r[t],lo,hi),binaryImage=True)
            pos.append(round(m['m10']/m['m00']-gates[t]+80) if m['m00'] else None)
        hits=[]
        for t,v in enumerate(pos):
            if v is None:continue
            if abs(v-80)<=6 and (t==0 or pos[t-1] is None or abs(pos[t-1]-80)>abs(v-80)) and (t==19 or pos[t+1] is None or abs(pos[t+1]-80)>=abs(v-80)):hits.append(t)
            elif t and pos[t-1]!=None and (v-80)*(pos[t-1]-80)<0 and min(abs(v-80),abs(pos[t-1]-80))>6:
                hits.append(t if abs(v-80)<abs(pos[t-1]-80) else t-1)
        lines.append(c+' gate candidate frames '+str(hits))
    return '. '.join(lines)+'.'
def boards(x):
    return [np.vstack([np.hstack(x[k:k+5]) for k in (j,j+5)]) for j in (0,10)]
@lru_cache(24)
def pixels(uid):
    with np.load('clips/'+uid+'.npz',allow_pickle=False) as z:
        x=z['mask'];r=restore(x)
        return z['clean'],x,r,track(x,r)
def media(uid,arm):
    clean,m,r,_=pixels(uid)
    if arm in 'AB':return clean if arm=='A' else m
    if arm=='C':return m
    return boards(clean if arm=='X' else r if arm in 'FG' else m)
def digest(x):return hashlib.sha256(np.asarray(x).tobytes()).hexdigest()
question="""Four colored disks move horizontally in separate lanes. The vertical gray gate MOVES sideways. Count an event when a disk CENTER meets the gate, in either direction. Disks can return. The small white square in the top left flashes three times. Use the MIDDLE flash. Which disk met the gate SECOND TO LAST before that flash, and which met it SECOND after? Skip the closest event on each side. Count repeat crossings individually. R red, G green, B blue, Y yellow. Ignore small gray dots. Black regions are missing pixels. Frames are numbered 0 to 19."""
formatting="Reply only with two letters in BEFORE then AFTER order. Use ? for an unknown letter."
codeinfo="""You have one Python tool call to inspect the exact 20 masked frames. Write a short runnable Python program only, without markdown. Print concise measurements to help you answer in a second turn. Preloaded: frames, a uint8 BGR numpy array shaped (20,144,160,3), numpy as np and OpenCV as cv2. No imports needed. Available: loops, indexing, slicing, lists, comprehensions, dicts, arithmetic, print, range, enumerate, zip, len, int, float, round, abs, sum, min, max, sorted, list, tuple, str, np.array, np.where, np.nonzero, np.mean, np.median, np.sum, np.argmax, np.argmin, np.max, np.min, np.any, np.all, np.abs, np.uint8, np.int32, np.float32, cv2.inRange, cv2.moments, cv2.countNonZero, cv2.cvtColor, cv2.COLOR_BGR2HSV, cv2.boundingRect, cv2.findNonZero, cv2.split, cv2.mean. No files, functions, or while loops. Keep under 340 tokens."""
hint="""Strategy hint: find frames with bright white in the top-left patch. Estimate the moving gray gate x from pixels near BGR (190,190,190). Track each color centroid relative to the gate. Print near-zero offsets with times and the flashes. Select the second event in each direction from the middle flash."""
def prompt(uid,arm,feedback=None):
    layout='Watch the 20 frames chronologically.' if arm in 'ABC' else 'Two sheets show 20 frames chronologically. Read each sheet left to right across the top row of 5, then the bottom row of 5. Read the first sheet before the second.'
    p=layout+'\n'+question+'\n'
    if arm=='G':p+='OpenCV tracking memory (estimated, may contain errors): '+pixels(uid)[3]+'\n'
    if arm in 'DE':
        if feedback is None:return p+codeinfo+('\n'+hint if arm=='E' else '')
        p+='Your Python program and its output follow. Treat these as fallible evidence.\n'+feedback+'\n'
    return p+formatting
def jobs(tag,select=None):
    js=[(uid,a) for uid in cases() for a in arms(tag) if not select or a in select]
    random.Random(892).shuffle(js)
    return js
def decision(tag,uid,arm,calls,tool):
    return dict(id=uid,arm=arm,tag=tag,hash=digest(media(uid,arm)),calls=calls,tool=tool,output=calls[-1]['output'])


