"""Paired histories with shared controls outside the intervention. SI units, MuJoCo 3.3.7."""
import mujoco as mj,numpy as np,time
from pathlib import Path
def build():
    objects=[];motors=[]
    for i in range(6):
        def joint(k,axis,mode='slide'):
            n=f'j{i}_{k}'
            motors.append(f'<position joint="{n}" kp="{170 if k<2 else 0.65}" kv="{7.6 if k<2 else .035}"/>')
            return f'<joint name="{n}" axis="{axis}" type="{mode}"/>'
        joints=joint(0,'1 0 0')+joint(1,'0 1 0')+joint(2,'0 0 1','hinge')
        shape=['sphere','box','cylinder'][i%3];size=['.047','.065 .034 .027','.045 .034'][i%3]
        objects.append(f'<body name="item{i}" pos="0 0 .06">{joints}<geom name="g{i}" type="{shape}" size="{size}" mass=".09"/><geom name="tip{i}" type="box" size=".017 .007 .006" pos=".016 0 .044" mass=".002" contype="0" conaffinity="0"/></body>')
    return mj.MjModel.from_xml_string(f"""<mujoco>
    <option timestep=".0025" integrator="implicitfast" gravity="0 0 -9.81"/>
    <visual><global offwidth="224" offheight="160"/><quality offsamples="2" shadowsize="256"/><headlight diffuse=".55 .55 .55" ambient=".4 .4 .4"/></visual>
    <asset><texture name="tiles" type="2d" builtin="checker" width="256" height="256" rgb1=".42 .37 .29" rgb2=".5 .46 .38"/>
    <material name="mat" texture="tiles" texrepeat="10 10" texuniform="true"/></asset>
    <worldbody><light pos=".8 -.8 1.8" dir="-.3 .4 -1"/>
    <geom type="plane" size="2 2 .1" material="mat"/>
    <geom name="screen" type="box" size=".068 .27 .01" pos="0 0 .18" rgba=".3 .34 .39 1" contype="0" conaffinity="0"/>
    {''.join(objects)}</worldbody><actuator>{''.join(motors)}</actuator></mujoco>""")
def history(i,m,r):
    rng=np.random.default_rng(781633+i)
    n=40;step=int(rng.integers(17,30))
    initial=np.array([[x,y,0.]for y in (-.14,.14)for x in (-.315,0,.315)])
    initial[:,:2]+=rng.uniform(-.035,.035,(6,2));initial[:,2]=rng.uniform(-2,2,6)
    for j in range(6):
        m.geom('g%d'%j).rgba[:3]=rng.uniform(.09,.95,3)
        m.geom('tip%d'%j).rgba[:3]=rng.uniform(.2,.95,3)
    m.geom('screen').rgba[3]=1 if i%3==1 else 0
    m.geom('screen').pos[0]=rng.uniform(-.25,.25)
    cam=mj.MjvCamera();mj.mjv_defaultCamera(cam);cam.lookat[:]=[0,0,.05]
    az,el,dist=rng.uniform(65,115),rng.uniform(-86,-49),rng.uniform(.94,1.18)
    yaw,pan=rng.uniform(-11,11),rng.uniform(-.09,.09)
    t=np.linspace(0,1,n)
    def pulse(t,a,w):return np.sin(np.pi*np.clip((t-a)/w,0,1))**2
    paths=np.broadcast_to(initial,(2,n,6,3)).copy()
    order=rng.permutation(6)
    # Nuisance movements in both worlds. Only the rendered images are used by training.
    for j in order[2:]:
        excursion=rng.uniform([-.17,-.13,-2],[.17,.13,2])
        paths[:,:,j]+=pulse(t,rng.uniform(.01,.52),rng.uniform(.22,.43))[:,None]*excursion
    mode=i%4 if i<48 else (i%4 if i<56 else 4)
    start,width=rng.uniform(.035,.4),rng.uniform(.27,.46)
    end=min(.91,start+width)
    amp=rng.uniform(.12,.245);angle=rng.uniform(0,2*np.pi)
    vec=np.array([amp*np.cos(angle),amp*np.sin(angle),rng.uniform(-3,3)])
    inv=np.array([-vec[1],vec[0],-vec[2]])
    wave=pulse(t,start,end-start)[:,None]
    for h in (0,1):
        sign=1-2*h
        j,k=order[:2]
        if mode==0:paths[h,:,j]+=sign*wave*vec
        if mode==1:paths[h,:,order[h]]+=wave*vec
        if mode==2:
            paths[h,:,j]+=pulse(t,.05+.36*h,.39)[:,None]*vec
            paths[h,:,k]+=pulse(t,.41-.36*h,.39)[:,None]*inv
        if mode==3:paths[h,:,j]+=wave*(vec if h==0 else inv)
        if mode==4:paths[h,:,j]+=wave*vec+sign*inv*wave*np.sin(2*np.pi*(t[:,None]-start)/(end-start))
    imgs=[]
    for h in (0,1):
        d=mj.MjData(m);d.qpos[:]=initial.ravel();d.ctrl[:]=d.qpos;mj.mj_forward(m,d)
        seq=[]
        for f,frac in enumerate(t):
            d.ctrl[:]=paths[h,f].ravel();mj.mj_step(m,d,nstep=step)
            cam.azimuth=az+(0 if i%4==0 else yaw*frac)
            cam.elevation=el;cam.distance=dist*(1+.09*np.sin(4*frac)*(i%3==2))
            cam.lookat[0]=pan*np.sin(np.pi*frac)*(i%2)
            r.update_scene(d,camera=cam)
            seq.append(r.render().copy())
        imgs.append(seq)
    images=np.array(imgs)
    assert np.array_equal(images[0,0],images[1,0]) and np.any(images[0]!=images[1])
    return images,mode
if __name__=='__main__':
    out=Path('pairs');out.mkdir(exist_ok=True)
    m=build()
    with mj.Renderer(m,height=128,width=192)as r:
        for i in range(64):
            dest=out/f'p{i:02d}.npz'
            if dest.is_file():continue
            start=time.time();ims,mode=history(i,m,r)
            tmp=out/'partial.npz';np.savez_compressed(tmp,rgb=ims);tmp.replace(dest)
            print(i,mode,round(time.time()-start,2),flush=True)
