"""Gemini supplement. Send the original lossless two-second AVI as video, requesting 2 fps."""
from direct import *

def verified_clip(r):
    p=Path('data',r['id'],'clip.avi')
    cap=cv.VideoCapture(str(p))
    assert cap.get(cv.CAP_PROP_FPS)==2
    frames=inputs(r,'video')
    for im in frames:
        ok,f=cap.read()
        assert ok and np.array_equal(im,f)
    assert not cap.read()[0]
    cap.release()
    return p.read_bytes(),frames

def run(r):
    clip,frames=verified_clip(r)
    q=question(r['kind'],'video')
    part={'inlineData':dict(mimeType='video/avi',data=base64.b64encode(clip).decode('ascii')),'videoMetadata':{'fps':2}}
    body={'contents':[dict(role='user',parts=[part,dict(text=q)])],
          'generationConfig':{'maxOutputTokens':2048,'thinkingConfig':{'thinkingLevel':'MINIMAL'}},
          'systemInstruction':{'parts':[{'text':'Answer the user concisely in the requested format.'}]}}
    d,t=job.request(body,r['id']+' native_video')
    candidate=d.get('candidates',[{}])[0]
    parts=candidate.get('content',{}).get('parts',[])
    txt=''.join(x['text'] for x in parts if 'text' in x and not x.get('thought'))
    c=dict(prompt=q,hashes=[sha(x) for x in frames],clip_sha256=hashlib.sha256(clip).hexdigest(),fps=2,
           output=txt,functions=[],usage=d.get('usageMetadata',{}),version=d.get('modelVersion',job.model),
           stop=candidate.get('finishReason','blocked'),elapsed_s=t,mode='none',utc=utc())
    row=dict(id=r['id'],arm='native_video',provider='gemini',model=job.model,tool='direct',via='direct',result=None,output=txt,calls=[c])
    with job.lock:append(out,row)
    return c

if __name__=='__main__':
    job=Run('gemini','gemini-3.5-flash-lite',40)
    out=Path('video',job.path)
    out.parent.mkdir(exist_ok=True)
    job.events=out.parent/job.events
    done={x['id'] for x in read(out)}
    todo=[r for r in items() if r['id'] not in done]
    if todo and not done:
        c=run(todo.pop(0))
        print(c['version'],c['stop'],c['usage'],flush=True)
        assert c['stop']=='STOP' and any(t.get('modality')=='VIDEO' for t in c['usage']['promptTokensDetails'])
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for n,c in enumerate(pool.map(run,todo),1):
            if n%8==0 or n==len(todo):print(n,c['stop'],flush=True)
