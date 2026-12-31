"""Bounded contrastive tool-loop refinement. No grader or answer key in this module."""
import argparse,sys
from agent import *
from sampling import Coach,inspect_video,sample
def measure(d):
    case=json.loads((d/'case.json').read_text('utf8'))
    events=records(d/'agent.jsonl')
    ok=[x for x in events if x['response'].get('call')]
    names=[x['action']['tool'] for x in ok]
    ids={n['response']['call'] for n in ok}
    frames=set()
    for x in ok:
        r=x['response']['result']
        seq=r.get('frames',[])
        if x['action']['tool']=='sample':
            p=12*r['page'];seq=seq[p:p+12]
        frames.update(seq)
    stop=events[-1]['response'].get('final',{}) if events else {}
    cited=set(stop.get('evidence',[]))
    bad=sum('error' in x['response'] for x in events)
    unique=len(set(compact(x['action']) for x in ok))
    duplicate=len(ok)-unique
    coverage=len({min(5,(i*6)//case['video']['frames']) for i in frames})
    grounded=bool(cited and cited<=ids and stop)
    cvused=bool({'flow','cv','match','diff'}&set(names))
    retrieval='remember' in names and 'recall' in names
    losses=sum(x['response']['result'].get('lost_at') is not None for x in ok)
    corrected=any(x['action']['tool']=='edit' for x in ok)
    score=round(coverage/6+int(grounded)+.35*cvused+.35*retrieval-.25*bad-.2*duplicate-.1*int(losses>0 and not corrected),3)
    return dict(session=d.name,score=score,covered_sixths=coverage,valid_citations=grounded,used_cv=cvused,retrieved=retrieval,edits=corrected,losses=losses,errors=bad,repeated=duplicate,decisions=len(events))
def refine(film,question,model,steps,session,folder):
    coach=Coach(folder/'coach');prior=coach.current();skills=prior['skills']
    evidence=[]
    def probe(suffix,guide):
        name=session+'-'+suffix
        run(film,question,model,steps,folder,name,guide)
        s=measure(folder/film.hash/name);s['skills']=guide
        evidence.append(s);return s
    b=probe('base',skills)
    edits=([] if 'overview_adaptive' in skills else ['overview'])+([] if b['used_cv'] and b['retrieved'] else ['regions'])
    p=probe('probe',sorted(set(skills+edits)))
    inherit=p if p['score']>=b['score'] else b
    further='recovery' if b['losses'] or p['losses'] else 'diversify'
    c=probe('compose',sorted(set(inherit['skills']+[further])))
    winner=max([b,p,c],key=lambda s:s['score'])
    adopt=winner['score']>=b['score']+.2 and winner['valid_citations'] and winner['errors']<=b['errors']
    state=coach.commit(prior,dict(prior=prior['prior'],skills=winner['skills'] if adopt else skills,reason='tool probe',source=film.hash,retained=bool(adopt),evidence=evidence))
    coach.close()
    print(json.dumps(state,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('command',choices=['refine','calibrate','history','rollback'])
    a.add_argument('input',nargs='?');a.add_argument('--question');a.add_argument('--model',default='astra')
    a.add_argument('--steps',type=int,default=9);a.add_argument('--session',default='probe-'+uuid.uuid4().hex[:8])
    args=a.parse_args();folder=ROOT/'sessions'
    if args.command=='refine':
        check(args.question,'Use --question')
        refine(Film(args.input),args.question,args.model,args.steps,args.session,folder)
    else:
        c=Coach(folder/'coach')
        if args.command=='history':print(json.dumps(c.history(),indent=2))
        if args.command=='rollback':print(c.rollback(int(args.input)))
        if args.command=='calibrate':
            f=Film(args.input)
            print(sample(f,folder/'scan',c,dict(mode='evolve',budget=12),learn=True))
        c.close()


