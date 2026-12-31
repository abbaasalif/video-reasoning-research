"""Additional MuJoCo families. Physically separate foreground screens cast shadows."""
from simulate import coord,Path,mj,np,json
def scene(kind,seed):
    rng=np.random.default_rng(seed);r=rng.uniform
    bodies=[];objs=[];init=[]
    def add(pos,size,velocity=None,axis=None,angle=0,spring=0,offset=(0,0,0),name='object',elastic=False):
        typ='box'if len(size)==3 else 'sphere'
        mat=r(.08,.96,3)**1.7
        if velocity is None:joint=''
        elif axis is None:
            joint='<freejoint/>';init.append((None,velocity))
        else:
            joint=f'<joint type="slide" axis="{coord(axis)}" damping=".014" stiffness="{spring}"/>'
            init.append((angle,velocity))
        geom=f'<geom type="{typ}" size="{coord(size)}" density="450" friction=".48 .001 .001" solref=".007 {0.25 if elastic else 0.72}"/>'
        bodies.append(f'<body pos="{coord(pos)}">{joint}{geom}</body>')
        objs.append(dict(shape=typ,size=list(size),rgb=mat.tolist(),role=name))
    if kind in ['scatter','rebound']:
        for s in [-1,1]:
            add([s*.54,0,.055],[.015,.35,.055],name='rim',elastic=True)
            add([0,s*.35,.055],[.56,.015,.055],name='rim',elastic=True)
        if kind=='scatter':
            for i in range(4):add([r(-.14,.14),-.24+i*.16,.056],[.018,.022,.056],name='post')
        for i in range(6):
            a=.039
            add([(-1)**i*.38,-.255+i*.098,.078 if kind=='scatter'else r(.1,.57)],[a],[(-1)**(i+1)*r(.44,1.1),r(-.28,.28),r(.1,.56)],elastic=kind=='rebound')
    elif kind=='curtain':
        for i in range(4):
            add([(-1)**i*.48,-.07+i*.094,.055],[.044],[(-1)**(i+1)*r(.35,.58),0,0])
        add([r(-.13,.13),-.21,.14],[r(.05,.12),.015,.14],name='screen')
    elif kind in ['spring','shutter']:
        for i in range(4):
            size=[r(.03,.049)] if i%2 else [.042,.035,.036]
            add([0,.08,.07+i*.147],size,r(-.6,.6),[1,0,0],(-1)**i*r(.26,.45),r(.8,3.6))
        if kind=='shutter':
            add([0,-.13,.32],[.078,.015,.32],r(-.6,.6),[1,0,0],r(-.19,.19),8,name='screen')
    xml='<mujoco><option timestep=".001" integrator="implicitfast"/><worldbody><geom type="plane" size="2 2 .1"/>'+''.join(bodies)+'</worldbody></mujoco>'
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
    for j,(q,v)in enumerate(init):
        h=m.jnt_dofadr[j]
        if q is None:d.qvel[h:h+3]=v
        else:d.qpos[m.jnt_qposadr[j]]=q;d.qvel[h]=v
    frames=[]
    for t in range(80):
        mj.mj_forward(m,d)
        frames.append(np.column_stack([d.geom_xpos[1:],d.geom_xmat[1:]]).tolist());mj.mj_step(m,d,nstep=40)
    assert d.time>3.19 and np.isfinite(frames).all()
    eye=[r(-.16,.16),r(-2,-1.65),r(.43,.65)]if kind in ('shutter','spring','curtain')else[r(-.45,.45),r(-1.75,-1.3),r(1.,1.8)]
    return dict(seed=seed,engine=mj.__version__,objects=objs,frames=frames,eye=eye,floor=(r(.13,.68,3)**1.6).tolist())
if __name__=='__main__':
    for j,kind in enumerate(['scatter','curtain','rebound','spring','shutter']):
        dest=Path('scenes')/('train'if j<3 else 'test');dest.mkdir(parents=True,exist_ok=True)
        for i in range(8):(dest/f'{kind}{i}.json').write_text(json.dumps(scene(kind,660800+j*100+i)))
        print(kind,mj.__version__)

