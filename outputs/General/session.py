"""Portable single-video interface over the frozen primitives. No benchmark inputs required."""
from __future__ import annotations
import argparse,os,contextlib,shutil,tempfile
from policy import *
from prepare import derive
HERE=Path(__file__).resolve().parent
@contextlib.contextmanager
def inside(root):
    home=Path.cwd()
    try:
        root.mkdir(parents=True,exist_ok=True)
        os.chdir(root)
        for d in ('cache','bank','maps','scans','derived','runs','events'):Path(d).mkdir(exist_ok=True)
        yield
    finally:os.chdir(home)
def latest(root):return records(root/'timeline.jsonl')
def prepare_clip(video,question,folder):
    path=Path(video).resolve()
    if not path.is_file():raise FileNotFoundError(path)
    root=Path(folder).resolve()
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    k='x'+digest[:16];policy=json.loads((HERE/'development.json').read_text())['prior']
    with inside(root):
        casefile=Path('case.json')
        if casefile.is_file():
            saved=json.loads(casefile.read_text())
            if saved['sha']!=digest or saved['question']!=question:raise ValueError('Choose a new workspace for a new video or question.')
            return saved
        derive(k,path,policy)
        r=dict(**json.loads(Path('maps',k+'.json').read_text()),question=question)
        casefile.write_text(json.dumps(r));return r
def session(video,question,folder,agent,method='memory',practice='',free=False):
    """agent(job, images) returns a string. Images are JPEG bytes. Use one process per workspace."""
    assert method in arms
    root=Path(folder).resolve()
    r=prepare_clip(video,question,root)
    with inside(root):
        steps={'python':[1,4],'tools':[1,2,4],'memory':[1,2,3,4],'evolve':[1,2,3,4]}.get(method,[4])
        ix={}
        prior=latest(root)
        if len(prior)>len(steps):raise ValueError('Mismatched session')
        for i,step in enumerate(steps):
            acts=action(r,ix,method,min(step,3)if method=='tools'else step)if method in arms[5:]else []
            code=program.run(r,ix[r['k'],method,1]['output']) if method=='python' and step==4 else None
            job=inspect(r,method,step,practice if method=='evolve' else '',acts,code)
            if free and step==4:
                job.pop('allowed')
                job['prompt']=job['prompt'].rsplit('\n',1)[0]+'\nAnswer from the evidence. Cite the relevant source frames and state what remains uncertain.'
            files=read_media(job)
            if i<len(prior):
                old=prior[i]
                if any(old.get(k)!=v for k,v in job.items()) or ('allowed'in old)!=('allowed'in job):raise ValueError('Mismatched session settings')
                row=old
            else:
                reply=agent(job,files)
                row=dict(**job,output=str(reply),utc=utc())
                append(root/'timeline.jsonl',row)
            ix[r['k'],method,step]=row
        return row['output']
def hosted_agent(tag):
    if tag not in tags[:6]:raise ValueError('Unknown hosted model identifier')
    import hosted
    def call(job,images):
        path=Path('runs',tag+'.jsonl')
        hosted.execute(tag,path,[(job,images)],extended='retry' if tag=='neon' else True)
        return records(path)[-1]['output']
    return call
def main():
    p=argparse.ArgumentParser()
    p.add_argument('video');p.add_argument('question')
    p.add_argument('--workspace',required=True);p.add_argument('--method',choices=arms,default='memory')
    p.add_argument('--hosted',required=True,choices=tags[:6])
    p.add_argument('--open-answer',action='store_true')
    a=p.parse_args()
    practice=json.loads((HERE/'decisions'/(a.hosted+'.json')).read_text())['winner']['hint'] if a.method=='evolve' else ''
    print(session(a.video,a.question,a.workspace,hosted_agent(a.hosted),a.method,practice,a.open_answer))
if __name__=='__main__':main()
