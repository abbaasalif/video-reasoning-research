from pathlib import Path
import cv2 as cv, numpy as np, random, json, re, hashlib, itertools
cv.setNumThreads(1)
root=Path("data")
words="SUNLIGHT BOOKCASE STARFISH BLUEBIRD FOOTBALL NOTEBOOK RAINCOAT SNOWDROP".split()
def draw(i):
    rng=random.Random(4711+i)
    kind=['word','count','code','split'][i%4]
    j=i//4
    img=np.full((384,384,3),(244,240,228),np.uint8)
    if kind in ('word','code'):
        ans=words[j] if kind=='word' else ['KAVU','TEMO','RIXA','PUZE'][j//2]+['NELY','DORU'][j%2]
        font=cv.FONT_HERSHEY_DUPLEX
        size=1.0
        while cv.getTextSize(ans,font,size,3)[0][0]<336: size+=.01
        w,h=cv.getTextSize(ans,font,size,3)[0]
        cv.rectangle(img,(0,133),(383,251),(82,49,26),-1)
        cv.putText(img,ans,((384-w)//2,(384+h)//2),font,size,(235,250,255),3,cv.LINE_AA)
    else:
        a,b=[(2,3),(4,2),(3,4),(5,3),(3,2),(2,4),(4,3),(3,5)][j]
        ans=f'{a},{b}'
        coords=list(itertools.product([48,144,240,336],repeat=2))
        rng.shuffle(coords)
        first=[next(p for p in coords if 2*(p[1]//192)+p[0]//192==k) for k in range(4)]
        pts=first+[p for p in coords if p not in first]
        if kind=='split':
            pts=list(itertools.product((52,192,332),repeat=2))
            rng.shuffle(pts)
            pts.sort(key=lambda p:192 not in p)
        shapes=list("C"*a+"S"*b)
        rng.shuffle(shapes)
        for t,(x,y) in zip(shapes,pts):
            r=rng.randint(26,37)
            if t=='C':cv.circle(img,(x,y),r,(57,85,223),-1,cv.LINE_AA)
            else:cv.rectangle(img,(x-r,y-r),(x+r,y+r),(193,95,29),-1,cv.LINE_AA)
    return img,kind,ans
def masks(im):
    f=np.zeros((4,*im.shape),np.uint8)
    for k in range(4):
        y,x=divmod(k,2)
        a=np.s_[y*192:y*192+192,x*192:x*192+192]
        f[k][a]=im[a]
    return f
def recover(fs):
    x=fs[0].copy()
    for f in fs[1:]:x=cv.max(x,f)
    return x
def grid(fs):
    return np.vstack([np.hstack(fs[:2]),np.hstack(fs[2:])])
def prompt(kind,arm):
    setup={'grid':'A 2x2 grid of four frames shows complementary regions of one static image. Black is a mask.', 'single':'One partially masked frame. Black is a mask.', 'repeat':'Four frames of one static image.'}.get(arm,'Four frames in time order show complementary regions of one static image. Black is a mask.' if arm in ('video','reverse') else 'One image.')
    return setup+' '+('Read the full eight-letter uppercase string. Reply with just the eight letters.' if kind in ['word','code'] else 'How many red circles and blue squares are in the underlying image? Count each object once, including objects crossing boundaries. Reply with just the two integers in red,blue order separated by a comma.')
def norm(s):
    return re.sub(r'\s+','',s.strip().strip('* .'+chr(96)).upper())
def items():
    return json.loads((root/'manifest.json').read_text())
def inputs(row,arm):
    path=root/row['id']
    fs=[cv.imread(str(path/f'{k}.png')) for k in range(4)]
    if arm=='video':return fs
    if arm=='reverse':return fs[::-1]
    if arm=='single':return [fs[0]]
    if arm=='grid':return [grid(fs)]
    if arm=='repeat':return [cv.imread(str(path/'whole.png'))]*4
    if arm=='whole':return [cv.imread(str(path/'whole.png'))]
    if arm=='opencv':return [recover(fs)]
    return [cv.imread(str(Path(arm)/(row['id']+'.png')))]
def build():
    rows=[]
    for i in range(32):
        im,kind,ans=draw(i)
        mid='M%02d'%(i+1)
        p=root/mid
        p.mkdir(exist_ok=True,parents=True)
        frames=masks(im)
        writer=cv.VideoWriter(str(p/'clip.avi'),cv.VideoWriter_fourcc(*'FFV1'),2,(384,384))
        assert writer.isOpened()
        for k,f in enumerate(frames):
            writer.write(f)
            assert cv.imwrite(str(p/f'{k}.png'),f)
        writer.release()
        cap=cv.VideoCapture(str(p/'clip.avi'))
        got=[cap.read()[1] for _ in range(4)]
        assert not cap.read()[0] and np.array_equal(got,frames)
        cap.release()
        assert all(np.array_equal(im,recover(order)) for order in itertools.permutations(got))
        assert np.all((frames!=0).any(axis=3).sum(axis=0)==1)
        for name,x in [('whole',im),('grid',grid(frames)),('opencv',recover(got))]:
            assert cv.imwrite(str(p/(name+'.png')),x)
        rows.append(dict(id=mid,kind=kind,answer=ans,sha256=hashlib.sha256(im.tobytes()).hexdigest()))
    (root/'manifest.json').write_text(json.dumps(rows,indent=2))
    print(len(rows),'FFV1 roundtrips and 24 permutations each passed')
if __name__=='__main__':build()
