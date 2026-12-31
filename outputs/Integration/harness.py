"""Apply the tested preprocessing to any local MP4. No labels or network needed."""
from pathlib import Path
import argparse,hashlib,json
from integrate import read_video,encode,cv
def main():
    p=argparse.ArgumentParser(description='Recover chronological video views from moving black strips.')
    p.add_argument('video',type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--views',type=int,default=8)
    p.add_argument('--radius',type=int,default=12)
    p.add_argument('--question',help='A question, including options if applicable.')
    p.add_argument('--reference-a',type=Path,help='Optional image of a known moment in this video')
    p.add_argument('--reference-b',type=Path,help='Image of the second moment to locate')
    p.add_argument('--api',choices=['claude','gpt','gemini'],help='Explicitly send sampled images and question to this API.')
    p.add_argument('--arm',choices=['local','raw','maxima','compare'],default='local')
    args=p.parse_args()
    if bool(args.reference_a)!=bool(args.reference_b):p.error('Supply both reference images')
    if args.api and not (args.question or args.reference_a):p.error('Supply --question or both references with --api')
    if args.question and args.reference_a:p.error('Use either reference matching or a question')
    if args.views<1 or args.radius<0:p.error('Use positive view count and nonnegative radius')
    folder=args.out
    if folder.exists() and any(folder.iterdir()):p.error('Choose a new or empty output folder.')
    folder.mkdir(exist_ok=True,parents=True)
    pack,trace=read_video(args.video,args.views,args.radius)
    trace['images']={}
    for a,ims in pack.items():
        (folder/a).mkdir();trace['images'][a]=[]
        for j,im in enumerate(ims):
            buf=encode(im)
            trace['images'][a].append(hashlib.sha256(buf).hexdigest())
            (folder/a/f'{j:03}.jpg').write_bytes(buf)
    for t in trace['anchors']:t.update(seconds=round(t['frame']/trace['fps'],4))
    (folder/'timeline.json').write_text(json.dumps(trace,indent=2))
    print('Saved',len(pack['local']),'views per condition.',folder)
    if args.reference_a:
        from ordering import locate
        from grounded import position_prompt
        refs=[path.read_bytes() for path in (args.reference_a,args.reference_b)]
        seq=[f.read_bytes() for f in sorted((folder/'local').glob('*.jpg'))]
        result,a,b=locate(refs+seq)
        matched=dict(first=result,position_a=a,position_b=b,seconds_a=trace['anchors'][a-1]['seconds'],
                     seconds_b=trace['anchors'][b-1]['seconds'],reference_hashes=[hashlib.sha256(buf).hexdigest() for buf in refs])
        (folder/'matches.json').write_text(json.dumps(matched,indent=2))
        print('Closest samples',matched)
        if args.api:
            from api import execute
            row=dict(id='example',variant='user',arm='positions',hashes=[],prompt=position_prompt(a,b))
            execute(args.api,folder,custom=(folder/'replies.jsonl',[(row,[])]))
        return
    if not args.api:return
    from api import execute
    todo=[]
    for a in (['raw','local','maxima'] if args.arm=='compare' else [args.arm]):
        bs=[f.read_bytes() for f in sorted((folder/a).glob('*.jpg'))]
        request=dict(id='example',variant='user',arm=a,hashes=trace['images'][a],
            prompt='These video samples are presented in sequence. Give a concise answer using only the visible evidence. If evidence is insufficient, say so.\n'+args.question)
        todo.append((request,bs))
    execute(args.api,folder,custom=(folder/'replies.jsonl',todo))
    for row in (folder/'replies.jsonl').read_text().splitlines():
        x=json.loads(row);print(x['arm'],x['output'])
if __name__=='__main__':main()
