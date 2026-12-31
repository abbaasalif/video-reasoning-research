from trial import *
import concurrent.futures as cf,base64
from transport import Run
def execute(p,path,jobs,writer=False,extended=False):
    model={'claude':'claude-sonnet-4-6','gemini':'gemini-3.5-flash-lite','gpt':'gpt-5.4-mini-2026-03-17'}[p]
    if p=='gpt':os.environ.setdefault('GEMINI_API_KEY','')
    job=Run(p,model,{'claude':120,'gemini':115,'gpt':95}[p])
    if p=='gpt':
        job.url='https://api.openai.com/v1/responses'
        job.headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'].strip()}
    job.events=Path('events',p+'.jsonl')
    def invoke(task):
        r,bs=task
        msg=r['prompt'];raw=[base64.b64encode(x).decode('ascii') for x in bs]
        tag=r['id']+' '+r.get('key','')+' '+r['arm']
        if p=='claude':
            content=[dict(type='image',source=dict(type='base64',media_type='image/jpeg',data=x)) for x in raw]
            body=dict(model=model,temperature=0,max_tokens=512 if extended else 128,messages=[dict(role='user',content=content+[dict(type='text',text=msg)])])
            d,t=job.request(body,tag)
            out=''.join(x['text'] for x in d['content'] if x['type']=='text')
            ver=d['model'];u=d['usage'];stop=d['stop_reason']
        if p=='gpt':
            content=[dict(type='input_image',image_url='data:image/jpeg;base64,'+x,detail='high') for x in raw]
            body=dict(model=model,store=False,reasoning={'effort':'none'},max_output_tokens=1500 if writer else 128,input=[dict(role='user',content=content+[dict(type='input_text',text=msg)])])
            if writer:
                fields={'f%02d'%k:{'type':'string'} for k in range(1,17)}
                body['text']={'format':dict(type='json_schema',name='timeline',strict=True,schema=dict(type='object',properties=fields,required=list(fields),additionalProperties=False))}
            d,t=job.request(body,tag)
            out=''.join(v.get('text','') for x in d['output'] if x['type']=='message' for v in x['content'])
            ver=d['model'];u=d['usage'];stop=d['status']
        if p=='gemini':
            parts=[dict(inlineData=dict(mimeType='image/jpeg',data=x)) for x in raw]
            body=dict(contents=[dict(role='user',parts=parts+[dict(text=msg)])],generationConfig=dict(maxOutputTokens=128,thinkingConfig=dict(thinkingLevel='MINIMAL')))
            if not writer:
                body['generationConfig'].update(responseMimeType='text/x.enum',responseSchema=dict(type='STRING',enum=list(r['valid'])))
            d,t=job.request(body,tag)
            cand=d.get('candidates',[{}])[0]
            parts=cand.get('content',{}).get('parts',[])
            out=''.join(x['text'] for x in parts if 'text' in x and not x.get('thought'))
            ver=d.get('modelVersion',model);u=d.get('usageMetadata',{});stop=cand.get('finishReason','blocked')
        with job.lock:append(path,dict(**r,output=out,model=ver,usage=u,stop=stop,utc=utc(),seconds=t))

    if not jobs:return
    invoke(jobs[0])
    with cf.ThreadPoolExecutor(8) as pool:
        for j,_ in enumerate(pool.map(invoke,jobs[1:]),2):
            if j%25==0 or j==len(jobs):print(p,j,len(jobs),flush=True)
if __name__=='__main__':
    extended='--extended' in sys.argv
    p=sys.argv[1]
    if extended:assert p=='claude'
    rel={r['id'] for r in records(Path('retrieval.jsonl'))}
    path=Path('extended' if extended else 'runs',p+'.jsonl');cache=Path(sys.argv[2])
    done={(x['id'],x['arm']) for x in records(path)}
    jobs=[]
    for r in records(Path('requests.jsonl')):
        if (r['id'],r['arm']) in done or (extended and r['id'] not in rel):continue
        bs=[(cache/r['key']/'local.jpg').read_bytes()] if r['hashes'] else []
        assert r['hashes']==[hashlib.sha256(b).hexdigest() for b in bs]
        jobs.append((r,bs))
    execute(p,path,jobs,extended=extended)
