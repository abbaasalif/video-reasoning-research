"""Mitsuba path tracing of recorded MuJoCo poses. No graphics drive the dynamics."""
from world import *
import time,sys,subprocess
import cv2 as cv
import mitsuba as mi
mi.set_variant('cuda_ad_rgb')
import drjit as dr
T=mi.ScalarTransform4f
W,H=768,480
SPP=24
denoise=mi.OptixDenoiser(input_size=[W,H])
def rgb(x):return dict(type='rgb',value=list(x))
def matte(x):return dict(type='diffuse',reflectance=rgb(x))
def plastic(x,alpha=.14):
    return dict(type='roughplastic',alpha=alpha,distribution='ggx',diffuse_reflectance=rgb(x),int_ior=1.51)
def metal(x,a):return dict(type='roughconductor',material='none',alpha=a,distribution='ggx',specular_reflectance=rgb(x))
def texture(seed,wood=False):
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[:840,:1440]
    n=rng.normal(size=x.shape)
    if wood:
        grain=np.sin(.27*y+.8*np.sin(x*.009)+.07*x+np.sin(.07*y+x*.017))
        a=np.array([.26,.103,.039])*(.94+.22*grain+.16*n+.14*np.sin(.066*y+.6*np.sin(x*.01)))[:,:,None]
    else:
        a=np.array([.034,.158,.222])*(.98+.19*n+.045*np.sin(.55*y-.3*x))[:,:,None]
        # A straight line and a two-row chequered inlay. Centers in MuJoCo coordinates.
        for j,gate in enumerate(GATES):
            ix=round((gate/1.2+.5)*1440)
            if not j:
                a[:,ix-5:ix+5]=[.82,.85,.76]
            else:
                for d in range(2):
                    a[:,ix+(d-1)*15:ix+d*15]=np.where(((y[:,:15]//15+d)%2)[...,None],[.83,.87,.77],[.006,.012,.016])
    return dict(type='bitmap',bitmap=mi.Bitmap(np.ascontiguousarray(a.clip(.001,1).astype('f'))),raw=True)
def make(w,q,spp):
    def look(o,a):return T.look_at(origin=o,target=a,up=[0,1,0])
    s=dict(type='scene',integrator=dict(type='path',max_depth=4,rr_depth=3),
           sensor=dict(type='perspective',fov=42,fov_axis='x',to_world=look([.07,-.34,1.85],[0,0,.012]),
                        film=dict(type='hdrfilm',width=W,height=H,rfilter=dict(type='tent')),sampler=dict(type='independent',sample_count=spp)),
           sky=dict(type='constant',radiance=rgb([.30,.35,.44])))
    def shape(name,typ,tf,mat,**kw):s[name]=dict(type=typ,to_world=tf,bsdf=mat,**kw)
    def box(name,pos,size,mat):shape(name,'cube',T.translate(pos)@T.scale(size),mat)
    def cyl(name,pos,rad,h,mat):shape(name,'cylinder',T.translate(pos)@T.scale([rad,rad,h]),mat)
    def cap(name,pos,rad,mat):shape(name,'disk',T.translate(pos)@T.scale([rad,rad,1]),mat)
    wood=dict(type='roughplastic',alpha=.24,diffuse_reflectance=texture(4,True))
    brass=metal([.87,.56,.23],.21);edge=metal([.45,.245,.12],.3)
    rail=plastic([.071,.029,.013],.3)
    box('base',[0,0,-.045],[.657,.405,.027],rail)
    box('table',[0,0,-.102],[3,3,.025],matte([.10,.081,.059]))
    shape('cloth','rectangle',T.scale([X,Y,1]),dict(type='diffuse',reflectance=texture(177)))
    for j,d in enumerate([-1,1]):
        box('rim'+str(j),[0,d*.374,.019],[X,.024,.040],wood)
        box('cap'+str(j),[d*.624,0,.019],[.024,.398,.04],wood)
        box('stripe'+str(j),[0,d*.388,.0592],[X,.00165,.00025],brass)
        box('trim'+str(j),[d*.638,0,.0592],[.0015,.388,.00025],brass)
        for a in range(-4,5):
            cap('stud%d_%d'%(a,j),[a*.13,d*.368,.0593],.0048,brass)
    for j,(x,y)in enumerate(w['pins']):
        a=str(j)
        cyl('pin'+a,[x,y,0],P,.055,brass)
        cap('top'+a,[x,y,.055],P,edge)
        cap('face'+a,[x,y,.0551],P*.89,brass)
        cap('axis'+a,[x,y,.0552],P*.29,rail)
    for i,c in enumerate([[.75,.021,.013],[.013,.088,.71],[.93,.56,.009],[.89,.88,.82]]):
        shape('ball'+str(i),'sphere',T.translate(q[i,:3])@T.scale(R),plastic(c,.038))
    for i,(pos,scale,power)in enumerate([([-.52,.26,1.18],[.54,.24,1],[3.6,3.7,4.2]),([.64,-.1,1.25],[.15,.46,1],[2.6,2.85,3.25]),([.1,-.48,.9],[.12,.041,1],[14.,14.,14.])]):
        s['light'+str(i)]=dict(type='rectangle',to_world=look(pos,[0,0,0])@T.scale(scale),emitter=dict(type='area',radiance=rgb(power)))
    scene=mi.load_dict(s,optimize=False)
    params=mi.traverse(scene);params.keep(['ball%d.to_world'%j for j in range(4)])
    assert len(params)==4,list(params.keys())
    return scene,params
def draw(scene,params,q,spp):
    for j in range(4):params['ball%d.to_world'%j]=T.translate(q[j,:3])@T.scale(R)
    params.update()
    buf=mi.render(scene,seed=421,spp=spp)
    a=denoise(buf).numpy()
    im=np.uint8(np.clip(255*np.maximum(a,0)**(1/2.2)+.5,0,255))
    return im
def render(k,w,spp,test=False):
    start=time.time();q=np.array(load('truth/'+k+'.json')['pose'])
    sc,p=make(w,q[0],spp)
    if test:
        for i in [0,29,42,65]:
            im=draw(sc,p,q[i],spp);cv.imwrite('preview%d.png'%i,im[:,:,::-1]);print(i,time.time()-start,flush=True)
        return
    path=Path('videos',k+'.mp4')
    if path.exists():return
    tmp=path.with_suffix('.tmp.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-vcodec','libx264','-crf','15','-preset','veryfast','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE)as proc:
        for pose in q:proc.stdin.write(draw(sc,p,pose,spp).tobytes())
    assert proc.returncode==0
    tmp.replace(path);print(k,round(time.time()-start,2),flush=True)
if __name__=='__main__':
    Path('videos').mkdir(exist_ok=True)
    for k,w in load('labels.json').items():
        render(k,w,SPP,'--test'in sys.argv)
        if '--test'in sys.argv:break



