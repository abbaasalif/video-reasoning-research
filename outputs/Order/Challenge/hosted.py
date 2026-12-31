from protocol import *
from transport import Run
import concurrent.futures as cf,base64
def uri(x):return base64.b64encode(x).decode()
def execute(tag,selection=None,limit=0):
    p={'astra':'gpt','neon':'gemini','sonnet':'claude'}.get(tag,tag)
    model={'astra':'gpt-6.3-astra','sonnet':'claude-sonnet-5-6','neon':'gemini-4-neon','claude':'claude-sonnet-4-6','gemini':'gemini-3.5-flash-lite','gpt':'gpt-5.4-mini-2026-03-17'}[tag]
    if p=='gpt':os.environ.setdefault('GEMINI_API_KEY','')
    job=Run(p,model,{'claude':55,'gemini':50,'gpt':65}[p])
    if p=='gpt':
        job.url='https://api.openai.com/v1/responses'
        job.headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'].strip()}
    job.events=Path('events',tag+'.jsonl')
    path=Path('final',tag+'.jsonl')
    budget=selection=='budget'
    repair=selection=='repair'
    prior={(x['id'],x['arm']):x for x in records(path)}
    if budget:
        from score import parse
        assert tag=='sonnet'
        path=Path('budget',tag+'.jsonl')
        selection=None
        limited={k for k,r in prior.items() if r['calls'][-1]['stop']=='max_tokens' and parse(r['output'])=='--'}
        print('Answer cap sensitivity',len(limited),flush=True)
    if repair:
        from guarded import inspect_code
        path=Path('corrections',tag+'.jsonl')
        selection='DE'
        revisions={k:inspect_code(r['calls'][0]['output'],pixels(k[0])[1]) for k,r in prior.items() if r['tool']}
        revised={k for k,t in revisions.items() if t['feedback']!=prior[k]['tool']['feedback']}
        print('Feedback corrections',tag,len(revised),flush=True)
    done={(r['id'],r['arm']) for r in records(path)}
    todo=[k for k in jobs(tag,selection) if k not in done and (not repair or k in revised) and (not budget or k in limited)]
    if limit:todo=todo[:limit]
    def invoke(task):
        uid,a=task
        raw=[uri(cv.imencode('.png',im)[1]) for im in media(uid,a)] if a not in 'AB' else []
        calls=[]
        def call(msg,code):
            label=uid+' '+a+' '+str(len(calls))
            cap=(500 if code else 96) if tag not in ('sonnet','astra','neon') else (1600 if code else 1024)
            if tag in ('sonnet','claude'):cap=2304
            if tag=='neon':cap=4096
            if budget:cap=6144
            if p=='claude':
                content=[dict(type='image',source=dict(type='base64',media_type='image/png',data=x)) for x in raw]
                body=dict(model=model,max_tokens=cap,messages=[dict(role='user',content=content+[dict(type='text',text=msg)])])
                if tag=='sonnet':body['output_config']={'effort':'low'}
                else:body['temperature']=0
                d,t=job.request(body,label)
                out=''.join(x['text'] for x in d['content'] if x['type']=='text')
                ver=d['model'];u=d['usage'];stop=d['stop_reason']
            if p=='gpt':
                content=[dict(type='input_image',image_url='data:image/png;base64,'+x,detail='high') for x in raw]
                body=dict(model=model,store=False,reasoning={'effort':'low' if tag=='astra' else 'none'},max_output_tokens=cap,input=[dict(role='user',content=content+[dict(type='input_text',text=msg)])])
                d,t=job.request(body,label)
                out=''.join(v.get('text','') for x in d['output'] if x['type']=='message' for v in x['content'])
                ver=d['model'];u=d['usage'];stop=d['status']
            if p=='gemini':
                parts=[dict(inlineData=dict(mimeType='image/png',data=x)) for x in raw]
                if a in 'AB':
                    clip=Path('clips',uid+('_clean' if a=='A' else '_mask')+'.avi')
                    parts=[dict(inlineData=dict(mimeType='video/avi',data=uri(clip.read_bytes())),videoMetadata={'fps':2})]
                body=dict(contents=[dict(role='user',parts=parts+[dict(text=msg)])],generationConfig=dict(maxOutputTokens=cap,thinkingConfig=dict(thinkingLevel='LOW' if tag=='neon' else 'MINIMAL')))
                d,t=job.request(body,label)
                cand=d.get('candidates',[{}])[0];parts=cand.get('content',{}).get('parts',[])
                out=''.join(x['text'] for x in parts if 'text' in x and not x.get('thought'))
                ver=d.get('modelVersion',model);u=d.get('usageMetadata',{});stop=cand.get('finishReason','blocked')
            result=dict(prompt=msg,code=code,model=ver,cap=cap,usage=u,output=out,stop=stop,seconds=t,utc=utc())
            with job.lock:append(Path('calls',tag+'.jsonl'),dict(id=uid,arm=a,**result))
            calls.append(result)
        if budget:
            r=prior[task]
            calls.extend(r['calls'][:-1])
            call(r['calls'][-1]['prompt'],False)
            with job.lock:
                append(path,decision(tag,uid,a,calls,r['tool']))
                print(tag,uid,a,calls[-1]['stop'],flush=True)
            return
        if repair:calls.append(prior[task]['calls'][0])
        else:call(prompt(uid,a),a in 'DE')
        tool=None
        if a in 'DE':
            from guarded import inspect_code
            tool=revisions[task] if repair else inspect_code(calls[0]['output'],pixels(uid)[1])
            call(prompt(uid,a,tool['feedback']),False)
        with job.lock:
            append(path,decision(tag,uid,a,calls,tool))
            print(tag,uid,a,'tokens',calls[0]['usage'].get('input_tokens',calls[0]['usage'].get('promptTokenCount')),calls[-1]['stop'],repr(calls[-1]['output'][:10]),tool and tool['status'],flush=True)
    if todo:
        invoke(todo[0])
        with cf.ThreadPoolExecutor(4) as pool:list(pool.map(invoke,todo[1:]))
    print(tag,'complete',len(todo),flush=True)
if __name__=='__main__':execute(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None,int(sys.argv[3]) if len(sys.argv)>3 else 0)

