import json,hashlib,zipfile,random
from pathlib import Path
from policy import generate
import policy
def load(n):return json.loads(Path(n).read_bytes())
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=Path('../../work/visual')
arms=['uniform','simulation','adapter']
policy.arms=arms
qs=load('questions.json')
for k,d in load('events.json').items():qs[k]={j:d[j] for j in ('clip','question')}
labels=load('labels.json')
assert len(labels)==64 and len({v['source'] for v in labels.values()})==64
assert not {v['source'] for v in labels.values()}&set(load('boundary.json')['seen'])
old=set(load('boundary.json')['earlier'].values())
bank={};hashes=set()
for v in labels:
    rec=load('records/'+v+'.json')
    assert rec['sha']==H('videos/'+v+'.mp4') and rec['sha'] not in old|hashes
    hashes.add(rec['sha'])
    for a in arms:
        frames=rec['routes'][a]['frames']
        assert len(frames)==len(set(frames))==16 and frames==sorted(frames)
    bank[v]={k:r['hashes'] for k,r in rec['routes'].items()}
requests=[r for r in generate(dict(bank=bank,questions=qs),{},2) if r['arm'] in arms]
assert len(requests)==3*len(qs)
assert all(len({r['prompt'] for r in requests if r['id']==k})==1 for k in qs)
random.Random(961).shuffle(requests)
Path('requests.json').write_text(json.dumps(requests))
controls=[]
for k,d in load('events.json').items():
    # Same order for both questions. Neither the direction nor choice order sorts the event list.
    lines=['First starts in the video, in frame numbers. A lower number means earlier.']
    for label,interval in sorted(d['frames'].items()):
        lines.append(label+' starts at frame '+str(interval[0])+'.')
    controls.append(dict(id=k,arm='timeline',hashes=[],prompt='\n'.join(lines+[d['question'],'Reply with exactly one uppercase letter A, B or C. No other text.'])))
Path('controls.json').write_text(json.dumps(controls))
rotation=[]
for r in requests:
    if r['arm']!='adapter' or r['id'] not in load('questions.json'):continue
    q=qs[r['id']]
    # Preserve the question and each answer text verbatim, changing only which letter names it.
    opts=q['question'][len(q['stem'])+1:].split('\n')
    assert len(opts)==3 and all(t.startswith('('+c+') ')for c,t in zip('ABC',opts))
    for shift in [1,2]:
        new=q['stem']+'\n'+'\n'.join('('+c+') '+opts[(i+shift)%3][4:] for i,c in enumerate('ABC'))
        rotation.append(dict(r,shift=shift,prompt=r['prompt'].replace(q['question'],new)))
assert len(rotation)==256
Path('rotations.json').write_text(json.dumps(rotation))
with zipfile.ZipFile(base/'testin.zip','w',8) as z:
    z.write('requests.json')
    z.write('controls.json')
    z.write('rotations.json')
    for h in sorted(set(h for r in requests for h in r['hashes'])):
        p=Path('cache',h+'.jpg');assert h==H(p)
        z.write(p,p.name)
print(len(requests),H(base/'testin.zip'))
