"""Build the same evidence bank as the prior run plus three controlled interventions."""
from world import *
from prepare import derive,fit,store,cv
from sampling import DEFAULT
import hashlib,time,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
def project(pts):
    eye=np.array([0,-.39,1.82]);v=np.array([0,0,.012])-eye;v/=np.linalg.norm(v)
    right=np.array([1.,0,0]);up=np.cross(right,v)
    d=pts-eye
    f=384/math.tan(math.radians(21))
    return np.stack((384+f*(d@right)/(d@v),240-f*(d@up)/(d@v)),axis=-1)
def mark(im,centers):
    im=im.copy()
    for label,(x,y) in zip('RBYW',np.rint(centers).astype(int)):
        cv.putText(im,label,(x-10,y+9),cv.FONT_HERSHEY_DUPLEX,.78,(8,16,23),5,cv.LINE_AA)
        cv.putText(im,label,(x-10,y+9),cv.FONT_HERSHEY_DUPLEX,.78,(255,255,255),2,cv.LINE_AA)
    return im
def audit(im,centers):
    # Color support within the projected disk. Includes partly obscured positions.
    values=[]
    for j,(x,y)in enumerate(np.rint(centers).astype(int)):
        b,g,r=np.moveaxis(im[y-8:y+9,x-8:x+9].astype(float),2,0)
        mask=[(r>1.45*g)&(r>1.45*b),(b>1.33*g)&(b>1.45*r),(r>1.6*b)&(g>1.4*b)&(g>100),(np.minimum(np.minimum(r,g),b)>145)&(np.maximum(r,b)-np.minimum(r,b)<48)][j]
        values.append(round(float(mask.mean()),3))
    return values
def collect(item):
    k,w=item;path=Path('videos',k+'.mp4')
    while not path.exists():
        if '--wait'not in sys.argv:raise FileNotFoundError(path)
        time.sleep(3)
    derive(k,path,DEFAULT)
    r=load('maps/'+k+'.json');assert r['n']==N and r['fps']==FPS
    r.pop('evolve')
    tr=load('truth/'+k+'.json');centers=project(np.array(tr['pose'])[:,:,:3])
    times=np.array(tr['crossings'])
    assert answer(times,w['query'],w['ref'])==w['expected']
    ids=set([0,N-1]+np.ceil(times*FPS).astype(int).ravel().tolist())
    while len(ids)<12:
        seq=sorted(ids);i=int(np.argmax(np.diff(seq)));ids.add((seq[i]+seq[i+1])//2)
    ids=sorted(ids)
    images={};qa=[]
    cap=cv.VideoCapture(str(path))
    for i in range(N):
        ok,im=cap.read();assert ok and im.shape==(480,768,3)
        qa.append(audit(im,centers[i]))
        if i in ids:images[i]=im
    cap.release()
    Path('audit').mkdir(exist_ok=True)
    save('audit/'+k+'.json',dict(centers=centers.round(2).tolist(),support=qa))
    for a in ['event','identity']:
        tiles=[]
        for i in ids:
            im=images[i]if a=='event'else mark(images[i],centers[i])
            tiles.append((f'F{i}  {i/FPS:.3f}s',fit(im,384,384)))
        r[a]=dict(h=store(tiles),ids=ids)
    events=sorted((t,i,j)for (i,j),t in np.ndenumerate(times))
    r['timeline']='Sensor log of first crossings in seconds, ordered by time.\n'+'\n'.join(f"{t:.5f} s | {COLORS[i]} | "+['first gate','finish'][j]for t,i,j in events)
    r['question']=w['question']
    return k,r
if __name__=='__main__':
    labels=load('labels.json')
    for typ in ['before','after','duration']:
        assert Counter(x['answer']for x in labels.values() if x['query']==typ)==Counter('ABCDABCD')
    for pair in set(x['pair']for x in labels.values()):
        a,b=[x for x in labels.values()if x['pair']==pair]
        assert a['question']==b['question'] and a['answer']!=b['answer'] and a['pins']==b['pins']
        assert np.count_nonzero(np.array(a['start_y'])!=b['start_y'])==1
    with ThreadPoolExecutor(2)as pool:cases=dict(pool.map(collect,labels.items()))
    save('cases.json',cases)
    print('Staged',len(cases))
