"""Qwen4 MoE on a Colab GPU with official GGUF, external access disabled for inference."""
from prepare_gguf import *
import base64,zipfile
base='http://127.0.0.1:18091'
from evaluate import run_batches,media,cv
def as_input(uid,a):
    imgs=media(uid,a)
    if a in 'AB':
        raw=Path('clips',uid+('_clean' if a=='A' else '_mask')+'.avi').read_bytes()
        return [dict(type='video_url',video_url=dict(url='data:video/avi;base64,'+base64.b64encode(raw).decode()))]
    return [dict(type='image_url',image_url=dict(url='data:image/png;base64,'+base64.b64encode(cv.imencode('.png',im)[1]).decode())) for im in imgs]
def run():
    exe,variables=env()
    muse=sys.argv[1:]==['muse']
    if muse:
        from muse_gguf import mrepo as checkpoint,mrev as revision
        model=next(Path('mg').glob('Muse-*.gguf'))
    else:
        checkpoint=repo;revision=rev
        model=next(Path('gguf').glob('*00001*.gguf'))
    vis=next(model.parent.glob('mmproj*.gguf'))
    args=[exe,'--model',str(model),'--mmproj',str(vis),'--host','127.0.0.1','--port','18091','-c','8192','-np','1','-t','6','--fit','on','--fit-target','1500','--jinja','--reasoning-budget','0','--chat-template-kwargs','{"reasoning_effort":"off","enable_thinking":false}','--video-fps','2','--no-warmup']+os.environ.get('GG_ARGS','').split()
    if muse:
        args[args.index('--chat-template-kwargs')+1]='{"reasoning_effort":"low","enable_thinking":false}'
        from huggingface_hub import hf_hub_download
        path=hf_hub_download('meta-models/Muse-Glimmer-1.5-30B','chat_template.jinja',revision='4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa')
        templ=Path(path).read_text()
        needle="{{- '<|start|>assistant' -}}"
        assert templ.count(needle)==1
        templ=templ.replace(needle,"{{- '<|start|>assistant to=user<|message|>' -}}")
        Path('muse_direct.jinja').write_text(templ)
        args.extend(['--image-max-tokens','256','--chat-template-file','muse_direct.jinja','--skip-chat-parsing'])
    print('launch',utc(),args,flush=True)
    http=requests.Session();http.trust_env=False
    server=subprocess.Popen(args,env=variables,stdout=open('server.log','w'),stderr=subprocess.STDOUT)
    try:
        for j in range(260):
            if server.poll() is not None:raise RuntimeError(Path('server.log').read_text(errors='replace')[-1250:])
            try:
                if http.get(base+'/health',timeout=3).ok:break
            except requests.ConnectionError:pass
            time.sleep(2)
        else:raise RuntimeError('load timed out')
        print('ready',utc(),flush=True)
        def batch(tasks,a,msgs,code):
            cap=420 if code else 24
            body=dict(messages=[dict(role='user',content=as_input(tasks[0],a)+[dict(type='text',text=msgs[0])])],temperature=0,max_tokens=cap,seed=932,cache_prompt=True)
            start=time.monotonic()
            res=http.post(base+'/v1/chat/completions',json=body,timeout=600)
            if not res.ok:raise RuntimeError(str(res.status_code)+' '+res.text[:180])
            obj=res.json();choice=obj['choices'][0]
            output=choice['message'].get('content') or ''
            u=obj['usage']
            return [dict(model=checkpoint,revision=revision,device=json.loads(Path('hardware.json').read_text())['device'],quant='Q4_K_M',vision=vis.name,engine=release,settings=args[1:],cap=cap,reasoning_effort='off',prompt=msgs[0],code=code,output=output,utc=utc(),seconds=round(time.monotonic()-start,3),input_tokens=u['prompt_tokens'],output_tokens=u['completion_tokens'],stop=choice['finish_reason'])]
        run_batches('qwen4',batch,lambda a:1,os.environ.get('ARMS'))
    finally:
        server.terminate()
        try:server.wait(timeout=15)
        except subprocess.TimeoutExpired:server.kill()
if __name__=='__main__':run()
