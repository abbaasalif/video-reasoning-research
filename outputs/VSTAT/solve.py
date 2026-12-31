from features import *
from itertools import permutations
names=['Left','Center','Right']
def dice(m,q):
    colors=['Red','Yellow','Green','Blue','Pink','White']
    opp=['Pink','Blue','White','Yellow','Red','Green']
    target=re.search(r'\*\*(\w+)\*\*',q).group(1)
    ts=[];top=[];bottom=[]
    for t in range(2,500,25):
        i=round(t*(len(m)-1)/499)
        if len(m)>60:i=min(range(i-1,i+3),key=lambda j:m[j][4])
        x,y,w,h,d,*a=m[i]
        c=int(np.argmax(a)) if max(a)>(120 if np.argmax(a) in [0,1] else 60) else 5
        top.append(colors[c]);ts.append(i)
    pair=dict(zip(colors,opp))
    bottom=[pair[c] for c in top]
    n=sum(b==target and (i==0 or bottom[i-1]!=b) for i,b in enumerate(bottom))
    msg='Opposite faces are Red/Pink, Green/White and Blue/Yellow. Detected top colors at successive resting positions, starting with the initial state, are '+', '.join(top)+'.'
    return str(n),msg,dict(frames=ts,top=top,bottom=bottom)
def tilt(m,q):
    corner=int(re.search('placed at corner ([1-4])',q).group(1))
    cycle=[(0,0),(1,0),(1,1),(0,1)]
    x,y=cycle[corner-1]
    tilts=[];states=[corner];ts=[]
    scale=(len(m)-1)/467 if len(m)==60 else 1
    for t in np.linspace(116,(len(m)-1)/scale-47,6):
        inds=[i for i in range(len(m)) if abs(i/scale-t)<13]
        h,sl=np.median([(m[i][3],m[i][5]-m[i][4]) for i in inds],axis=0)
        if sl>4:x=1;d='right'
        elif sl< -4:x=0;d='left'
        elif h<45:y=0;d='up'
        else:y=1;d='down'
        ts.append(inds[len(inds)//2]);tilts.append(d);states.append(cycle.index((x,y))+1)
    return str(states[-1]),'Detected downhill directions in order are '+', '.join(tilts)+'. Each tilt takes the ball to that edge and preserves the other coordinate.',dict(frames=ts,tilts=tilts,states=states)
def track(m,start,real=False):
    n=len(m)
    pts=np.array(sorted(m[0][:3]))[:,:2].copy()
    vel=pts*0
    history=[pts.tolist()]; order=[0,1,2];swaps=[]
    for i,a in enumerate(m[1:],1):
        b=np.array(a,float);p=pts+vel
        dist=np.linalg.norm(p[:,None]-b[None,:,:2],axis=2)
        costs=dist+(1-b[None,:,2])*(32 if n==60 else 15)
        if real:
            costs+=np.maximum(0,125-b[None,:,1])*.85
        perm=assign(len(b))
        s=costs[np.arange(3),perm].sum(1)
        j=perm[np.argmin(s)]
        obs=b[j,:2]
        ok=(dist[np.arange(3),j]<(85 if n==60 else 24))&(b[j,2]>.32)
        new=np.where(ok[:,None],obs,pts+.65*vel)
        if real:
            new=obs
            vel=np.clip(vel,-10,10)
        vel=.32*vel+.68*(new-pts)
        if real:vel=np.clip(vel,-18,18)
        pts=new
        history.append(pts.tolist())
        neworder=sorted(order,key=lambda k:pts[k,0])
        for dest,k in enumerate(neworder):
            old=order.index(k)
            while old>dest:
                swaps.append([i,old-1,old]);order[old-1],order[old]=order[old],order[old-1];old-=1
    return describe(start,swaps,history)
from functools import lru_cache
@lru_cache(None)
def assign(n):return np.array(list(permutations(range(n),3)))
def describe(start,swaps,history):
    state=start;states=[start];events=[]
    for i,a,b in swaps:
        state=b if state==a else a if state==b else state
        states.append(state)
        events.append('LC' if a==0 else 'CR')
    msg='The target starts at '+names[start]+'. Detected changes in screen order follow. LC exchanges the current left and center cups and CR exchanges center and right. Apply every exchange in order, including camera-induced changes. '+' '.join(events)
    return names[state],msg,dict(start=start,swaps=swaps,states=states,tracks=history)
def solve(r,m):
    k=r['source_task']
    if k=='dice':return dice(m,r['question'])
    if k=='tilt_v2':return tilt(m,r['question'])
    if k=='shell_game_rotate':return track(m,1)
    from hands import real_track
    return real_track(m)
if __name__=='__main__':
    for r in rows:
        if dev(r) and r['source_task']!='shell_game':
            a,b,c=solve(r,json.loads(Path('measure',r['id']+'.json').read_text()))
            print(r['id'],a,b[-155:])
