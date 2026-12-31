"""Hosted API runners. Only the five operations in protocol.py can execute."""
from protocol import *
from transport import Run
import base64,sys,os,concurrent.futures,requests
p=sys.argv[1]
model={'claude':'claude-sonnet-4-6','gemini':'gemini-3.5-flash-lite','gpt':'gpt-5.4-mini-2026-03-17'}[p]
if p=='gpt':
    os.environ.setdefault('GEMINI_API_KEY','')
job=Run(p,model,{'claude':135,'gemini':84,'gpt':95}[p])
if p=='gpt':
    job.url='https://api.openai.com/v1/responses'
    job.headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'].strip()}
job.events=Path('events',p+'.jsonl')
path=Path('runs',p+'.jsonl')
system='Answer the user concisely in the requested format.'
def b64(x):return base64.b64encode(x).decode('ascii')
def ask(msg,imgs,a,r):
    raw=[b64(cv.imencode('.png',x)[1]) for x in imgs] if a!='video' else []
    tools=a in ['native','auto','required']
    required=a=='required'
    tag=r['id']+' '+a
    schema={'type':'object','properties':{},'additionalProperties':False}
    if p=='claude':
        content=[dict(type='image',source=dict(type='base64',media_type='image/png',data=x)) for x in raw]
        body=dict(model=model,temperature=0,max_tokens=2048,system=system,messages=[dict(role='user',content=content+[dict(type='text',text=msg)])])
        if tools:
            body['tools']=[dict(name=k,description=v,input_schema=schema) for k,v in ops.items()]
            body['tool_choice']=dict(type='any' if required else 'auto',disable_parallel_tool_use=True)
        d,t=job.request(body,tag)
        out=''.join(x['text'] for x in d['content'] if x['type']=='text')
        fn=[x['name'] for x in d['content'] if x['type']=='tool_use']
        ver=d['model'];u=d['usage'];stop=d['stop_reason']
    if p=='gpt':
        content=[dict(type='input_image',image_url='data:image/png;base64,'+x,detail='high') for x in raw]
        body=dict(model=model,store=False,reasoning={'effort':'none'},max_output_tokens=2048,instructions=system,input=[dict(role='user',content=content+[dict(type='input_text',text=msg)])])
        if tools:
            body.update(tools=[dict(type='function',name=k,description=v,parameters=schema,strict=True) for k,v in ops.items()],parallel_tool_calls=False,tool_choice='required' if required else 'auto')
        d,t=job.request(body,tag)
        out=''.join(v.get('text','') for x in d['output'] if x['type']=='message' for v in x['content'])
        fn=[x['name'] for x in d['output'] if x['type']=='function_call']
        ver=d['model'];u=d['usage'];stop=d['status']
    if p=='gemini':
        parts=[dict(inlineData=dict(mimeType='image/png',data=x)) for x in raw]
        if a=='video':
            clip=(root/r['id']/'clip.avi').read_bytes()
            assert sha(clip)==r['clip_sha']
            parts=[{'inlineData':dict(mimeType='video/avi',data=b64(clip)),'videoMetadata':{'fps':4}}]
        body=dict(contents=[dict(role='user',parts=parts+[dict(text=msg)])],generationConfig=dict(maxOutputTokens=2048,thinkingConfig=dict(thinkingLevel='MINIMAL')),systemInstruction=dict(parts=[dict(text=system)]))
        if tools:
            body.update(tools=[dict(functionDeclarations=[dict(name=k,description=v) for k,v in ops.items()])],toolConfig=dict(functionCallingConfig=dict(mode='ANY' if required else 'AUTO')))
        d,t=job.request(body,tag)
        cand=d.get('candidates',[{}])[0]
        parts=cand.get('content',{}).get('parts',[])
        out=''.join(x['text'] for x in parts if 'text' in x and not x.get('thought'))
        fn=[x['functionCall']['name'] for x in parts if 'functionCall' in x]
        ver=d.get('modelVersion',model);u=d.get('usageMetadata',{});stop=cand.get('finishReason','blocked')
    return dict(output=out,functions=fn,model=ver,usage=u,stop=stop)
def run(task):
    r,a=task
    rec=trial(r,a,ask)
    with job.lock:append(path,rec)
    return rec
if __name__=='__main__':
    if '--twins' in sys.argv:os.chdir('control')
    done={(x['id'],x['arm']) for x in read(path)}
    arms=['frames','grid','fuse','menu','native','single','guided','auto','required']+(['video'] if p=='gemini' else [])
    if '--twins' in sys.argv:arms=['frames']+(['video'] if p=='gemini' else [])
    todo=[(r,a) for a in arms for r in items() if (r['id'],a) not in done]
    if not done:
        print(model,run(todo.pop(0))['calls'][0]['stop'],flush=True)
    with concurrent.futures.ThreadPoolExecutor(12 if p=='claude' else 7) as pool:
        pending=[pool.submit(run,t) for t in todo]
        for j,f in enumerate(concurrent.futures.as_completed(pending),1):
            try:x=f.result()
            except Exception:
                job.abort.set()
                for i in pending:i.cancel()
                raise
            if j%24==0 or j==len(pending):print(p,j,x['arm'],flush=True)
