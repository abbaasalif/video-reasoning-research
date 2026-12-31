"""Run the exported temporal adapter on another silent video. No hosted credentials."""
from pathlib import Path
import json,shutil,os,hashlib
import torch
import bank
from temporal import restore
from policy import generate,route,parse
from history import getnet

def prepare(folder,video,precomputed=None):
    """Offline CLI. Uses a fresh output folder. Call with the study directory as cwd."""
    folder=Path(folder).resolve();video=Path(video).resolve()
    folder.mkdir(parents=True,exist_ok=False)
    for name in ['cache','index','videos','records']:(folder/name).mkdir()
    path=folder/'videos/v00.mp4'
    shutil.copyfile(video,path)
    if precomputed is not None:
        shutil.copyfile(precomputed,folder/'index/v00.npz')
    else:
        import indexer
        old=indexer.out
        try:
            indexer.out=folder/'index'
            indexer.extract(path,indexer.Encoder())
        finally:indexer.out=old
    nets={'simulation':getnet('simulation')}
    models={k:restore(k)for k in ('adapter','permuted')}
    cwd=Path.cwd();old=bank.root
    try:
        os.chdir(folder)
        bank.root=folder/'index'
        bank.build('v00',nets,models)
    finally:
        os.chdir(cwd);bank.root=old
    return json.loads((folder/'records/v00.json').read_bytes())

def ask(folder,question,choices,reader,method='adapter'):
    from policy import arms
    if method not in arms or len(choices)!=3:raise ValueError('Expected a study method and three choices')
    folder=Path(folder)
    state=json.loads((folder/'records/v00.json').read_bytes())
    routes=state['routes']
    text=question+'\n'+'\n'.join(f'({a}) {t}'for a,t in zip('ABC',choices))
    data=dict(questions={'v00x':dict(clip='v00',question=text)},bank={'v00':{k:v['hashes']for k,v in routes.items()}})
    rows={('v00x','plan'):dict(output='',allowed='12345678')};log=[]
    for a in (['plan',method]if method in ('guided','adaptguide')else[method]):
        r=next(u for u in generate(data,rows,1 if a=='plan'else 2)if u['arm']==a)
        paths=[folder/'cache'/(h+'.jpg')for h in r['hashes']]
        assert [hashlib.sha256(p.read_bytes()).hexdigest()for p in paths]==r['hashes']
        name=route(rows,'v00x',a)
        row=dict(**r,route=name,frames=routes[name]['frames'],output=reader(r['prompt'],paths,r['allowed']))
        row['choice']=parse(row)
        rows['v00x',a]=row;log.append(row)
    return log
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('folder');parser.add_argument('video')
    args=parser.parse_args()
    print(prepare(args.folder,args.video)['routes']['adapter'])
