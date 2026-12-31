"""Example on a new clip. Offline by default; add --locate to enable API use."""
from make import *
from locate import locate
import argparse
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--question',required=True);p.add_argument('--reference',required=True)
    p.add_argument('--options',nargs='+',required=True,help='Four or five choices, no letters or abstention')
    p.add_argument('--boundary',action='store_true')
    p.add_argument('--locate',action='store_true',help='Send visual evidence to GPT-5.4 mini')
    p.add_argument('--api',choices=['gpt','claude','gemini','astra','neon','sonnet'],help='Send generated boards and question to this API')
    p.add_argument('--retry',action='store_true',help='Ask wide first and call the locator and tracked replay only on abstention or invalid output')
    a=p.parse_args()
    if a.retry and (not a.api or a.locate):p.error('--retry requires --api and replaces --locate')
    if len(a.options) not in (4,5):p.error('supply 4 or 5 options')
    out=a.out;out.mkdir(parents=True,exist_ok=False)
    clip=out/'clip';clip.mkdir()
    t=dict(key='clip',group='query',phrase=a.reference,context=a.question,start=a.boundary)
    q=dict(question=a.question,options='\n'.join(f'{l}. {o}' for l,o in zip('ABCDEF',a.options+['cannot answer'])))
    msg,valid=prompt(q)
    trace=decode(a.video,clip)
    (out/'trace.json').write_text(json.dumps(trace))
    f=np.load(clip/'frames.npy')
    from integrate import read_video
    wide=board(read_video(a.video,16)[0]['local'],list(range(16)))
    images={'global32':board(f,list(range(2,128,8)))}
    def job(arm,img):
        return (dict(id='query',key='clip',arm=arm,prompt=msg,valid=valid,hashes=[sha(wide),sha(img)]),[wide,img])
    if a.retry:
        from api import execute
        from metrics import parse
        for name,img in [('whole',wide),('global32',images['global32'])]:(out/(name+'.jpg')).write_bytes(img)
        first=job('global32',images['global32'])
        put(out/'requests.jsonl',[first[0]])
        execute(a.api,out/'answers.jsonl',[first],extended=a.api in ('claude','neon'))
        letter=parse(records(out/'answers.jsonl')[0]['output'])
        if letter in valid[:-1]:
            print('wide',letter,out);return
    if a.locate or a.retry:
        locate([t],out,out/'locator')
        tr,b,z=enrich(t,f,*[records(out/'locator'/(s+'.jsonl'))[0] for s in ('find','verify','seed')])
        tr['seconds']=[trace['slots'][i]['seconds'] for i in tr['indices']]
        (out/'tracks.json').write_text(json.dumps(tr))
        images.update(actor=b,tracked=z)
    (out/'whole.jpg').write_bytes(wide);jobs=[]
    for arm,img in images.items():
        (out/(arm+'.jpg')).write_bytes(img)
        jobs.append((dict(id='query',key='clip',arm=arm,prompt=msg,valid=valid,hashes=[sha(wide),sha(img)]),[wide,img]))
    put(out/'requests.jsonl',[r for r,ims in jobs])
    if a.api:
        from api import execute
        execute(a.api,out/'answers.jsonl',[jobs[-1]] if a.retry else jobs,extended=a.api in ('claude','neon'))
        for r in records(out/'answers.jsonl'):print(r['arm'],r['output'])
    print(out)
if __name__=='__main__':main()


