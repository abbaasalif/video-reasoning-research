"""Only inspected static modules are run. No model response is executed dynamically."""
from benchmark import *
from score import save
from collections import Counter
from reviewed import coding, coding_guided, gemini_coding, gemini_coding_guided

def strips(im):
    v=np.zeros((4,*im.shape),np.uint8)
    for k in range(128):
        v[k%4,:,3*k:3*k+3]=im[:,3*k:3*k+3]
    return v

def run():
    rows=[]
    for r in items():
        im=inputs(r,'whole')[0]
        f=inputs(r,'video')
        assert np.array_equal(f,masks(im))
        overlap=[x.copy() for x in f]
        overlap[1][:,160:192]=im[:,160:192]
        for label,frames in [('quad',f),('strips',strips(im)),('missing',f[:3]+[f[0]]),('overlap',overlap)]:
            for name,func in [('claude',coding.fuse),('claude_guided',coding_guided.fuse),('gemini',gemini_coding.fuse),('gemini_guided',gemini_coding_guided.fuse),('max',recover)]:
                result=func([frames[k].copy() for k in [2,0,3,1]])
                assert result.shape==im.shape and result.dtype==im.dtype
                err=np.count_nonzero(np.any(im!=result,axis=2))
                rows.append(dict(id=r['id'],layout=label,program=name,pixel_errors=err,exact=int(err==0)))
    save('program_scores',rows)
    print(Counter((x['layout'],x['program']) for x in rows if x['exact']))
if __name__=='__main__':run()
