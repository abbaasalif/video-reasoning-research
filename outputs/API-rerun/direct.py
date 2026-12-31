"""Run in this directory. Credentials are read from environment variables only."""
from benchmark import *
from count import count
import base64, time, datetime, os, sys, requests, threading, concurrent.futures, argparse
from collections import Counter
from email.utils import parsedate_to_datetime
coding="""Write a short Python function fuse(frames) using cv2 and numpy to restore a single unmasked image from four video frames of a static image. Each frame has a different quadrant visible, all other pixels are black. Frames are already decoded HxWx3 BGR uint8 numpy arrays, same size. Frame order is unknown. Return one BGR uint8 array. Only output the function and necessary imports. No I/O."""
guide=' Keep it under 8 lines. Think of black as the neutral element of an associative OpenCV pixel operation. Avoid inferring any split coordinates.'
menu="""You may use one Python tool on these frames, or answer directly. FUSE returns one pixelwise maximum image using cv2.max. GRID returns a 2x2 layout. COMPONENTS returns red and blue connected-component counts after FUSE, assuming separated shapes. SUM returns red and blue counts summed over individual frames. Reply only with the exact tool name to call, or with your final answer."""
hint=""" Black is zero. Merge complementary evidence before reasoning. Avoid counting fragments as whole objects. If separated objects have distinct colors, connected components after merging can count them."""
desc={'FUSE':'Use cv2.max over all frames and return one restored image.','GRID':'Tile all frames into a 2x2 image.','COMPONENTS':'Use cv2.max to restore the image then count separate red and blue objects via connected components. Returns red,blue counts.','SUM':'Count red and blue connected components in each frame then sum the counts.'}
primary=['video','whole','grid','opencv']
controls=['single','reverse','repeat']
toolset=['text_equal','api_equal','auto','required','optional','guided']
programs=['coding','coding_guided']
groups=dict(primary=primary,controls=controls,tools=toolset,programs=programs,all=primary+programs+toolset+controls)
def question(k,arm):
    if arm in programs:return coding+(guide if arm=='coding_guided' else '')
    if arm not in toolset:return prompt(k,arm)
    base=prompt(k,'video')
    if arm in ('optional','guided'):return base+' '+menu+(hint if arm=='guided' else '')
    prefix=base.split('Reply')[0]
    if arm in ('text_equal','api_equal'):
        return prefix+'You can answer directly or call one tool. '+ ' '.join(n+' - '+v for n,v in desc.items())+' To request a tool, call it or return its exact name alone. For a final answer give just the eight letters or the red,blue number pair.'
    return prefix+'Use available tools if helpful. For a final answer give just the eight letters or the red,blue number pair.'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(x):return hashlib.sha256(x.tobytes()).hexdigest()
def read(p):return [json.loads(x) for x in p.read_text(encoding='ascii').splitlines()] if p.exists() else []
def append(p,x):
    with p.open('a',encoding='ascii') as f:f.write(json.dumps(x)+'\n')
