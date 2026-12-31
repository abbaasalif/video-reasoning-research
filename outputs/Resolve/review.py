"""Isolated, blinded model audit. No answer labels, method names, tracks, or predictions."""
import json,hashlib,re,sys
from pathlib import Path
from trial import records
from vision import cv,jpeg,grid,np
import hosted
directory=Path('review')
qs=json.loads(Path('questions.json').read_bytes())
def build(v):
    file=directory/(v+'.json')
    if not file.exists():
        c=cv.VideoCapture('videos/'+v+'.mp4')
        n=int(c.get(7));idx=np.rint(np.linspace(0,n-1,48)).astype(int).tolist()
        b=np.rint((np.array(idx[:-1])+np.array(idx[1:]))/2).astype(int).tolist()
        tiles=[];hashes=[]
        for f in range(n):
            assert c.grab()
            if f not in idx:continue
            ok,im=c.retrieve();assert ok
            tiles.append(('T%02d'%(len(tiles)+1),im))
        c.release()
        for i in range(0,48,16):
            media=jpeg(grid(tiles[i:i+16],4,264,155))
            h=hashlib.sha256(media).hexdigest();hashes.append(h)
            (directory/(h+'.jpg')).write_bytes(media)
        file.write_text(json.dumps(dict(frames=idx,first=[0]+[x+1 for x in b],last=b+[n-1],hashes=hashes)))
    return json.loads(file.read_bytes())
def review(tag):
    out=directory/(tag+'.jsonl')
    jobs=[]
    done={r['id'] for r in records(out)}
    for v in sorted({q['clip']for q in qs.values()}-done):
        x=build(v)
        task="""You are annotating visual evidence in a silent video sampled at 48 equal time steps T01 to T48. Read the three sheets in order, left to right by row. For each question, mark the shortest decisive visual interval that a viewer would need to distinguish the options. If separated moments are needed, mark the one most diagnostic of the answer. Mark global for a question that can be resolved throughout the clip or requires inspecting the entire clip, unclear if these images do not settle it. Do not provide the answer or any reasoning. Return a JSON object only, with keys x and y. Each value is either [start, end] (inclusive integers 1 to 48, a single moment may repeat the index), "global" or "unclear".\n"""
        task+='\n'.join(t+' question\n'+qs[v+t]['question'] for t in 'xy')
        jobs.append((dict(id=v,arm='audit',prompt=task,hashes=x['hashes']),[(directory/(h+'.jpg')).read_bytes() for h in x['hashes']]))
    if jobs:hosted.execute(tag,out,jobs,extended=True)
def read(tag):
    results={}
    for row in records(directory/(tag+'.jsonl')):
        try:d=json.loads(re.search(r'\{.*\}',row['output'],re.S)[0])
        except Exception:continue
        for t in 'xy':
            v=d.get(t)
            if isinstance(v,list):
                v=[int(x[1:]) if type(x)==str and re.fullmatch(r'T[0-9]{1,2}',x) else x for x in v]
            if v in ('global','unclear') or isinstance(v,list) and len(v)==2 and all(type(x)==int for x in v)and 1<=v[0]<=v[1]<=48:results[row['id']+t]=v
    return results
if __name__=='__main__':
    cv.setNumThreads(1);directory.mkdir(exist_ok=True)
    if 'build'in sys.argv:
        for v in sorted(set(q['clip']for q in qs.values())):build(v)
    for tag in ['claude','gemini','sonnet']:
        if tag in sys.argv:review(tag)
        print(tag,len(read(tag)))
