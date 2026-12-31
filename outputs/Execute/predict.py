"""Run the same executor on a new masked clip. Requires a reference time or an earlier Actor locator output."""
from evidence import *
from policies import answers
import argparse
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path,help='Masked clip or existing directory with frames.npy and trace.json')
    p.add_argument('out',type=Path)
    p.add_argument('--question',required=True)
    p.add_argument('--reference',required=True)
    p.add_argument('--options',nargs='+',required=True,help='Four or five substantive choices in order, without letters')
    p.add_argument('--order-only',action='store_true',help='Use unique event overrides when applicable')
    a=p.add_mutually_exclusive_group(required=True)
    a.add_argument('--seconds',type=float)
    a.add_argument('--track',type=Path,help='tracks.json from the Actor locator')
    a.add_argument('--start',action='store_true')
    p.add_argument('--outputs',type=Path,help='JSON object containing direct, focus and locate replies as strings')
    p.add_argument('--api',choices=['gpt','astra','claude','sonnet','gemini','neon'],help='Send the two boards per job to a hosted model')
    x=p.parse_args()
    if x.api and x.outputs:p.error('Choose one response source')
    if len(x.options) not in (4,5):p.error('Supply 4 or 5 choices')
    out=x.out
    out.mkdir(parents=True,exist_ok=False)
    if x.video.is_dir():
        a=np.load(x.video/'frames.npy',allow_pickle=False)
        trace=json.loads((x.video/'trace.json').read_text('utf8'))
    else:
        trace=decode(x.video,out)
        a=np.load(out/'frames.npy',allow_pickle=False)
        trace['sha']=sha(x.video.read_bytes())
    (out/'trace.json').write_text(json.dumps(trace),'utf8')
    if x.track:tr=json.loads(x.track.read_text('utf-8-sig'))
    else:
        sec=0 if x.start else x.seconds
        if not 0<=sec<=trace['length']/trace['fps']:p.error('Reference time outside clip')
        tr=dict(center=min(range(128),key=lambda i:abs(trace['slots'][i]['seconds']-sec)),status='boundary' if x.start else 'supplied')
    assert 0<=tr['center']<128
    t=dict(id='query',group='query',key='clip',question=x.question,options='\n'.join(c+'. '+o for c,o in zip('ABCDEF',x.options+['cannot answer'])))
    jobs=[];queries=[]
    def add(uid,key,arm,prompt,imgs):
        for b in imgs:(out/(sha(b)+'.jpg')).write_bytes(b)
        jobs.append((dict(id=uid,key=key,arm=arm,prompt=prompt,hashes=[sha(b) for b in imgs]),imgs))
    emit(t,a,trace,dict(phrase=x.reference,start=x.start),tr,add,queries,{})
    q=queries[0]
    q['order_only']=x.order_only or q['order_only']
    put(out/'requests.jsonl',[r for r,b in jobs]);put(out/'queries.jsonl',queries)
    if x.api:
        from hosted import execute
        execute(x.api,out/'answers.jsonl',jobs)
        reply={r['arm']:r['output'] for r in records(out/'answers.jsonl')}
    elif x.outputs:reply=json.loads(x.outputs.read_text('utf-8-sig'))
    else:
        print('Prepared requests offline in',out)
        return
    p,detail=answers(reply['direct'],reply['focus'],reply['locate'],q,x.question)
    (out/'decision.json').write_text(json.dumps(dict(policies=p,trace=detail),indent=2),'utf8')
    print(p)
if __name__=='__main__':main()
