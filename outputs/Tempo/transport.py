from trial import *
import os,requests,threading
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
                r=self.local.s.post(self.url,json=body,headers=self.headers,timeout=(12,600 if self.claude else 180),allow_redirects=False)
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
            if status not in (0,408,429,500,502,503,504,529) or why in ('daily_quota','insufficient_quota','insufficient_credit','credit_balance_exhausted') or attempt==4:
                self.abort.set()
                raise RuntimeError(f'{status} {why}')
            self.abort.wait(delay)






