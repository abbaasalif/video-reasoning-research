from trial import *
import concurrent.futures as cf,base64
from transport import Run
def execute(tag,path,jobs,schema=None,extended=False):
    p={"astra":"gpt","neon":"gemini","sonnet":"claude"}.get(tag,tag)
    model={'astra':'gpt-6.3-astra','sonnet':'claude-sonnet-5-6','neon':'gemini-4-neon','claude':'claude-sonnet-4-6','gemini':'gemini-3.5-flash-lite','gpt':'gpt-5.4-mini-2026-03-17'}[tag]
    if p=='gpt':os.environ.setdefault('GEMINI_API_KEY','')
    job=Run(p,model,{'claude':120,'gemini':115,'gpt':95}[p])
    if p=='gpt':
        job.url='https://api.openai.com/v1/responses'
        job.headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'].strip()}
    job.events=Path('events',tag+'.jsonl')
    which=tag
    def invoke(task):
        r,bs=task
        msg=r['prompt'];raw=[base64.b64encode(x).decode('ascii') for x in bs]
        tag=r['id']+' '+r.get('key','')+' '+r['arm']
        if p=='claude':
            content=[dict(type='image',source=dict(type='base64',media_type='image/jpeg',data=x)) for x in raw]
            body=dict(model=model,temperature=0,max_tokens=128,messages=[dict(role='user',content=content+[dict(type='text',text=msg)])])
            if which=='sonnet':
                body.pop('temperature')
                body['max_tokens']=512
                body['output_config']={'effort':'low'}
            if extended:
                if p=='claude':body['max_tokens']=1536
                if p=='gpt':body['max_output_tokens']=2048
                if p=='gemini':body['generationConfig']['maxOutputTokens']=4096
            d,t=job.request(body,tag)
            out=''.join(x['text'] for x in d['content'] if x['type']=='text')
            ver=d['model'];u=d['usage'];stop=d['stop_reason']
        if p=='gpt':
            content=[dict(type='input_image',image_url='data:image/jpeg;base64,'+x,detail='high') for x in raw]
            body=dict(model=model,store=False,reasoning={'effort':'none'},max_output_tokens=800 if schema else 128,input=[dict(role='user',content=content+[dict(type='input_text',text=msg)])])
            if which=='astra':
                body['reasoning']={'effort':'low'}
                body['max_output_tokens']=1024
            if schema:
                body['text']={'format':dict(type='json_schema',name='match',strict=True,schema=schema)}
            if extended:
                if p=='claude':body['max_tokens']=1536
                if p=='gpt':body['max_output_tokens']=2048
                if p=='gemini':body['generationConfig']['maxOutputTokens']=4096
            d,t=job.request(body,tag)
            out=''.join(v.get('text','') for x in d['output'] if x['type']=='message' for v in x['content'])
            ver=d['model'];u=d['usage'];stop=d['status']
        if p=='gemini':
            parts=[dict(inlineData=dict(mimeType='image/jpeg',data=x)) for x in raw]
            body=dict(contents=[dict(role='user',parts=parts+[dict(text=msg)])],generationConfig=dict(maxOutputTokens=128,thinkingConfig=dict(thinkingLevel='MINIMAL')))
            if which=='neon':
                body['generationConfig'].update(maxOutputTokens=1024,thinkingConfig=dict(thinkingLevel='LOW'))
            if not schema and 'valid' in r:
                body['generationConfig'].update(responseMimeType='text/x.enum',responseSchema=dict(type='STRING',enum=list(r['valid'])))
            if extended:
                if p=='claude':body['max_tokens']=1536
                if p=='gpt':body['max_output_tokens']=2048
                if p=='gemini':body['generationConfig']['maxOutputTokens']=4096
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

def run(tag,cache):
    path=Path('runs',tag+'.jsonl')
    done={(r['arm'],r['id']) for r in records(path)}
    jobs=[]
    for r in records(Path('requests.jsonl')):
        if (r['arm'],r['id']) in done:continue
        images=[(cache/(h+'.jpg')).read_bytes() for h in r['hashes']]
        assert [hashlib.sha256(b).hexdigest() for b in images]==r['hashes']
        jobs.append((r,images))
    if sys.argv[-1]=='--extend':
        from metrics import parse
        path2=Path('extensions',tag+'.jsonl')
        done={(r['arm'],r['id']) for r in records(path2)}
        jobs=[]
        for x in records(path):
            if (x['arm'],x['id']) in done or x['stop'] not in ('MAX_TOKENS','max_tokens','incomplete') or parse(x['output']) in x['valid']:continue
            r={k:x[k] for k in ['id','key','arm','hashes','prompt','valid']}
            images=[(cache/(h+'.jpg')).read_bytes() for h in r['hashes']]
            assert [hashlib.sha256(b).hexdigest() for b in images]==r['hashes']
            jobs.append((r,images))
        print('Budget extensions',len(jobs),flush=True)
        execute(tag,path2,jobs,extended=True)
    else:execute(tag,path,jobs)
if __name__=='__main__':run(sys.argv[1],Path(sys.argv[2]))

