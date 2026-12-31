from benchmark import *
from reviewed import gpt_retry, gpt_guided, claude
import csv
def strips(im):
    v=np.zeros((4,*im.shape),np.uint8)
    for k in range(128):
        v[k%4,:,3*k:3*k+3]=im[:,3*k:3*k+3]
    return v
def run():
    stats=[]
    progs={'gpt_retry':gpt_retry.fuse,'gpt_guided':gpt_guided.fuse,'claude':claude.fuse,'reference':recover}
    if Path('reviewed/gemini.py').exists():
        from reviewed import gemini,claude_guided
        progs['claude_guided']=claude_guided.fuse
        progs['gemini']=gemini.fuse
    for r in items():
        im=inputs(r,'whole')[0]
        assert hashlib.sha256(im.tobytes()).hexdigest()==r['sha256']
        f=inputs(r,'video')
        assert np.array_equal(f,masks(im))
        for label,frames in [('quad',f),('strips',strips(im)),('missing',f[:3]+[f[0]])]:
            for name,func in progs.items():
                result=func([frames[k] for k in [2,0,3,1]])
                err=np.count_nonzero(np.any(im!=result,axis=2))
                stats.append(dict(id=r['id'],layout=label,program=name,pixel_errors=err,exact=int(err==0)))
    with open('program_scores.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=stats[0]);w.writeheader();w.writerows(stats)
    from collections import Counter
    print(Counter((x['layout'],x['program']) for x in stats if x['exact']))
if __name__=='__main__':run()
