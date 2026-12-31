"""Generate discrete sensor truth and smoothly animated, paired turntable clips."""
from trial import *
import math,numpy as np, cv2 as cv,subprocess,concurrent.futures as cf
cv.setNumThreads(1)
N,FPS,W,H=240,24,576,400
C=(288,200);R=142
def put(path,obj):Path(path).write_text(json.dumps(obj,indent=1),encoding='utf8')
def generate():
    rng=random.Random(492831)
    questions=dict(before='Which pod flashed red immediately before the central blue signal?',after='Which pod flashed red immediately after the central blue signal?',repeat='Which pod flashed red twice during the entire recording? Count a continuous flash only once.')
    cases=[]
    for typ,question in questions.items():
        letters=rng.sample(range(4),4)
        for p in range(4):
            ids=rng.sample(range(1,5),4)
            order=rng.sample(range(1,5),4)
            # Assign answers via the order of choices, then render the corresponding worlds.
            a,b=order[letters[p]],order[letters[(p+1)%4]]
            beacon=rng.choice([2,3])
            varied=beacon+(-1 if typ=='before' else 1) if typ!='repeat' else rng.choice([i for i in range(6)if i!=beacon])
            others=ids if typ=='repeat'else [rng.randint(1,4) for _ in range(4)]
            seq=[None if i==beacon else -1 if i==varied else others.pop(0) for i in range(6)]
            mid=[23+38*i+rng.randint(-4,4) for i in range(6)]
            widths=[rng.choice([4,5,6,7,8]) for _ in mid]
            starts=[m-w//2 for m,w in zip(mid,widths)]
            stops=[x+w for x,w in zip(starts,widths)]
            steps=[rng.choice([-1,1]) for _ in range(5)]
            prompt='Four identical pods travel together on a rotating ring. Pod numbers are visible at the start. Each retains its identity. Red means a pod lights up. The central signal lights up blue once.\n'+question+'\n'+'\n'.join('('+c+') Pod '+str(i)for c,i in zip('ABCD',order))
            for side,answer in enumerate([a,b]):
                events=[dict(start=x,end=y-1,pod=(answer if i==varied else v),lamp='blue'if v is None else 'red')for i,(x,y,v) in enumerate(zip(starts,stops,seq))]
                cases.append(dict(pair=typ+str(p+1),variant=side,query=typ,question=prompt,choices=order,answer='ABCD'[order.index(answer)],varied=varied,events=events,steps=steps))
    rng.shuffle(cases)
    return {f's{i+1:02d}':v for i,v in enumerate(cases)}
def state(v,f):
    events=v['events']; angle=-math.pi/2
    for j,step in enumerate(v['steps']):
        a=events[j]['end']+2;b=events[j+1]['start']-2
        t=min(1,max(0,(f-a)/(b-a)))
        angle+=step*math.pi/2*(3*t*t-2*t*t*t)
    pts=[[round(C[0]+R*math.cos(angle+j*math.pi/2)),round(C[1]+R*math.sin(angle+j*math.pi/2))]for j in range(4)]
    e=next((e for e in events if e['start']<=f<=e['end']),{})
    return dict(frame=f,xy=pts,lit=e.get('pod'),blue=e.get('lamp')=='blue')
def disk(im,p,r,color,thick=-1):cv.circle(im,tuple(p),r,color,thick,cv.LINE_AA)
def backdrop():
    y,x=np.mgrid[0:H,0:W]
    glow=np.exp(-((y-180)**2+(x-280)**2)/90000)
    im=np.uint8(np.array([33,23,17])+glow[:,:,None]*np.array([26,24,20]))
    for j in range(24,H,32):
        for i in range(16,W,32):disk(im,(i,j),1,(65,51,35))
    for radius,color,width in [(177,(62,55,40),1),(168,(80,67,46),2),(R,(29,22,15),46),(R,(67,54,36),3),(115,(82,70,50),2),(74,(73,62,41),1),(51,(21,17,12),-1),(45,(148,124,79),3)]:
        disk(im,C,radius,color,width)
    for k in range(60):
        d=k*math.pi/30
        pt=lambda r:(round(C[0]+r*math.cos(d)),round(C[1]+r*math.sin(d)))
        cv.line(im,pt(169),pt(182 if k%5==0 else 174),(131,115,83),2,cv.LINE_AA)
    return im
back=backdrop()
def draw(s,track=False):
    im=back.copy()
    disk(im,C,39,(255,110,5)if s['blue'] else (53,43,32))
    if s['blue']:disk(im,C,32,(255,177,67),3)
    for i,(x,y)in enumerate(s['xy'],1):
        p=(x,y); hot=s['lit']==i
        disk(im,(x+3,y+6),43,(16,14,9))
        disk(im,p,43,(178,161,131))
        disk(im,p,40,(45,37,30))
        disk(im,p,35,(38,39,250)if hot else (222,220,210))
        disk(im,p,31,(68,79,255)if hot else (249,248,239),2)
        if track or s['frame']<14:
            cv.putText(im,str(i),(x-16,y+19),cv.FONT_HERSHEY_DUPLEX,1.60,(255,255,255) if hot else (31,27,22),4,cv.LINE_AA)
    return im
def render(item):
    k,v=item
    states=[state(v,f)for f in range(N)]
    put('truth/'+k+'.json',states)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-vcodec','libx264','-crf','16','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart','videos/'+k+'.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE)as proc:
        for st in states:proc.stdin.write(draw(st).tobytes())
    assert proc.returncode==0
    print(k,flush=True)
if __name__=='__main__':
    for d in ['videos','truth']:Path(d).mkdir(exist_ok=True)
    data=generate();put('labels.json',data)
    with cf.ThreadPoolExecutor(3)as pool:list(pool.map(render,data.items()))
