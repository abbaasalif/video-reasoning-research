"""MuJoCo scene generator. Only rendered videos cross the training boundary."""
import json, numpy as np, mujoco as mj
from pathlib import Path
def coord(v):return ' '.join(str(float(t))for t in v)
def simulate(kind,seed):
    rng=np.random.default_rng(seed);r=rng.uniform
    objects=[];bodies=[];init=[]
    def add(shape,size,pos,velocity=None,axis=None,offset=(0,0,0),angle=0):
        if shape=='sphere':size=[size]
        color=r(.03,.93,3)**1.6
        geom=f'<geom type="{shape}" size="{coord(size)}" pos="{coord(offset)}" density="650" friction=".5 .004 .001" solref=".006 .65"/>'
        if axis is not None:
            joint=f'<joint type="hinge" axis="{coord(axis)}" damping=".001"/>'
            init.append((angle,velocity))
        elif velocity is not None:
            joint='<freejoint/>'
            init.append((None,velocity))
        else:joint=''
        bodies.append(f'<body pos="{coord(pos)}">{joint}{geom}</body>')
        objects.append(dict(shape=shape,size=list(size),rgb=color.tolist()))
    if kind=='swing':
        for x in np.linspace(-.45,.45,3):
            add('box',[r(.035,.062),.04,r(.085,.165)],[x,r(-.15,.15),.47],r(-2,2),[0,1,0],[0,0,-.18],r(-1.2,1.2))
    if kind=='fall':
        for i in range(7):
            add('box',r(.031,.076,3),[r(-.22,.22),r(-.13,.13),.09+.16*i],r(-.23,.23,3))
    if kind=='glide':
        for i in range(6):
            a=2*np.pi*i/6
            x,y=.38*np.cos(a),.28*np.sin(a)
            radius=r(.035,.069)
            add('sphere',radius,[x,y,radius+.001],[-x*r(2,4),-y*r(2,4),0])
    if kind=='cascade':
        for i in range(12):
            add('box',[.012,.053,.105],[-.49+i*.083,r(-.04,.04),.1051],[r(.45,.88) if i==0 else 0,0,0])
    if kind=='rotor':
        for i in range(3):
            add('box',[r(.115,.175),r(.015,.04),.037],[(i-1)*.36,r(-.11,.11),.19],r(3,10)*(-1)**i,[0,0,1],angle=r(0,4))
        for i in range(4):add('sphere',.048,[r(-.38,.38),-.31+.18*i,.4+i*.165],[0,0,0])
    xml='<mujoco><option timestep=".001" integrator="implicitfast"/><worldbody><geom type="plane" size="2 2 .1"/>'+''.join(bodies)+'</worldbody></mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m);assert len(init)==m.njnt
    for i,(q,v)in enumerate(init):
        if q is None:d.qvel[m.jnt_dofadr[i]:m.jnt_dofadr[i]+3]=v
        else:d.qvel[m.jnt_dofadr[i]]=v;d.qpos[m.jnt_qposadr[i]]=q
    frames=[]
    for t in range(80):
        mj.mj_forward(m,d)
        frames.append(np.column_stack([d.geom_xpos[1:],d.geom_xmat[1:]]).tolist())
        mj.mj_step(m,d,nstep=40)
    assert d.time>3.19 and np.isfinite(frames).all()
    return dict(seed=seed,engine=mj.__version__,objects=objects,frames=frames,eye=[r(-.44,.44),r(-1.8,-1.25),r(.88,1.81)],floor=(r(.13,.6,3)**1.6).tolist())
if __name__=='__main__':
    for j,kind in enumerate(['swing','fall','glide','cascade','rotor']):
        dest=Path('scenes')/('train' if j<3 else 'test');dest.mkdir(parents=True,exist_ok=True)
        for i in range(8):
            (dest/f'{kind}{i}.json').write_text(json.dumps(simulate(kind,200701+100*j+i)))
        print(kind,mj.__version__)

