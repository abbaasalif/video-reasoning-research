"""E36. Use E35's frozen decoding and mask functions on different sources. No predictions used."""
from pathlib import Path
import sys
MOTION=Path('../Motion')
sys.path.insert(0,str(MOTION.resolve()))
from prepare import (csv,json,np,cv,load,dump,digest,idx,tar,mask,blob,rgb,pick,steps,center,canvas,
                     measure,bank,readcsv,write_table,concurrent,thumbs,five,Counter)
SEED=36911
work=Path('../../work/axes')
work.mkdir(parents=True,exist_ok=True)
def rank(*parts):return digest(('/'.join(map(str,[SEED,*parts]))).encode())
def classify(key):
    x,y=key
    return ('R'if x>0 else'L')+('D'if y>0 else'U')
def extract(item):
    key,info,rr=item
    rec=pick(rr)
    k=min(map(int,info['primary'].split()),key=lambda k:rank('target',key,k))
    m1,m2=mask(rec[0]),mask(rec[-1])
    h,w=m1.shape;W,H,_,_=canvas(h,w)
    dx,dy=(np.array(center(m2,k)[:2])-center(m1,k)[:2])*[W/w,H/h]
    assert min(abs(dx),abs(dy))>=9.6
    return dict(source=key,target=k,dx=dx,dy=dy,quadrant=classify((dx,dy)),
                dominant='x'if abs(dx)>abs(dy)else'y',rank=rank('video',key))
def census():
    rows=readcsv(MOTION/'eligibility.csv')
    old=readcsv(MOTION/'review.csv')
    keys={r['source']for r in old}
    assert len(keys)==252 and set(load(MOTION/'selection.json'))<=keys
    data=load(idx)
    assert len(data)==len(rows)==3471 and tar.stat().st_size==load(MOTION/'source.json')['bytes']
    todo=[(r['source'],r,data[r['source']])for r in rows if r['primary']and r['source']not in keys]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        results=sorted(pool.map(extract,todo),key=lambda r:r['rank'])
    write_table('eligible.csv',results)
    print('E35 screened',len(keys),'E36 available',len(results),'eligible recordings',flush=True)
    print(Counter((r['quadrant'],r['dominant'])for r in results))
    print('order',Counter(r['quadrant']for r in results))
def review_sheets():
    """Allocate six reserves per cell. Generate frame strips for manual checks."""
    data=load(idx)
    counts=Counter();review=[]
    for r in readcsv('eligible.csv'):
        cell=r['quadrant']+r['dominant']
        if counts[cell]>=26:continue
        counts[cell]+=1
        review.append(dict(position=len(review)+1,cell=cell,in_cell=counts[cell],**r))
    assert len(review)==208
    write_table('candidates.csv',review)
    inputs=[(r['position'],r['source'],pick(data[r['source']]))for r in review]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        strips=list(pool.map(thumbs,inputs))
    for j in range(0,len(strips),36):
        part=strips[j:j+36]
        part+=[np.zeros_like(strips[0])]*(-len(part)%3)
        a=np.vstack([np.hstack(part[k:k+3])for k in range(0,len(part),3)])
        assert cv.imwrite(str(work/f'screen{j//36+1}.jpg'),a,[cv.IMWRITE_JPEG_QUALITY,93])
    # The middle views from the previous screen allow a second check for repeated scenes.
    old=readcsv(MOTION/'review.csv')
    for name,rows in [('older',old),('current',review)]:
        small=[]
        for r in rows:
            key=r['source'];p=int(r['position'])
            frame=rgb(pick(data[key])[7])
            im=cv.resize(frame,(100,57),interpolation=cv.INTER_AREA)
            im=cv.copyMakeBorder(im,0,10,0,0,cv.BORDER_CONSTANT)
            cv.putText(im,f'{p:03d}',(2,65),cv.FONT_HERSHEY_SIMPLEX,.33,(200,244,215),1,cv.LINE_AA)
            small.append(im)
        small+=[np.zeros_like(small[0])]*(-len(small)%14)
        grid=np.vstack([np.hstack(small[k:k+14])for k in range(0,len(small),14)])
        assert cv.imwrite(str(work/(name+'.jpg')),grid,[cv.IMWRITE_JPEG_QUALITY,96])
    print('Review',len(review),counts,digest(Path('candidates.csv').read_bytes()))
if __name__=='__main__':
    if sys.argv[1]=='census':census()
    if sys.argv[1]=='screen':review_sheets()
