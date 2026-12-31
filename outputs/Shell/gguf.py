"""Qwen4 MoE on a Colab GPU with official GGUF, external access disabled for inference."""
from prepare_gguf import *
import base64,zipfile
base='http://127.0.0.1:18091'
def media(r):
    raw=[(Path('video' if r['arm']=='native' else 'cache')/(h+'.jpg')).read_bytes() for h in r['hashes']]
    assert [hashlib.sha256(b).hexdigest() for b in raw]==r['hashes']
    if r['arm']=='native':
        # MJPEG in MP4 without a second lossy pass. Feed 32 frames at 2 fps.
        name=Path('clip_'+r['key']+'.mp4')
        if not name.exists():
            subprocess.run(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-r','2','-i','pipe:0','-c:v','copy','-an',str(name)],input=b''.join(raw),check=True)
        n=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','default=noprint_wrappers=1:nokey=1',str(name)])
        assert int(n)==32
        return [dict(type='video_url',video_url=dict(url='data:video/mp4;base64,'+base64.b64encode(name.read_bytes()).decode()))]
    return [dict(type='image_url',image_url=dict(url='data:image/jpeg;base64,'+base64.b64encode(b).decode())) for b in raw]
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
        alljobs=[]
        for tag in sys.argv[1:] or ['qwen4']:
            path=Path('runs',tag+'.jsonl')
            done={(r['id'],r['arm']) for r in records(path)}
            jobs=sorted([x for x in records(Path('native.jsonl' if tag=='native' else 'requests.jsonl')) if (x['id'],x['arm']) not in done],key=lambda x:(tuple(x['hashes']),x['id']))
            alljobs.append([(tag,path,r) for r in jobs])
        order=[g[0] for g in alljobs if g]+[j for g in alljobs for j in g[1:]]
        failed=set()
        for j,(tag,path,r) in enumerate(order):
            if tag in failed:continue
            start=time.monotonic()
            body=dict(messages=[dict(role='user',content=media(r)+[dict(type='text',text=r['prompt'])])],temperature=0,max_tokens=48 if r['arm']=='locate' else 16,seed=932,cache_prompt=True)
            if 'allowed' in r:
                body.update(grammar='root ::= ['+r['allowed']+']',max_tokens=1)
            res=http.post(base+'/v1/chat/completions',json=body,timeout=600)
            if not res.ok:
                print(tag,'error',res.status_code,res.text[:240],flush=True)
                failed.add(tag);continue
            obj=res.json();choice=obj['choices'][0]
            output=choice['message'].get('content') or ''
            meta=dict(model=checkpoint,revision=revision,device=json.loads(Path('hardware.json').read_text())['device'],quant='INT4-Q4_K' if muse else 'Q4_K_M',vision=vis.name,engine=release,settings=args[1:],cap=body["max_tokens"],reasoning_effort='low' if muse else 'off')
            u=obj['usage']
            assert u['prompt_tokens']>10,u
            append(path,dict(**r,**meta,output=output,utc=utc(),seconds=round(time.monotonic()-start,3),input_tokens=u['prompt_tokens'],output_tokens=u['completion_tokens'],timings=obj.get('timings',{}),stop=choice['finish_reason']))
            if j<5 or (j+1)%8==0:print(utc(),tag,j+1,repr(output[:16]),u['prompt_tokens'],round(time.monotonic()-start,2),flush=True)
        print('unsuccessful',failed,flush=True)
    finally:
        server.terminate()
        try:server.wait(timeout=15)
        except subprocess.TimeoutExpired:server.kill()
        with zipfile.ZipFile('povout.zip','w',8) as z:
            for file in Path('runs').glob('*.jsonl'):z.write(file)
    print('Finished all',flush=True)
if __name__=='__main__':run()






