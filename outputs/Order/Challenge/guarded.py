"""Small Python AST interpreter for an allowlisted numerical subset. No exec, imports, filesystem or network."""
import ast,operator as op,time,re,math,warnings
import numpy as np,cv2
from types import SimpleNamespace
def subset(mod,names):return SimpleNamespace(**{n:getattr(mod,n) for n in names.split()})
NM=subset(np,'array asarray zeros where nonzero argwhere mean median sum argmax argmin max min any all abs uint8 int32 int16 float32 float64 round count_nonzero average std diff clip unique logical_and logical_or stack concatenate')
CM=subset(cv2,'inRange moments countNonZero cvtColor COLOR_BGR2HSV COLOR_BGR2GRAY COLOR_BGR2RGB boundingRect findNonZero split mean bitwise_and bitwise_or minMaxLoc')
B={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv,ast.FloorDiv:op.floordiv,ast.Mod:op.mod,ast.BitAnd:op.and_,ast.BitOr:op.or_,ast.BitXor:op.xor,ast.Gt:op.gt,ast.Lt:op.lt,ast.GtE:op.ge,ast.LtE:op.le,ast.Eq:op.eq,ast.NotEq:op.ne,ast.In:lambda a,b:a in b,ast.NotIn:lambda a,b:a not in b,ast.Is:op.is_,ast.IsNot:op.is_not}
U={ast.USub:op.neg,ast.UAdd:op.pos,ast.Invert:op.invert,ast.Not:op.not_}
class Skip(Exception):pass
class Stop(Exception):pass
def check(test):
    if not test:raise ValueError('unsupported operation or limit')