class Run:
    def __init__(self,provider,model,rpm):
        self.provider=provider
        self.model=model
        assert re.fullmatch(r'[\w.-]+',model)
        self.claude=provider=='claude'
        self.path=Path(model+'.jsonl')
        self.lock=threading.Lock()
        self.abort=threading.Event()
        self.interval=60/rpm
        self.next=0
        self.local=threading.local()
        self.events=Path(model+'.events.jsonl')
        self.url='https://api.anthropic.com/v1/messages' if self.claude else 'https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent'
        self.headers=({'x-api-key':os.environ['ANTHROPIC_API_KEY'].strip(),'anthropic-version':'2023-06-01'} if self.claude else {'x-goog-api-key':os.environ['GEMINI_API_KEY'].strip()})
    def wait(self):
        while not self.abort.is_set():
            with self.lock:
                t=time.monotonic()
                if t>=self.next:
                    self.next=t+self.interval
                    return
                delay=self.next-t
            self.abort.wait(delay)
        raise RuntimeError('batch stopped')
    def request(self,body,tag):
        if not hasattr(self.local,'s'):self.local.s=requests.Session()
        for attempt in range(5):
            self.wait()
            started=time.monotonic()
            delay=2**(attempt+1)
            try:
                r=self.local.s.post(self.url,json=body,headers=self.headers,timeout=(12,110),allow_redirects=False)
                if r.status_code==200:
                    if not hasattr(self,'rates'):
                        self.rates={k:v for k,v in r.headers.items() if k.lower().startswith('anthropic-ratelimit-') and k.lower().endswith('-limit')}
                        print('Rate limits',self.rates,flush=True)
                    return r.json(),round(time.monotonic()-started,3)
                status=r.status_code
                try:er=r.json().get('error',{})
                except ValueError:er={}
                why=er.get('type',er.get('status','unknown'))
                reasons=[i.get('reason') for i in er.get('details',[]) if i.get('reason')]
                if reasons:why=reasons[0]
                if 'credit balance' in er.get('message','').lower():why='insufficient_credit'
                if status==429:
                    delay=max(delay,10)
                    for obj in er.get('details',[]):
                        for v in obj.get('violations',[]):
                            if 'day' in v.get('quotaId','').lower():why='daily_quota'
                        if obj.get('retryDelay','').rstrip('s').isdigit():delay=max(delay,int(obj['retryDelay'][:-1])+1)
                    if r.headers.get('retry-after','').isdigit():delay=max(delay,int(r.headers['retry-after'])+1)
            except requests.RequestException as e:status=0;why=type(e).__name__
            except Exception as e:status=-1;why=type(e).__name__
            with self.lock:
                append(self.events,dict(utc=utc(),tag=tag,status=status,reason=why,attempt=attempt+1))
                if status==429:self.next=max(self.next,time.monotonic()+delay)
            print(tag,status,why,'attempt',attempt+1,flush=True)
            if status not in (0,408,429,500,502,503,504,529) or why=='daily_quota' or attempt==4:
                self.abort.set()
                raise RuntimeError(f'{status} {why}')
            self.abort.wait(delay)
    def infer(self,msg,frames,mode,tag,coding=False):
        raw=[base64.b64encode(cv.imencode('.png',x)[1]).decode('ascii') for x in frames]
        if self.claude:
            imgs=[dict(type='image',source=dict(type='base64',media_type='image/png',data=x)) for x in raw]
            body=dict(model=self.model,temperature=0,max_tokens=2048,system='Answer the user concisely in the requested format.',messages=[dict(role='user',content=imgs+[dict(type='text',text=msg)])])
            if mode:
                body['tools']=[dict(name=n,description=v,input_schema={'type':'object','properties':{},'additionalProperties':False}) for n,v in desc.items()]
                body['tool_choice']=dict(type='any' if mode=='required' else 'auto',disable_parallel_tool_use=True)
            d,t=self.request(body,tag)
            parts=d['content']
            txt=''.join(x['text'] for x in parts if x['type']=='text')
            names=[x['name'] for x in parts if x['type']=='tool_use']
            usage=d['usage'];version=d['model'];stop=d['stop_reason']
        else:
            imgs=[dict(inlineData=dict(mimeType='image/png',data=x)) for x in raw]
            cfg={'maxOutputTokens':2048}
            if self.model.startswith('gemini-3'):cfg['thinkingConfig']={'thinkingLevel':'MINIMAL'}
            if self.model.startswith('gemini-2.5-flash'):cfg['thinkingConfig']={'thinkingBudget':0}
            body={'contents':[dict(role='user',parts=imgs+[dict(text=msg)])],'generationConfig':cfg,'systemInstruction':{'parts':[{'text':'Answer the user concisely in the requested format.'}]}}
            if mode:
                body['tools']=[dict(functionDeclarations=[dict(name=n,description=v) for n,v in desc.items()])]
                body['toolConfig']=dict(functionCallingConfig=dict(mode='ANY' if mode=='required' else 'AUTO'))
            d,t=self.request(body,tag)
            candidate=d.get('candidates',[{}])[0]
            parts=candidate.get('content',{}).get('parts',[])
            txt=''.join(x['text'] for x in parts if 'text' in x and not x.get('thought'))
            names=[x['functionCall']['name'] for x in parts if 'functionCall' in x]
            usage=d.get('usageMetadata',{});version=d.get('modelVersion',self.model);stop=candidate.get('finishReason','blocked')
        return dict(prompt=msg,hashes=[sha(x) for x in frames],output=txt,functions=names,usage=usage,version=version,stop=stop,elapsed_s=t,mode=mode or 'none',utc=utc())
    def run(self,task):
        r,a=task
        i,k=r['id'],r['kind']
        fs=[] if a in programs else inputs(r,'video' if a in toolset else a)
        mode=('required' if a=='required' else 'auto') if a in ('auto','api_equal','required') else None
        x=self.infer(question(k,a),fs,mode,i+' '+a,a in programs)
        calls=[x]
        action='direct';via='direct'
        if x['functions']:
            action=x['functions'][0];via='function'
        elif a in ('text_equal','api_equal','optional','guided') and norm(x['output']) in desc:
            action=norm(x['output']);via='text'
        result=None
        if action in desc:
            out=[];result=''
            if action=='FUSE':out=[recover(fs)]
            elif action=='GRID':out=[grid(fs)]
            elif action=='COMPONENTS':result=count(recover(fs))
            elif action=='SUM':result=','.join(map(str,np.sum([list(map(int,count(f).split(','))) for f in fs],axis=0)))
            follow=prompt(k,'grid' if action=='GRID' else 'whole') if out else 'OpenCV returned red,blue counts '+result+'. '+prompt(k,'whole')[11:]
            if out:result=sha(out[0])
            calls.append(self.infer(follow,out,None,i+' '+a+' follow'))
        rec=dict(id=i,arm=a,provider=self.provider,model=self.model,tool=action,via=via,result=result,output=calls[-1]['output'],calls=calls)
        with self.lock:append(self.path,rec)
        return rec
