from trial import *
import concurrent.futures as cf,base64
from transport import Run
def execute(p,cache,second=False,order=False,custom=None,structured=False):
    model={'claude':'claude-sonnet-4-6','gemini':'gemini-3.5-flash-lite','gpt':'gpt-5.4-mini-2026-03-17'}[p]
    if p=='gpt':os.environ.setdefault('GEMINI_API_KEY','')
    job=Run(p,model,{'claude':120,'gemini':115,'gpt':95}[p])
    if p=='gpt':
        job.url='https://api.openai.com/v1/responses'
        job.headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'].strip()}
    job.events=Path('events',p+'.jsonl')
    path=Path('order' if order else 'focus' if second else 'schema' if structured else 'runs',p+'.jsonl')
    if custom:path=custom[0]
    def invoke(task):
        r,bs=task if second or order or custom else load(cache,*task)
        msg=r['prompt'];raw=[base64.b64encode(x).decode('ascii') for x in bs]
        tag=r['id']+' '+r['variant']+' '+r['arm']
        if p=='claude':
            content=[dict(type='image',source=dict(type='base64',media_type='image/jpeg',data=x)) for x in raw]
            body=dict(model=model,temperature=0,max_tokens=128,messages=[dict(role='user',content=content+[dict(type='text',text=msg)])])
            d,t=job.request(body,tag)
            out=''.join(x['text'] for x in d['content'] if x['type']=='text')
            ver=d['model'];u=d['usage'];stop=d['stop_reason']
        if p=='gpt':
            content=[dict(type='input_image',image_url='data:image/jpeg;base64,'+x,detail='high') for x in raw]
            body=dict(model=model,store=False,reasoning={'effort':'none'},max_output_tokens=128,input=[dict(role='user',content=content+[dict(type='input_text',text=msg)])])
            d,t=job.request(body,tag)
            out=''.join(v.get('text','') for x in d['output'] if x['type']=='message' for v in x['content'])
            ver=d['model'];u=d['usage'];stop=d['status']
        if p=='gemini':
            parts=[dict(inlineData=dict(mimeType='image/jpeg',data=x)) for x in raw]
            body=dict(contents=[dict(role='user',parts=parts+[dict(text=msg)])],generationConfig=dict(maxOutputTokens=128,thinkingConfig=dict(thinkingLevel='MINIMAL')))
            if structured:
                body['generationConfig'].update(responseMimeType='text/x.enum',responseSchema=dict(type='STRING',enum=list('ABCDEF')))
            d,t=job.request(body,tag)
            cand=d.get('candidates',[{}])[0]
            parts=cand.get('content',{}).get('parts',[])
            out=''.join(x['text'] for x in parts if 'text' in x and not x.get('thought'))
            ver=d.get('modelVersion',model);u=d.get('usageMetadata',{});stop=cand.get('finishReason','blocked')
        with job.lock:append(path,dict(**r,output=out,model=ver,usage=u,stop=stop,utc=utc(),seconds=t))
    if custom:
        for item in custom[1]:invoke(item)
        return
    if order:
        if '--positions' in sys.argv:
            from grounded import schedule
            path=Path('positions',p+'.jsonl')
        else:
            from ordering import schedule
        return schedule(cache,path,invoke)
    if second:
        from focus import schedule
        return schedule(cache,path,invoke)
    todo=pending(cache,p,path)
    if structured:
        assert p=='gemini'
        todo=[r for r in todo if r[0]=='s256' and r[1] in ['raw','local']]
    for var in dict.fromkeys(x[0] for x in todo):
        batch=[x for x in todo if x[0]==var]
        if any(not (cache/var/x[2]['id']/'trace.json').exists() for x in batch):print('Not prepared',var);break
        invoke(batch.pop())
        with cf.ThreadPoolExecutor(8) as pool:
            for i,_ in enumerate(pool.map(invoke,batch),2):
                if i%50==0:print(p,var,i,flush=True)
if __name__=='__main__':execute(sys.argv[1],Path(sys.argv[2]),'--focus' in sys.argv,'--order' in sys.argv,structured='--schema' in sys.argv)
