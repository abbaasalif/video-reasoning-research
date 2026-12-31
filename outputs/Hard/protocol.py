from scenes import *
import datetime,time
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return [json.loads(s) for s in p.read_text('ascii').splitlines() if s.strip()] if p.exists() else []
def append(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='ascii') as f:f.write(json.dumps(x)+'\n')
ops={'FUSE':'Return one channelwise maximum image over all frames.',
     'GRID':'Tile the frames in reading order, four columns.',
     'COMPONENTS':'Count isolated red and blue components after maximum fusion.',
     'SUM':'Count red and blue components separately in each frame and add.',
     'TRACK':'Track the red and blue centroids and report their first center-line crossing frame numbers.'}
menu=' You may answer directly or use one operation. '+' '.join(k+' - '+v for k,v in ops.items())+' To request an operation, call it or reply with only its name.'
hint=' For static scenes merge before reading or counting. For moving objects preserve time and compare crossing frames.'
def prompt(r,a):
    k=r['kind']
    desc={'frames':'These are consecutive frames in time order.','grid':'The grid shows consecutive frames left to right then top to bottom, four per row.','fuse':'This is the pixelwise maximum across time.','single':'Only the first frame is available.'}
    task=('In the clip the red and blue disks each cross the dashed vertical center line once. Ignore yellow dots. Which disk center crossed first? Answer only RED or BLUE.' if k=='motion' else
          'Black masks hide parts of the same static image. Regions can repeat. '+('Read the full eight-letter uppercase code. Answer only the eight letters.' if k=='code' else 'Count the red circles and blue squares in the original image, each exactly once. Answer only two integers in red,blue order separated by a comma.'))
    if a in ['menu','native','required','guided','auto']:
        task=task.replace('Answer only','For a final answer, give only')
        task+=(' Use available tools if helpful.' if a in ['auto','required'] else menu)+(hint if a=='guided' else '')
    return desc.get(a,desc['frames'])+' '+task
def first(r,a,fs):
    idx={'single':lambda:fs[:1],'grid':lambda:[tile(fs)],'fuse':lambda:[fuse(fs)]}
    return prompt(r,a),idx[a]() if a in idx else fs
def choose(s,a,fn):
    if fn:return fn[0] if fn[0] in ops else 'UNKNOWN'
    w=s.strip().strip('.* '+chr(96)).upper()
    return w if a in ['menu','guided','native'] and w in ops else 'direct'
def follow(r,t,fs):
    if t in ['FUSE','GRID']:return first(r,t.lower(),fs)
    if t=='COMPONENTS':out='Red,blue counts after fusion: '+count(fuse(fs))
    if t=='SUM':out='Summed red,blue counts: '+','.join(map(str,np.sum([list(map(int,count(f).split(','))) for f in fs],axis=0)))
    if t=='TRACK':out=crossing(fs)
    return 'Operation result: '+out+' '+prompt(r,'frames').split('. ',1)[1],[]
def parse(s,k):
    pat={'count':r'\d+,\d+','motion':'RED|BLUE','code':'[A-Z]{8}'}[k]
    for l in [s]+s.splitlines()[::-1]:
        x=re.sub(r'\s+','',l.strip().strip('* .'+chr(96)).upper())
        if re.fullmatch(pat,x):return x
    return '?'
def trial(r,a,ask):
    fs=frames(r)
    msg,imgs=first(r,a,fs)
    def call(msg,imgs,mode):
        start=time.monotonic()
        c=ask(msg,imgs,mode,r)
        c.update(prompt=msg,hashes=[sha(x) for x in imgs],mode=mode,utc=utc(),seconds=round(time.monotonic()-start,3))
        return c
    calls=[call(msg,imgs,a)]
    t=choose(calls[0]['output'],a,calls[0].get('functions',[]))
    if t in ops:
        msg,imgs=follow(r,t,fs)
        calls.append(call(msg,imgs,'follow'))
    return dict(id=r['id'],arm=a,tool=t,via='function' if calls[0].get('functions') else 'text' if t in ops else 'direct',output=calls[-1]['output'],calls=calls)
