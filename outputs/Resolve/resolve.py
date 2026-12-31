"""Reusable two-turn reader for one arbitrary question. Never reads benchmark labels."""
from pathlib import Path
import os,sys,json,shutil,hashlib
from contextlib import contextmanager
from policy import parse,request,route
@contextmanager
def location(folder):
    cwd=Path.cwd()
    try:
        os.chdir(folder);yield
    finally:os.chdir(cwd)
def prepare(video,folder):
    """Build a fresh, isolated visual menu for a recording with at least 148 frames."""
    from memory import Encoder,encode,torch,np
    from bank import build
    video=Path(video).resolve();folder=Path(folder).resolve()
    folder.mkdir(parents=True,exist_ok=False)
    for name in ['cache','records','videos']: (folder/name).mkdir()
    shutil.copyfile(video,folder/'videos'/'clip.mp4')
    torch.set_num_threads(4)
    state,tokens=encode(video,Encoder(True))
    scratch=folder/'clip.npz'
    np.savez(scratch,meta=json.dumps(state),tokens=tokens)
    shutil.copyfile('selector.npz',folder/'selector.npz')
    shutil.copyfile('gain.npz',folder/'gain.npz')
    with location(folder):build(scratch)
    return folder
def packets(folder,stem,options=None,mode='active',clip='clip'):
    """Generator for a custom VLM. send(text) after each planning request."""
    assert mode in ('coverage','active','blind','uniform')
    assert not options or len(options)==3
    folder=Path(folder);s=json.loads((folder/'records'/(clip+'.json')).read_bytes())['sheets']
    question=stem if not options else stem+'\n'+'\n'.join(f'({k}) {v}'for k,v in zip('ABC',options))
    data=dict(bank={clip:{k:r['hash']for k,r in s.items()}},questions={'user':dict(clip=clip,stem=stem,question=question)})
    history={}
    for phase,a in enumerate(['plan','inspect_'+mode,mode],1):
        if mode in ['uniform','blind'] and phase<3:continue
        codes=['base']if phase==1 else route(history,'user',mode,phase-1)
        row=request(data,'user',a,phase,codes)
        if phase==3 and not options:
            row['prompt']=row['prompt'].rsplit('\n',1)[0]+'\nUse the images to answer. Mention uncertainty if the evidence is incomplete.'
            row['allowed']=row['valid']=''
        paths=[folder/'cache'/(h+'.jpg')for h in row['hashes']]
        for path in paths:assert hashlib.sha256(path.read_bytes()).hexdigest()==path.stem
        output=yield dict(prompt=row['prompt'],images=paths,allowed=row['allowed'],codes=codes,metadata=[s[c]for c in codes])
        if phase<3:history['user',a]=dict(**row,output=output or '')
def ask(folder,stem,reader,options=None,mode='active',clip='clip'):
    """reader(prompt, chronological_sheet_paths, allowed_letters) returns a text response."""
    flow=packets(folder,stem,options,mode,clip);out=[]
    step=next(flow)
    while True:
        reply=reader(step['prompt'],step['images'],step['allowed'])
        out.append(dict(codes=step['codes'],frames=[i for sheet in step['metadata']for i in sheet['frames']],prompt=step['prompt'],response=reply))
        if len(step["codes"])==3:break
        step=flow.send(reply)
    return out
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('folder');ap.add_argument('question');ap.add_argument('--video')
    ap.add_argument('--clip',default='clip');ap.add_argument('--choices',nargs=3)
    args=ap.parse_args()
    if args.video:prepare(args.video,args.folder)
    def terminal(prompt,paths,alphabet):
        print('\n',*paths,sep='\n');print(prompt)
        return input('Response > ')
    print(json.dumps(ask(args.folder,args.question,terminal,args.choices,clip=args.clip),indent=1))
