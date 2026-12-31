"""Numerical Python expression interpreter. No dynamic execution, imports, external paths or attribute traversal."""
import ast,re
from vision import *
HELP="""Write ONE short Python expression to inspect video evidence. Output code only, without comments, max 45 tokens. frames(start,end) samples 12 RGB views between two time percentages 0..100 from a 96-frame bank. crop(views,x1,y1,x2,y2) uses percent coordinates 0..100 from top left. motion(views) crops around local change. gray(views) makes grayscale. OpenCV calls operate elementwise on views. Allowed cv2.absdiff(views,views), cv2.Canny(views,low,high), cv2.flip(views,axis), cv2.convertScaleAbs(views,alpha,beta). Nest operations freely within this list. Example syntax: crop(frames(0,100),10,5,85,90). Choose the region, time and computation yourself. Do not answer yet."""
class Clip:
    def __init__(self,x,times):
        if len(x)!=12 or any(not isinstance(im,np.ndarray) or im.size==0 for im in x):raise ValueError()
        self.x=x;self.t=times
def num(x,lo=0,hi=100):
    if not isinstance(x,(int,float)) or not lo<=x<=hi:raise ValueError()
    return x
def bgr(a):return cv.cvtColor(a,cv.COLOR_GRAY2BGR) if a.ndim==2 else a
def gray(a):return cv.cvtColor(a,cv.COLOR_BGR2GRAY) if a.ndim==3 else a
def interpret(s,bank,ids):
    s=s.strip()
    if len(s)>2000:raise ValueError()
    code=re.search(r'\x60\x60\x60(?:python|py)?\s*(.*?)\x60\x60\x60',s,re.S|re.I)
    s=(code[1] if code else s).strip(' \x60\n')
    tree=ast.parse(s)
    if len(list(ast.walk(tree)))>85:raise ValueError()
    env={}
    def call(n):
        if isinstance(n,ast.Name) and n.id in env:return env[n.id]
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):return num(n.value,-255,255)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):return -num(call(n.operand),0,255)
        if not isinstance(n,ast.Call) or n.keywords:raise ValueError()
        name=ast.unparse(n.func)
        args=[call(a) for a in n.args]
        if name=='frames':
            a,b=args
            ix=np.linspace(num(a)*.95,num(b)*.95,12).round().astype(int)
            return Clip([bank[i]for i in ix],[ids[i]for i in ix])
        v,*p=args
        if not isinstance(v,Clip):raise ValueError()
        def each(fn):return Clip([fn(im) for im in v.x],v.t)
        if name=='crop':
            a,b,c,d=[num(x)/100 for x in p]
            if a>=c or b>=d:raise ValueError()
            return each(lambda im:im[int(b*len(im)):int(d*len(im)),int(a*im.shape[1]):int(c*im.shape[1])])
        if name=='gray' and not p:return each(gray)
        if name=='motion' and not p:
            result=[]
            for i,x in enumerate(v.x):
                y=v.x[max(i-1,0)] if i else v.x[1]
                h,w=x.shape[:2]
                _,_,_,(u,j)=cv.minMaxLoc(cv.blur(cv.absdiff(gray(x),gray(y)),(max(w//6,1),max(h//6,1))))
                a=max(0,min(u-w//4,w//2));b=max(0,min(j-h//4,h//2))
                result.append(x[b:b+h//2,a:a+w//2])
            return Clip(result,v.t)
        if name=='cv2.absdiff' and len(p)==1:
            other=p[0]
            return Clip([cv.absdiff(a,b)for a,b in zip(v.x,other.x)], [str(a)+'-'+str(b) for a,b in zip(v.t,other.t)])
        if name=='cv2.flip' and len(p)==1:return each(lambda x:cv.flip(x,int(num(p[0],-1,1))))
        if name=='cv2.Canny' and len(p)==2:return each(lambda x:cv.Canny(gray(x),num(p[0],0,255),num(p[1],0,255)))
        if name=='cv2.convertScaleAbs' and len(p)==2:return each(lambda x:cv.convertScaleAbs(x,alpha=num(p[0],-20,20),beta=num(p[1],-255,255)))
        raise ValueError()
    for line in tree.body:
        if isinstance(line,ast.Expr):result=call(line.value)
        elif isinstance(line,ast.Assign) and len(line.targets)==1 and isinstance(line.targets[0],ast.Name):env[line.targets[0].id]=result=call(line.value)
        else:raise ValueError()
    if not isinstance(result,Clip):raise ValueError()
    return result,ast.unparse(tree)
def run(r,output):
    try:
        img=cv.imread('bank/'+r['k']+'.jpg')
        if img is None:raise FileNotFoundError()
        v,code=interpret(output,np.stack(np.vsplit(img,96)),r['frames'])
        b=jpeg(grid([('F'+str(t),bgr(im))for t,im in zip(v.t,v.x)],4,222,156))
        h=sha(b);Path('derived').mkdir(exist_ok=True)
        Path('derived',h+'.jpg').write_bytes(b)
        return dict(ok=True,h=h,code=code,ids=v.t)
    except FileNotFoundError:raise
    except Exception as e:return dict(ok=False,error=type(e).__name__)