def main():
    p=argparse.ArgumentParser()
    p.add_argument('provider',choices=['claude','gemini'])
    p.add_argument('--model')
    p.add_argument('--group',default='all',choices=groups)
    p.add_argument('--n',type=int,default=32)
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--rpm',type=int,default=45)
    args=p.parse_args()
    model=args.model or ('claude-sonnet-4-6' if args.provider=='claude' else 'gemini-3.5-flash-lite')
    job=Run(args.provider,model,args.rpm)
    done={(x['id'],x['arm']) for x in read(job.path)}
    tasks=[]
    for g in [primary,programs,toolset[:2],toolset[2:],controls]:
        for r in items()[:args.n]:
            for a in g:
                if a not in groups[args.group] or (a in programs and r['id']!='M01') or (r['id'],a) in done:continue
                tasks.append((r,a))
    print(model,len(tasks),'pending',flush=True)
    if not tasks:return
    if not done:
        x=job.run(tasks.pop(0))
        print('First response',x['calls'][0]['version'],x['calls'][0]['stop'],x['output'][:35],flush=True)
    from concurrent.futures import ThreadPoolExecutor,as_completed
    with ThreadPoolExecutor(args.workers) as pool:
        futures=[pool.submit(job.run,t) for t in tasks]
        for j,f in enumerate(as_completed(futures),1):
            try:x=f.result()
            except Exception as e:
                job.abort.set()
                for f2 in futures:f2.cancel()
                print('Stopped',type(e).__name__,flush=True)
                raise SystemExit(2)
            if j%16==0 or j==len(tasks):print(j,x['id'],x['arm'],flush=True)
if __name__=='__main__':main()
