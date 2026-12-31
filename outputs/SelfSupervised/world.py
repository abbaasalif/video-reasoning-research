"""SI units. Sloped pin board in a frame aligned to the surface. All movement comes from MuJoCo."""
import numpy as np, json,math,random
from pathlib import Path
R=.024; P=.012; X=.60; Y=.35
FPS=40; DT=1/1600; N=112
GATES=(-.124,.385)
COLORS=['red','blue','yellow','white']
def save(p,o):Path(p).write_text(json.dumps(o,indent=1),encoding='utf8')
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def mjcf(pins,dt=DT):
    # Walls and floor match the rendered geometry. Talbot-like staggered pin field.
    s=f"""<mujoco model="Marble table">
<option timestep="{dt}" gravity="3.03 0 -9.3303" integrator="implicitfast" cone="elliptic" impratio="5" iterations="50" tolerance="1e-10"/>
<default><geom condim="6" friction="0.235 0.00018 0.00011" solref=".0028 .45" solimp=".94 .99 .001" /></default>
<worldbody>
<geom name="felt" type="box" size=".6 .35 .025" pos="0 0 -.025" solref=".003 .9" />
"""
    for j,side in enumerate([1,-1]):
        s+=f'<geom name="side{j}" type="box" size=".60 .024 .037" pos="0 {side*(Y+.024)} .022" />\n'
        s+=f'<geom name="end{j}" type="box" size=".024 .398 .037" pos="{side*(X+.024)} 0 .022" solref=".005 .95"/>\n'
    for i,(x,y) in enumerate(pins):
        s+=f'<geom name="pin{i}" type="cylinder" size="{P} .028" pos="{x} {y} .028"/>\n'
    for i,c in enumerate(COLORS):
        s+=f'<body name="{c}" pos="-.52 {-.24+.16*i} {R}"><freejoint/><geom name="{c}" type="sphere" size="{R}" mass=".085" /></body>\n'
    return s+'</worldbody></mujoco>'
def build(pins,dt=DT):
    import mujoco as mj
    return mj.MjModel.from_xml_string(mjcf(pins,dt))
def simulate(m,ys,full=False):
    import mujoco as mj
    dt=m.opt.timestep;step=round(1/FPS/dt)
    d=mj.MjData(m);q=d.qpos.reshape(4,7)
    q[:,1]=ys
    if not full:
        from mujoco import rollout
        initial=np.zeros((1,mj.mj_stateSize(m,mj.mjtState.mjSTATE_FULLPHYSICS)))
        mj.mj_getState(m,d,initial[0],mj.mjtState.mjSTATE_FULLPHYSICS)
        samples=rollout.rollout(m,d,initial,nstep=N*step)[0][0,:,1:29:7]
        hit=np.full((4,2),np.nan)
        for j,x in enumerate(GATES):
            for k in range(4):
                indices=np.flatnonzero(samples[:,k]>=x)
                if len(indices):
                    i=indices[0]
                    hit[k,j]=(i+(x-samples[i-1,k])/(samples[i,k]-samples[i-1,k]))*dt
        return hit,None,None
    hit=np.full((4,2),np.nan);traj=[];contacts=[];active=set()
    for i in range(N*step):
        if i%step==0:traj.append(q.copy())
        before=q[:,0].copy()
        mj.mj_step(m,d)
        if full:
            now=set()
            for c in d.contact:
                g1,g2=sorted((int(c.geom1),int(c.geom2)))
                if g1==0 or g2==0:continue
                now.add((g1,g2))
                if (g1,g2) not in active:contacts.append([round(d.time,6),m.geom(g1).name,m.geom(g2).name])
            active=now
        for j,x in enumerate(GATES):
            for k in np.flatnonzero((before<x)&(q[:,0]>=x)&np.isnan(hit[:,j])):
                hit[k,j]=(i+(x-before[k])/(q[k,0]-before[k]))*dt
        if not full and i%100==0 and np.isfinite(hit).all():break
    return hit,np.array(traj),contacts
def answer(t,typ,ref):
    idx=np.argsort(t[:,1]).tolist()
    if typ=='duration':return int(np.argmax(t[:,1]-t[:,0]))
    j=idx.index(ref)+(-1 if typ=='before'else 1)
    return idx[j]if 0<=j<4 else -1
def valid(t):
    if not np.isfinite(t).all()or t[:,1].max()>2.57:return False
    return min(np.diff(np.sort(t[:,1])))>.047 and min(np.diff(np.sort(t[:,0])))>.004 and np.ptp(t[:,1])>.235 and (t[:,0].max()<t[:,1].min())
def field(rng):
    # The first deflectors are upstream of the white timing stripe.
    return [(round(x+rng.uniform(-.011,.011),5),round(y+rng.uniform(-.029,.029),5))for j,x in enumerate([-.419,-.236,-.052,.119,.275])for y in ([-.24,-.08,.08,.24]if j%2==0 else [-.286,-.145,0,.145,.286]) if rng.random()<.93]
def find(seed):
    typ,p=seed;rng=random.Random(456122+p+1000*['before','after','duration'].index(typ))
    for attempt in range(190):
        pins=field(rng);m=build(pins)
        ys=[-.24+j*.16+rng.uniform(-.046,.046)for j in range(4)];rng.shuffle(ys)
        k=rng.randrange(4)
        validset=[]
        for dy in rng.sample([i*.008 for i in range(-8,9)],17):
            trial=ys.copy();trial[k]+=dy
            if min(np.diff(np.sort(trial)))<.065 or max(map(abs,trial))>.303:continue
            t,_,_=simulate(m,trial)
            if not valid(t):continue
            if typ=='duration' and np.diff(sorted(t[:,1]-t[:,0]))[-1]<.12:continue
            for prev,u in validset:
                if abs(prev[k]-trial[k])>.055:continue
                for ref in rng.sample(range(4),4):
                    a,b=answer(t,typ,ref),answer(u,typ,ref)
                    if a==b or min(a,b)<0:continue
                    if typ=='duration' and a==np.argmax(t[:,1]) and b==np.argmax(u[:,1]):continue
                    # Repeat the world with a smaller step to reject unstable labels.
                    fine=build(pins,DT/2)
                    for z,h in [(trial,a),(prev,b)]:
                        v,_,_=simulate(fine,z)
                        if not np.isfinite(v).all()or answer(v,typ,ref)!=h:break
                    else:
                        print(typ,p,'found',attempt,flush=True)
                        return dict(query=typ,index=p,ref=ref,pins=pins,ys=[trial,prev],changed=k,answers=[a,b])
            validset.append((trial,t))
    raise ValueError(seed)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(7)as ex:
        out=list(ex.map(find,[(a,i)for a in ['before','after','duration']for i in range(4)]))
    save('worlds.json',out)


