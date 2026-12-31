import mitsuba as mi, subprocess, numpy as np,json,time
from pathlib import Path
mi.set_variant('cuda_ad_rgb')
T=mi.ScalarTransform4f
denoise=mi.OptixDenoiser(input_size=[480,320])
def rgb(x):return dict(type='rgb',value=x)
def look(eye):return T.look_at(origin=eye,target=[0,0,.19],up=[0,0,1])
def render(scene):
    dest=Path(scene.parent.name)/(scene.stem+'.mp4');dest.parent.mkdir(exist_ok=True)
    if dest.exists():return
    start=time.time()
    w=json.loads(scene.read_text());r=np.random.default_rng(w['seed'])
    d=dict(type='scene',integrator=dict(type='path',max_depth=4),
           sensor=dict(type='perspective',fov=44,fov_axis='x',to_world=look(w['eye']),film=dict(type='hdrfilm',width=480,height=320,rfilter=dict(type='tent')),sampler=dict(type='independent',sample_count=8)),
           sky=dict(type='constant',radiance=rgb([.28,.32,.41])))
    u,v=np.mgrid[:900,:1200]
    tex=(1+.12*np.sin(u*.44+np.sin(v*.035)+u*v*.000014)+r.normal(0,.095,u.shape))[:,:,None]*w['floor']
    d['ground']=dict(type='rectangle',to_world=T.scale([3,3,1]),bsdf=dict(type='diffuse',reflectance=dict(type='bitmap',bitmap=mi.Bitmap(np.float32(tex.clip(.001,1))),raw=True)))
    for j,(eye,p) in enumerate([([-.7,-.51,1.6],7),([.7,.5,1.5],4)]):
        d['light'+str(j)]=dict(type='rectangle',to_world=look(eye)@T.scale([.39,.62,1]),emitter=dict(type='area',radiance=rgb([p,p,p])))
    def tf(obj,pose):
        a=np.eye(4);a[:3,3]=pose[:3];a[:3,:3]=np.array(pose[3:]).reshape(3,3)
        return T(a)@T.scale(obj['size'] if len(obj['size'])==3 else obj['size'][0])
    for i,o in enumerate(w['objects']):
        d['asset'+str(i)]=dict(type='shapegroup',mesh=dict(type='cube' if o['shape']=='box' else 'sphere',bsdf=dict(type='roughplastic',alpha=float(r.uniform(.06,.35)),diffuse_reflectance=rgb(o['rgb']))))
        d['part'+str(i)]=dict(type='instance',asset=dict(type='ref',id='asset'+str(i)),to_world=tf(o,w['frames'][0][i]))
    sc=mi.load_dict(d,optimize=False);par=mi.traverse(sc)
    keys=['part%d.to_world'%i for i in range(len(w['objects']))];par.keep(keys);assert len(par)==len(keys)
    tmp=dest.with_suffix('.tmp.mp4')
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x320','-r','25','-i','-','-an','-vcodec','libx264','-crf','16','-preset','veryfast','-threads','3','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)as p:
        for poses in w['frames']:
            for k,obj,pose in zip(keys,w['objects'],poses):
                par[k]=tf(obj,pose)
            par.update()
            im=denoise(mi.render(sc,seed=343,spp=8)).numpy()
            p.stdin.write(np.uint8(np.clip(255*np.maximum(im,0)**(1/2.2)+.5,0,255)).tobytes())
    assert p.returncode==0;tmp.replace(dest);print(dest,round(time.time()-start,1),flush=True)
if __name__=='__main__':
    for split in ['train','test']:
        for f in sorted(Path('scenes',split).glob('*.json')):render(f)






