"""Prepare a video locally. Add --retrieve to locate an event and --api to answer."""
import argparse
from metrics import parse
from routing import route
from build import *
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--reference',help='Event to locate without the answer choices')
    ap.add_argument('--direction',choices=['before','after'],default='after')
    ap.add_argument('--retrieve',action='store_true',help='Send sampled boards and the reference to GPT')
    ap.add_argument('--question')
    ap.add_argument('--api',choices=['gpt','gemini','claude'])
    ap.add_argument('--guide',action='store_true')
    ap.add_argument('--wide-first',nargs='+',metavar='CHOICE',help='Four or five ordered options. Automatically adds cannot answer. Requires --retrieve, --question and --api.')
    args=ap.parse_args()
    if args.wide_first and (len(args.wide_first) not in (4,5) or not args.api or not args.retrieve or args.guide):ap.error('Wide-first mode needs four or five choices and --api --retrieve without --guide')
    if args.retrieve and not args.reference:ap.error('Retrieval requires --reference')
    if args.api and not args.question:ap.error('Answering requires --question')
    if args.guide and not args.retrieve:ap.error('--guide requires --retrieve')
    root=args.out;root.mkdir(parents=True,exist_ok=False)
    trace=decode(args.video,root)
    put(root/'trace.jsonl',[trace])
    a=np.load(root/'frames.npy')
    ids=UNIFORM;hint=''
    if args.wide_first:
        opts=args.wide_first+['cannot answer']
        letters='ABCDEF'[:len(opts)]
        item=dict(id='clip',key='N' if len(opts)==6 else 'M',question=args.question,options=chr(10).join(w+'. '+o for w,o in zip(letters,opts)))
        def ask(mode,ix):
            bs=[board(a,ix[j:j+16],j+1) for j in (0,16)]
            log=root/(mode+'.jsonl')
            execute(args.api,log,[(answer(item,mode,[save(root/'windows',b) for b in bs]),bs)])
            return parse(records(log)[0]['output'])
        first=ask('uniform',UNIFORM)
        if first!=letters[-1]:
            put(root/'decision.jsonl',[dict(stage='uniform',prediction=first,valid=letters)])
            print(first)
            return
    if args.retrieve:
        t=dict(id='clip',key='clip',phrase=args.reference,direction=args.direction)
        prev=None;found={}
        for phase in ['find','verify']:
            if boundary(args.reference) is not None:break
            path=root/(phase+'.jsonl')
            job=request(t,a,phase,root/'search',prev)
            execute('gpt',path,[job],schema=schema(64 if phase=='find' else 16))
            prev=records(path)[0];found[phase]=prev
        entry=select_window(t,trace,found.get('find'),found.get('verify'))
        put(root/'selection.jsonl',[entry])
        ids=entry['indices']['adaptive']
        if args.guide:hint=entry['hint']
        print('Reference estimate',entry['refined_sec'],'seconds',entry['status'])
    bs=[]
    for j in (0,16):
        bs.append(board(a,ids[j:j+16],j+1))
        (root/f'sheet{j//16+1}.jpg').write_bytes(bs[-1])
    put(root/'views.jsonl',[dict(view=n,index=i,seconds=trace['slots'][i]['seconds']) for n,i in enumerate(ids,1)])
    if args.wide_first:
        pred=route(first,ask('adaptive',ids),letters[-1])
        put(root/'decision.jsonl',[dict(stage='adaptive',prediction=pred,valid=letters)])
        print(pred)
        return
    if args.api:
        msg='Views 01 to 32 run in reading order across two sheets. Answer briefly based on visible evidence. State any uncertainty. '+hint+'\n'+args.question
        r=dict(id='clip',key='clip',arm='answer',hashes=[sha(x) for x in bs],prompt=msg)
        path=root/'response.jsonl'
        execute(args.api,path,[(r,bs)])
        print(records(path)[0]['output'])
if __name__=='__main__':main()
