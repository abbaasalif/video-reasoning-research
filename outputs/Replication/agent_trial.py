"""One optional, constrained OpenCV operation, then a final answer. No execution of arbitrary model text."""
from hosted import *
from count import count
from reviewed.gpt_guided import fuse
menu="""You may use one Python tool on these frames, or answer directly. FUSE returns one pixelwise maximum image using cv2.max. GRID returns a 2x2 layout. COMPONENTS returns red and blue connected-component counts after FUSE, assuming separated shapes. SUM returns red and blue counts summed over individual frames. Reply only with the exact tool name to call, or with your final answer."""
hint=""" Black is zero. Merge complementary evidence before reasoning. Avoid counting fragments as whole objects. If separated objects have distinct colors, connected components after merging can count them."""
def trial(task):
    r,arm=task
    fs=inputs(r,'video')
    p=prompt(r['kind'],'video')+' '+menu+(hint if arm=='guided' else '')
    action,version,u=ask('gpt',p,fs)
    key=norm(action)
    data=dict(id=r['id'],arm=arm,model=version,prompt=p,action=action,usage=[u],output=action,tool='direct')
    if key in ('FUSE','GRID','COMPONENTS','SUM'):
        data['tool']=key
        im=[];result=''
        if key=='FUSE':im=[fuse(fs)]
        if key=='GRID':im=[grid(fs)]
        if key=='COMPONENTS':result=count(fuse(fs))
        if key=='SUM':result=','.join(map(str,np.sum([list(map(int,count(x).split(','))) for x in fs],axis=0)))
        follow=prompt(r['kind'],'grid' if key=='GRID' else 'whole') if im else 'OpenCV returned red,blue counts '+result+'. '+prompt(r['kind'],'whole')[11:]
        data['tool_result']=result or hashlib.sha256(im[0].tobytes()).hexdigest()
        data['followup']=follow
        data['output'],_,cost=ask('gpt',follow,im)
        data['usage'].append(cost)
    return data
if __name__=='__main__':
    path=Path('actions.jsonl')
    done={(x['id'],x['arm']) for x in map(json.loads,path.read_text().splitlines())} if path.exists() else set()
    tasks=[(r,a) for r in items() for a in ['optional','guided'] if (r['id'],a) not in done]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for d in pool.map(trial,tasks):
            with path.open('a') as f:f.write(json.dumps(d)+'\n')
            print(d['id'],d['arm'],d['tool'],d['output'][:25],flush=True)
