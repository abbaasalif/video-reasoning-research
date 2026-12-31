"""One tiny image choice per hosted reader, scored nowhere. No real recording, keys or task labels."""
import json,hashlib,concurrent.futures,sys
from pathlib import Path
import hosted,transport
request=transport.requests.Session.post
def report(self,*args,**kwargs):
    r=request(self,*args,**kwargs)
    if not r.ok:
        msg=r.json().get('error',{}).get('message','').lower()
        print('response code',r.json().get('error',{}).get('code',''),'limit reached', 'limit' in msg,'quota exceeded', 'quota' in msg,flush=True);reason=next((term for term in ['prepayment credits are depleted','monthly spending cap','insufficient credit','credit balance','billing','api key','quota','model'] if term in msg),'provider_error')
        raise SystemExit(str(r.status_code)+' '+reason)
    return r
transport.requests.Session.post=report
base=Path('../../work/tempo')
def probe(t):
    p=base/(t+'.probe.jsonl')
    b=Path('../Physics/preview29.png').read_bytes()
    import cv2,numpy as np
    b=cv2.imencode('.jpg',cv2.resize(cv2.imdecode(np.frombuffer(b,np.uint8),1),(192,120)))[1].tobytes()
    r=dict(id='check',arm='check',hashes=[hashlib.sha256(b).hexdigest()],valid='AB',allowed='AB',prompt='Is this a scene with marbles (A) or a forest (B)? Reply only A or B.')
    try:
        hosted.execute(t,p,[(r,[b])],extended=True)
        data=json.loads(p.read_bytes().splitlines()[-1])
        print(t,'OK',data['model'],flush=True)
    except SystemExit as e:print(t,str(e),flush=True)
    except Exception as e:print(t,type(e).__name__,flush=True)
if __name__=='__main__':
    for f in ['events','runs']:Path(f).mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(probe,sys.argv[1:] or 'gpt astra claude sonnet gemini neon'.split()))


