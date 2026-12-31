"""Predeclared sampling rules. No targets are read here."""
from search import *
UNIFORM=list(range(2,128,4))
ARMS=['direct','uniform','proposal','adaptive','guide','forced_uniform','forced_adaptive','forced_guide']
def choose(center,direction,status):
    if status=='absent':return UNIFORM
    if status=='partial':
        return crop(center,64,16 if direction=='after' else 46)[::2]
    return crop(center,32,8 if direction=='after' else 23)
def pair(a,indices,folder):
    return [save(folder,board(a,indices[j:j+16],j+1)) for j in (0,16)]
def answer(t,arm,hashes,guide=''):
    opts='ABCDEF' if t['key'][0]=='N' else 'ABCDE'
    options=t['options']
    if arm.startswith('forced'):
        options=options.split('\n'+opts[-1]+'.')[0]
        opts=opts[:-1]
        end='Choose the most likely option even if uncertain.'
    else:end='Choose '+opts[-1]+' if evidence is insufficient.'
    prompt='The 32 numbered video views run in time order, left to right, top to bottom, first sheet then second. '
    if guide:prompt+=guide
    prompt+='\n'+t['question'].rstrip('?')+'?\n'+options+'\n'+end+' Reply only with one letter from '+opts+'.'
    assert re.findall(r'^([A-F])\.',prompt,re.M)==list(opts)
    return dict(id=t['id'],key=t['key'],arm=arm,hashes=hashes,valid=opts,prompt=prompt)
def select_window(t,trace,find,verify):
    d=t['direction'];edge=boundary(t['phrase'])
    if edge is None:
        f=json.loads(find['output']);v=json.loads(verify['output'])
        p=find['indices'][f['view']-1]
        c=verify['indices'][v['view']-1];status=v['status']
        evidence=v['evidence'];neighbor=v[d]
    else:
        p=c=edge;status='boundary';evidence=t['phrase'];neighbor=''
    proposed=choose(p,d,'visible')
    adaptive=choose(c,d,status)
    ix=min(range(32),key=lambda i:abs(adaptive[i]-c))+1
    hint=''
    if status=='boundary':hint='The reference is the clip boundary. Inspect the opening views.' if c<0 else 'The reference is the clip boundary. Inspect the closing views.'
    elif status!='absent':
        # Remove numbers that refer only to the zoom verifier's local sheet.
        note=re.sub(r'\b(?:frame|view)s?\s*(?:#)?\d+(?:\s*[-–]\s*\d+)?','the scene',neighbor,flags=re.I)
        hint=f"Check an estimated reference near view {ix:02d}. A separate visual check describes the moment {d} it as follows. {note} Verify this observation against the images."
    series=dict(uniform=UNIFORM,proposal=proposed,adaptive=adaptive)
    def ts(x):return trace['slots'][x]['seconds'] if 0<=x<128 else (0 if x<0 else trace['length']/trace['fps'])
    entry=dict(id=t['id'],key=t['key'],direction=d,phrase=t['phrase'],proposal=p,proposal_sec=ts(p),proposal_status=f['status'] if edge is None else 'boundary',
       refined=c,refined_sec=ts(c),status=status,reference_view=ix if status!='absent' else None,hint=hint,observation=evidence,neighbor=neighbor,indices=series,seconds={k:[ts(i) for i in val] for k,val in series.items()})
    return entry
def plan(t,a,trace,find,verify,folder):
    entry=select_window(t,trace,find,verify)
    series=entry['indices'];hint=entry['hint']
    h={k:pair(a,val,folder) for k,val in series.items()}
    rows=[]
    for arm in ARMS[1:]:
        mode=arm.replace('forced_','')
        rows.append(answer(t,arm,h['adaptive' if mode=='guide' else mode],hint if mode=='guide' else ''))
    return entry,rows
def build(cache,previous):
    images=cache/'answer'
    mapping=lambda f:{r['id']:r for r in records(Path(f+'.jsonl'))}
    find=mapping('find');verify=mapping('verify');direct=mapping('direct')
    selected=[];jobs=[]
    for t in records(Path('tasks.jsonl')):
        k=t['key'];i=t['id'];folder=cache/k
        a=np.load(folder/'frames.npy')
        tr=json.loads((folder/'trace.json').read_text())
        assert sha(a.tobytes())==tr['frames_hash']
        b=(previous/k/'local.jpg').read_bytes()
        assert [save(images,b)]==direct[i]['hashes']
        entry,rows=plan(t,a,tr,find.get(i),verify.get(i),images)
        jobs.extend([direct[i]]+rows);selected.append(entry)
    assert len(jobs)==len({(x['id'],x['arm']) for x in jobs})==320
    put('selection.jsonl',selected)
    random.Random(471).shuffle(jobs)
    put('requests.jsonl',jobs)
    with zipfile.ZipFile('../Adaptive-inputs.zip','w',8) as z:
        for f in ['open_vl.py','trial.py','requests.jsonl']:z.write(f)
        for h in sorted({h for r in jobs for h in r['hashes']}):z.write(images/(h+'.jpg'),'cache/'+h+'.jpg')
    print('Jobs',len(jobs),Path('../Adaptive-inputs.zip').stat().st_size)
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
