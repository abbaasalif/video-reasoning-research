"""Matched open and unidentifiable one-step questions over shuffled real frames."""
from real import *
H,W=156,240
def sheet(items,names,columns):
    rows=(len(items)+columns-1)//columns
    dest=np.full((H*rows,W*columns,3),22,np.uint8)
    for j,(p,label) in enumerate(zip(items,names)):
        x=j%columns*W;y=j//columns*H
        cv.putText(dest,label,(x+7,y+16),cv.FONT_HERSHEY_SIMPLEX,.5,(245,245,245),1,cv.LINE_AA)
        if p is None:
            dest[y+21:y+H,x:x+W]=(67,67,67)
            cv.putText(dest,'HIDDEN',(x+63,y+94),cv.FONT_HERSHEY_SIMPLEX,.8,(220,220,220),2)
        else:dest[y+21:y+H,x:x+W]=cv.resize(p,(W,H-21),interpolation=cv.INTER_AREA)
    return encode(dest)
def get(img,i,k):
    x=i%k*W;y=i//k*H
    return img[y+26:y+H-6,x+6:x+W-6].astype(np.float32)
def decodejpg(b):return cv.imdecode(np.frombuffer(b,np.uint8),cv.IMREAD_COLOR)
def locate_visual(a,b,rel):
    # This function sees the two encoded sheets and direction only.
    a=decodejpg(a);b=decodejpg(b)
    frames=[get(a,i,4) for i in range(8)]
    def dist(x,y):return float(np.abs(x-y).mean())
    d=[dist(get(b,0,3),v) for v in frames]
    anchor=int(np.argmin(d))
    j=anchor+(-1 if rel=='before' else 1)
    assert 0<=j<8
    slot=frames[j]
    hidden=float(np.median(np.abs(slot-67)))<1.5
    scores=[dist(get(b,i,3),slot) for i in range(1,5)]
    return dict(anchor=anchor+1,slot=j+1,hidden=hidden,distances=scores,match='E' if hidden else 'ABCD'[int(np.argmin(scores))],margin=sorted(d)[1]-min(d))
def build_gap():
    rng=random.Random(8015223);requests=[];truth=[];logs=[]
    keys=sorted({r['key'] for r in records(Path('tasks.jsonl')) if r['group'].startswith('P')})
    assert len(keys)==32
    for n,key in enumerate(keys):
        a=inputs(key)
        # Select visually diverse samples. The shuffle removes natural continuation as a cue.
        tiny=np.stack([cv.resize(f,(22,12),interpolation=cv.INTER_AREA) for f in a]).astype('float32')
        slots=[rng.randrange(128)]
        while len(slots)<8:
            best=np.minimum.reduce([np.abs(tiny-tiny[k]).mean((1,2,3)) for k in slots])
            assert best.max()>1
            slots.append(int(best.argmax()))
        rng.shuffle(slots)
        c=rng.randint(1,6)
        side=-1 if n%2 else 1
        exposed=c+side;blocked=c-side
        other=rng.sample([j for j in range(8) if abs(j-c)>1],2)
        hiding=[blocked,other[0]]
        options=[slots[blocked],slots[other[0]],slots[other[1]]]
        rng.shuffle(options);options.insert((n//2)%4,slots[exposed])
        alternate=slots.copy();alternate[blocked],alternate[other[0]]=alternate[other[0]],alternate[blocked]
        def render(z):return sheet([a[t] if j not in hiding else None for j,t in enumerate(z)],[str(i+1) for i in range(8)],4)
        x=render(slots);assert x==render(alternate)
        y=sheet([a[slots[c]]]+[a[t] for t in options],['REFERENCE','A','B','C','D'],3)
        hashes=[save(x),save(y)]
        for rel,d in [('before',-1),('after',1)]:
            uid='G'+key+'-'+rel
            letter=lambda z:'ABCD'[options.index(z[c+d])]
            left,right=map(letter,(slots,alternate))
            target='E' if left!=right else left
            prompt=f"The first sheet shows eight shots in a RANDOM order. Read 1 to 8 across rows. Two shots are hidden completely. The second sheet shows the reference image and choices A to D. Which image is immediately {rel.upper()} the reference in the first sheet? Each shot can appear only once. If the evidence cannot determine the answer choose E. Do not infer from natural video order. Reply with just A, B, C, D or E."
            visual=locate_visual(x,y,rel)
            for arm in ('gap','assisted'):
                msg=prompt
                if arm=='assisted':
                    msg+=f" Image matching puts the reference at position {visual['anchor']}. The requested adjacent shot is position {visual['slot']}. Check its visibility before choosing."
                requests.append(dict(id=uid,key=key,arm=arm,hashes=hashes,prompt=msg))
            truth.append(dict(id=uid,key=key,relation=rel,source='NExT-QA' if key.startswith('N') else 'Video-MME',target=target,original=left,alternative=right,order=slots,alternative_order=alternate,hidden=hiding,options=options,ref=c,same_pixels=True))
            logs.append(dict(id=uid,**visual))
    put('gap_keys.jsonl',truth);put('gap_jobs.jsonl',requests);put('gap_predictions.jsonl',logs)
    print('cases',len(truth),'ambiguous',sum(x['target']=='E' for x in truth),'pixel solver',sum(x['match']==k['target'] for x,k in zip(logs,truth)))
if __name__=='__main__':build_gap()
