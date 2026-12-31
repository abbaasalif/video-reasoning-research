from benchmark import *
import sys, requests, base64, subprocess, os, time, concurrent.futures, datetime
coding="""Write a short Python function fuse(frames) using cv2 and numpy to restore a single unmasked image from four video frames of a static image. Each frame has a different quadrant visible, all other pixels are black. Frames are already decoded HxWx3 BGR uint8 numpy arrays, same size. Frame order is unknown. Return one BGR uint8 array. Only output the function and necessary imports. No I/O."""
def ask(model,msg,imgs):
    data=[base64.b64encode(cv.imencode('.png',x)[1]).decode() for x in imgs]
    if model in ('gpt','reasoning'):
        body=dict(model='gpt-5.4-mini-2026-03-17',reasoning={'effort':'none'},max_output_tokens=400 if not imgs else 64,input=[dict(role='user',content=[dict(type='input_image',image_url='data:image/png;base64,'+x,detail='high') for x in data]+[dict(type='input_text',text=msg)])])
        if model=='reasoning':
            body.update(reasoning={'effort':'medium'},max_output_tokens=2048)
        r=requests.post('https://api.openai.com/v1/responses',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},json=body,timeout=120)
        if not r.ok:raise RuntimeError((r.status_code,r.json().get('error',{}).get('code')))
        d=r.json()
        if model=='reasoning' and d.get('status')=='incomplete' and not any(x['type']=='message' for x in d['output']):
            return '[output limit]',d['model'],d['usage']
        return next(x['content'][0]['text'] for x in d['output'] if x['type']=='message'),d['model'],d['usage']
    if model in ('claude','claude_low'):
        content=[dict(type='image',source=dict(type='base64',media_type='image/png',data=x)) for x in data]+[dict(type='text',text=msg)]
        s=json.dumps(dict(type='user',message=dict(role='user',content=content)))+'\n'
        effort=['--effort','low'] if model=='claude_low' else []
        r=subprocess.run(['claude','-p','--model','sonnet',*effort,'--no-session-persistence','--tools','','--input-format','stream-json','--output-format','stream-json','--verbose','--strict-mcp-config','--system-prompt','Answer the user concisely in the requested format.'],input=s,capture_output=True,text=True,encoding='utf8',timeout=300)
        if not r.stdout:raise RuntimeError(r.stderr[:150])
        d=json.loads(r.stdout.strip().splitlines()[-1])
        if d.get('is_error'):raise RuntimeError(d['result'][:160])
        return d['result'],str(list(d['modelUsage'])),d['usage']
    if model=='gemini':
        name=os.getenv('GEMINI_MODEL','gemini-2.5-flash')
        body={'contents':[{'parts':[{'inline_data':{'mime_type':'image/png','data':x}} for x in data]+[{'text':msg}]}]}
        r=requests.post('https://generativelanguage.googleapis.com/v1beta/models/'+name+':generateContent',headers={'x-goog-api-key':os.environ['GEMINI_API_KEY']},json=body,timeout=90)
        r.raise_for_status()
        d=r.json()
        return d['candidates'][0]['content']['parts'][-1]['text'],d['modelVersion'],d.get('usageMetadata')
    raise ValueError(model)
def run(task):
    row,arm,model=task
    msg=prompt(row['kind'],arm) if arm!='coding' else coding
    frames=inputs(row,arm) if arm!='coding' else []
    answer,version,usage=ask(model,msg,frames)
    return dict(id=row['id'],arm=arm,model=version,prompt=msg,output=answer,usage=usage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
if __name__=='__main__':
    model=sys.argv[1]
    path=Path(model+'.jsonl')
    done={(x['id'],x['arm']) for x in map(json.loads,path.read_text().splitlines())} if path.exists() else set()
    tasks=[(r,a,model) for r in items()[:int(sys.argv[2])] for a in sys.argv[3:] if (r['id'],a) not in done and (a!='coding' or r['id']=='M01')]
    if model=='claude_low':tasks=[t for t in tasks if t[0]['id'] in ('M27','M31')]
    with concurrent.futures.ThreadPoolExecutor(4 if model=='gpt' else 2) as pool:
        futures=[pool.submit(run,t) for t in tasks]
        for future in concurrent.futures.as_completed(futures):
            try:x=future.result()
            except (subprocess.TimeoutExpired,requests.Timeout):
                print("timeout",flush=True)
                continue
            except Exception:
                for f in futures:f.cancel()
                raise
            with path.open('a',encoding='ascii') as f:f.write(json.dumps(x)+'\n')
            print(x['id'],x['arm'],x['model'],x['output'][:120],flush=True)
