"""Standalone use of the same visual selector and prompts on new videos."""
from pathlib import Path
import json,argparse,hashlib
import numpy as np
from history import compact,rank,getnet
from policy import generate,route
from bank import anchors,guided
from vision import cv,grid,jpeg

def memory(folder,video):
    import indexer
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    p=Path(video)
    previous=indexer.out
    try:
        indexer.out=folder
        indexer.extract(p,indexer.Encoder())
    finally:indexer.out=previous
    with np.load(folder/(p.stem+'.npz'))as z:
        tok=compact(z['tokens']);s=json.loads(z['meta'].item())
    nets={a:getnet(a)for a in ('simulation','shuffle','legacy','real')}
    ranks=[rank(tok[i:i+16],nets) for i in range(0,128,16)]
    table={k:np.stack([r[k]for r in ranks])for k in ranks[0]}
    routes=dict(initial=anchors)
    for k,a in table.items():routes[k]=sorted(anchors+[16*i+int(row.argmax())for i,row in enumerate(a)])
    for i in range(8):routes['focus'+str(i+1)]=guided(table['simulation'],i)
    cap=cv.VideoCapture(str(p));tiles={}
    for i in range(s['n']):
        assert cap.grab()
        if i not in s['frame']:continue
        ret,im=cap.retrieve();assert ret
        j=s['frame'].index(i);k=min(1,470/max(im.shape[:2]))
        tiles[j]=('F%d  %.2fs'%(i,s['seconds'][j]),cv.resize(im,None,fx=k,fy=k,interpolation=cv.INTER_AREA))
    cap.release()
    s['routes']={}
    for k,idx in routes.items():
        hashes=[]
        for j in range(0,len(idx),8):
            b=jpeg(grid([tiles[t]for t in idx[j:j+8]],4,208,126))
            h=hashlib.sha256(b).hexdigest()
            (folder/(h+'.jpg')).write_bytes(b);hashes.append(h)
        s['routes'][k]=dict(idx=idx,frames=[s['frame'][j]for j in idx],hashes=hashes)
    (folder/'memory.json').write_text(json.dumps(s))
    return s

def ask(folder,stem,options,reader,method='simulation'):
    """reader(prompt, list_of_image_paths, legal_characters) returns a string."""
    if method not in ['initial','uniform','simulation','shuffle','legacy','real','novelty','guided']:raise ValueError(method)
    folder=Path(folder)
    routes=json.loads((folder/'memory.json').read_bytes())['routes']
    if len(options)!=3:raise ValueError('Expected three choices')
    q=stem+'\n'+'\n'.join(f'({a}) {s}' for a,s in zip('ABC',options))
    bank={k:v['hashes']for k,v in routes.items()}
    data=dict(questions={'newx':dict(clip='new',question=q)},bank={'new':bank},actions={'new':''})
    rows={('newx','plan'):dict(output='',allowed='12345678')}
    log=[]
    for a in (['plan','guided'] if method=='guided' else [method]):
        r=next(t for t in generate(data,rows,1 if a in ['plan','initial']else 2)if t['arm']==a)
        images=[folder/(h+'.jpg') for h in r['hashes']]
        assert all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in zip(images,r['hashes']))
        code=route(rows,'newx',a)
        rows['newx',a]=dict(**r,output=reader(r['prompt'],images,r['allowed']),frames=routes[code]['frames'],route=code)
        log.append(rows['newx',a])
    return log

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder');parser.add_argument('video')
    args=parser.parse_args()
    s=memory(args.folder,args.video)
    print(s['routes']['simulation'])