def run(source,frames):
    start=time.monotonic();out=[];budget=70000
    def emit(*items,sep=' ',end='\n'):
        if sum(map(len,out))>2100:return
        out.append((sep.join(str(x)[:2000] for x in items)+end)[:2100])
    builtins=dict(print=emit,range=range,enumerate=enumerate,zip=zip,len=len,int=int,float=float,round=round,abs=abs,sum=sum,min=min,max=max,sorted=sorted,list=list,tuple=tuple,str=str,dict=dict,bool=bool,any=any,all=all,reversed=reversed)
    env=dict(frames=frames.copy(),np=NM,cv2=CM,**builtins)
    def bind(n,v):
        if isinstance(n,ast.Name):
            check(not n.id.startswith('_') and n.id not in ('np','cv2'))
            env[n.id]=v
        elif isinstance(n,(ast.Tuple,ast.List)):
            check(len(n.elts)==len(v))
            for i,x in zip(n.elts,v):bind(i,x)
        elif isinstance(n,ast.Subscript):
            d=ev(n.value);check(type(d) in (dict,list));d[ev(n.slice)]=v
        else:raise ValueError('assignment')
    def block(stmts):
        for node in stmts:ev(node)
    def ev(n):
        nonlocal budget
        budget-=1
        check(budget>0 and time.monotonic()-start<3)
        v=step(n)
        if isinstance(v,(list,tuple,range,dict,str)):check(len(v)<=6000)
        if isinstance(v,(np.ndarray,np.generic)):
            check(v.size<=2000000 and v.dtype.kind in 'biuf')
        if type(v)==int:check(v.bit_length()<=128)
        return v
    def step(n):
        if n is None:return None
        if isinstance(n,ast.Name):return env[n.id]
        if isinstance(n,ast.Constant):
            check(type(n.value) in (str,int,float,bool,type(None),type(Ellipsis)))
            return n.value
        if isinstance(n,ast.Expr):return ev(n.value)
        if isinstance(n,ast.List):return [ev(a) for a in n.elts]
        if isinstance(n,ast.Tuple):return tuple(ev(a) for a in n.elts)
        if isinstance(n,ast.Dict):return {ev(k):ev(v) for k,v in zip(n.keys,n.values)}
        if isinstance(n,ast.Subscript):
            obj=ev(n.value);idx=ev(n.slice)
            check(isinstance(obj,(np.ndarray,np.generic,list,str,tuple,dict,range)))
            if isinstance(idx,tuple):check(sum(isinstance(z,(np.ndarray,list)) for z in idx)<=1)
            return obj[idx]
        if isinstance(n,ast.Slice):return slice(ev(n.lower),ev(n.upper),ev(n.step))
        if isinstance(n,ast.Attribute):
            name=n.attr;obj=ev(n.value);check(not name.startswith('_'))
            if obj is NM or obj is CM:return vars(obj)[name]
            if isinstance(obj,(np.ndarray,np.generic)):check(name in 'shape size mean sum max min argmax argmin any all astype nonzero round tolist item flatten'.split())
            elif isinstance(obj,str):check(name=='join')
            elif isinstance(obj,dict):check(name in ('items','keys','values','get','setdefault'))
            elif isinstance(obj,list):check(name in ('append','index','count','sort'))
            else:raise ValueError('attribute')
            return getattr(obj,name)
        if isinstance(n,ast.Call):
            f=ev(n.func)
            check(callable(f) and isinstance(n.func,(ast.Name,ast.Attribute)))
            args=[]
            for a in n.args:
                if isinstance(a,ast.Starred):
                    vals=ev(a.value);check(type(vals) in (list,tuple) and len(vals)<24);args.extend(vals)
                else:args.append(ev(a))
            kw={k.arg:ev(k.value) for k in n.keywords}
            check(all(k and not k.startswith('_') and k not in ('out','dst','like','offset','buffer') for k in kw))
            if f is range:check(len(range(*args))<=2000)
            if f is getattr(CM,'cvtColor'):check(len(args)==2 and not kw and args[1] in (CM.COLOR_BGR2HSV,CM.COLOR_BGR2GRAY,CM.COLOR_BGR2RGB))
            if 'dtype' in kw:check(any(kw['dtype'] is v for v in (np.uint8,np.int16,np.int32,np.float32,np.float64,int,float,bool)))
            if isinstance(n.func,ast.Attribute) and n.func.attr=='astype':check(args and any(args[0] is v for v in (np.uint8,np.int16,np.int32,np.float32,np.float64,int,float,bool)))
            if f is NM.array or f is NM.asarray or f is NM.zeros:
                check(len(args) in (1,2) and all(k=='dtype' for k in kw))
                if len(args)==2:check(any(args[1] is v for v in (np.uint8,np.int16,np.int32,np.float32,np.float64,int,float,bool)))
                if f is NM.zeros:
                    dims=args[0] if isinstance(args[0],(list,tuple)) else [args[0]]
                    check(len(dims)<=4 and all(type(v)==int and 0<v<=2000000 for v in dims) and math.prod(dims)<=2000000)
            if f is NM.where or f is NM.logical_and or f is NM.logical_or:
                check(math.prod(np.broadcast_shapes(*(np.shape(v) for v in args)))<=2000000)
            if f is list or f is tuple or f is sorted or f is dict:
                if args and isinstance(args[0],np.ndarray):check(len(args[0])<6000)
            return f(*args,**kw)
        if isinstance(n,ast.Assign):
            val=ev(n.value)
            for target in n.targets:bind(target,val)
            return
        if isinstance(n,(ast.AugAssign,ast.BinOp)):
            a=ev(n.target if isinstance(n,ast.AugAssign) else n.left);b=ev(n.value if isinstance(n,ast.AugAssign) else n.right)
            if isinstance(a,(list,str,tuple)) or isinstance(b,(list,str,tuple)):check(isinstance(n.op,ast.Add) and type(a)==type(b))
            if isinstance(a,np.ndarray) and isinstance(b,np.ndarray):check(math.prod(np.broadcast_shapes(a.shape,b.shape))<=2000000)
            if isinstance(n.op,ast.Pow):check(type(b)==int and 0<=b<=4);v=a**b
            else:v=B[type(n.op)](a,b)
            if isinstance(n,ast.AugAssign):bind(n.target,v);return
            return v
        if isinstance(n,ast.UnaryOp):return U[type(n.op)](ev(n.operand))
        if isinstance(n,ast.Compare):
            a=ev(n.left)
            for i,(o,el) in enumerate(zip(n.ops,n.comparators)):
                b=ev(el)
                if isinstance(a,np.ndarray) and isinstance(b,np.ndarray):check(math.prod(np.broadcast_shapes(a.shape,b.shape))<=2000000)
                v=B[type(o)](a,b);a=b
                if i<len(n.ops)-1 and not v:return v
            return v
        if isinstance(n,ast.BoolOp):
            for i,item in enumerate(n.values):
                v=ev(item)
                if i==len(n.values)-1 or bool(v)==isinstance(n.op,ast.Or):return v
        if isinstance(n,ast.IfExp):return ev(n.body if ev(n.test) else n.orelse)
        if isinstance(n,ast.If):return block(n.body if ev(n.test) else n.orelse)
        if isinstance(n,ast.For):
            for x in ev(n.iter):
                bind(n.target,x)
                try:block(n.body)
                except Skip:continue
                except Stop:break
            else:block(n.orelse)
            return
        if isinstance(n,ast.Continue):raise Skip()
        if isinstance(n,ast.Break):raise Stop()
        if isinstance(n,(ast.ListComp,ast.GeneratorExp,ast.DictComp)):
            old=env.copy();check(len(n.generators)==1);g=n.generators[0]
            res={} if isinstance(n,ast.DictComp) else []
            for x in ev(g.iter):
                bind(g.target,x)
                if all(ev(c) for c in g.ifs):
                    if type(res)==list:res.append(ev(n.elt))
                    else:res[ev(n.key)]=ev(n.value)
                    check(len(res)<2001)
            env.clear();env.update(old)
            return res
        if isinstance(n,ast.JoinedStr):return ''.join(str(ev(x)) for x in n.values)
        if isinstance(n,ast.FormattedValue):
            fmt=ev(n.format_spec) or '';check(re.fullmatch(r'[.0-9df]{0,4}',fmt));return format(ev(n.value),fmt)
        if isinstance(n,ast.Import):
            for x in n.names:check(x.name in ('cv2','numpy'));env[x.asname or x.name]=NM if x.name=='numpy' else CM
            return
        if isinstance(n,ast.Pass):return
        raise ValueError(type(n).__name__+' unsupported')
    check(len(source)<=6000)
    block(ast.parse(source).body)
    return ''.join(out).strip()[:1800]
def inspect_code(text,frames):
    d=_inspect(text,frames)
    d['feedback']=d['source'][:1800]+'\nOutput:\n'+d['feedback']
    return d
def _inspect(text,frames):
    src=text.strip()
    m=re.search(r'```(?:python|py)?\s*\n(.*?)(?:```|$)',src,re.S|re.I)
    if m:src=m[1].strip()
    try:
        with warnings.catch_warnings(),np.errstate(all='ignore'):
            warnings.simplefilter('ignore')
            obs=run(src,frames)
        return dict(status='printed' if obs else 'empty',feedback=obs or 'No printed output.',source=src)
    except Exception as ex:
        return dict(status='error',feedback='Program failed: '+type(ex).__name__+' '+str(ex)[:120],source=src)


