"""Read immutable first responses, validate causal replay, score and estimate paired effects."""
from stage import *
import numpy as np,csv,collections
titles=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
planned=tags[:]
tags=[t for t in planned if len(records(Path('runs',t+'.jsonl')))==640]
titles={t:titles[t]for t in tags}
def write(name,rows):
    with Path(name+'.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def csvrows(name):
    with Path(name+'.csv').open('r',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def verify_run():
    for path,h in load('inference.json')['files'].items():assert digest(path)==h,path
    data=load('requests.json')
    assert data['questions']==load('questions.json') and len(data['bank'])==32
    check(data)
    for t in tags:
        log=records(Path('runs',t+'.jsonl'))
        rows={(r['id'],r['arm']):r for r in log}
        assert len(log)==len(rows)==640,t
        for phase in [1,2,3]:
            for expected in generate(data,rows,phase):
                r=rows[expected['id'],expected['arm']]
                assert all(r[k]==v for k,v in expected.items()),(t,expected['id'],expected['arm'])
                assert isinstance(r['output'],str)
                assert r['utc']>=load_time
        for k in data['questions']:
            assert rows[k,'swap']['hashes']==rows[partner(k),'active']['hashes']
def compute():
    from panel_audit import audit_coverage
    audit_coverage()
    assert set(planned)-set(tags)<=set(['gemini','neon']), 'Other readers incomplete'
    verify_run()
    labels=load('labels.json');keys=load('keys.json');questions=load('questions.json')
    states={v:load('records/'+v+'.json')for v in labels}
    index={};sources=[]
    for v,meta in labels.items():
        state=states[v]
        sources.append(dict(clip=v,source=meta['source'],frames=state['n'],duration=round(state['n']/state['fps'],3),timing=state['timing'],sha256=state['sha'],credit='Perception Test, Google DeepMind',license='https://creativecommons.org/licenses/by/4.0/',url='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip',changes='Original MP4 renamed, sampled, resized, time-labelled and optionally cropped for sheets'))
        index[v]={c:{k:w[k]for k in ['hash','frames','times','track','hits','rects']} for c,w in state['sheets'].items()}
    write('sources',sources)
    allrows=[];output={};calls=[];diagnostics=[];models=[]
    for t in tags:
        log=records(Path('runs',t+'.jsonl'))
        rows={(r['id'],r['arm']):r for r in log}
        for r in log:
            calls.append(dict(model=t,id=r['id'],arm=r['arm'],phase=r['phase'],attempted=r['output'][:90].replace('\n',' '),parsed=parse(r)or'',valid=int(bool(parse(r))),utc=r['utc'],seconds=r['seconds'],sheets=' '.join(r['hashes'])))
        models.append(dict(tag=t,name=titles[t],versions=' | '.join(sorted({r['model']for r in log})),calls=len(log),bad_plans=sum(not parse(r)for r in log if r['phase']<3),bad_final=sum(not parse(r)for r in log if r['phase']==3)))
        output[t]={}
        for k,q in questions.items():
            v=q['clip'];truth=keys[k]['answer']
            assert truth=='ABC'[keys[k]['original']['answer_id']] and keys[k]['source']==labels[v]['source']
            outcome={};output[t][k]=outcome
            for a in arms:
                p,b=(partner(k),'active') if a=='swap' else (k,a)
                rp=rows[p,'plan'];ri=rows[p,'inspect_'+b];ra=rows[k,a]
                codes=route(rows,k,a);sheets=[index[v][c]for c in codes]
                frames=sum([s['frames']for s in sheets],[]);seconds=sum([s['times']for s in sheets],[])
                assert len(set(frames))==16 and [s['hash']for s in sheets]==ra['hashes']
                assert ri['hashes']==ra['hashes'][:2]
                answer=parse(ra)or'?';correct=int(answer==truth)
                info=dict(codes=codes,answer=answer,ok=correct,first=parse(rp)or'?',second=parse(ri)or'?',donor=p)
                outcome[a]=info
                allrows.append(dict(model=t,id=k,clip=v,arm=a,source=labels[v]['source'],question_id=keys[k]['original']['id'],stem=q['stem'],options=json.dumps(keys[k]['original']['options']),gold=truth,prediction=answer,correct=correct,planner=p,first=info['first'],second=info['second'],action1=codes[1][-1],action2=codes[2][-1],tracked_tiles=sheets[-1]['hits'],frames=' '.join(map(str,frames)),seconds=' '.join(map(str,seconds)),codes=' '.join(codes),hashes=' '.join(ra['hashes'])))
            act=outcome['active'];other=outcome['swap'];uniform=outcome['uniform']
            distinct=rows[k,'active']['hashes']!=rows[k,'swap']['hashes']
            extras=lambda z:set(i for code in z['codes'][1:]for i in index[v][code]['frames'])
            diagnostics.append(dict(model=t,id=k,clip=v,first_diff=int(act['codes'][1]!=other['codes'][1]),media_diff=int(distinct),shared_extras=len(extras(act)&extras(other)),response_diff=int(act['answer']!=other['answer']),regional=int(act['second']in'IJKL'),followed_tiles=index[v][act['codes'][-1]]['hits'],switch=int(act['codes'][1][-1]!=act['codes'][2][-1]),**{a:outcome[a]['ok'] for a in arms},persistent=int(not any(r['ok'] for r in outcome.values()))))
    write('models',models);write('decisions',calls);write('trials',allrows);write('diagnostics',diagnostics)
    scores=np.array([[[output[t][k][a]['ok']for a in arms]for k in questions]for t in tags])
    assert scores.shape==(len(tags),64,5)
    bootstrap=np.random.default_rng(701).integers(0,32,size=(20000,32))
    def contrast(x):
        byclip=x.reshape(len(x),32,2).mean((0,2))*100
        low,high=np.percentile(byclip[bootstrap].mean(1),[2.5,97.5])
        return dict(delta=round(100*x.mean(),3),low=round(low,3),high=round(high,3),wins=int((x>0).sum()),losses=int((x<0).sum()))
    summaries=[];contrasts=[];details=[]
    for title,subset in [('All' if len(tags)==12 else 'Complete only',tags),('Hosted',[t for t in tags if t in planned[:6]]),('Open weights',planned[6:])]+[(titles[t],[t])for t in tags]:
        x=scores[[tags.index(t)for t in subset]]
        s=dict(group=title,total=x.shape[0]*64,**dict(zip(arms,x.sum((0,1)).tolist())))
        summaries.append(s)
        for i in [0,1,2,4]:
            contrasts.append(dict(group=title,reference=arms[i],n=s['total'],**contrast(x[:,:,3]-x[:,:,i])))
        ds=[d for d in diagnostics if d['model']in subset]
        count=lambda col:sum(r[col]for r in ds)
        details.append(dict(group=title,N=len(ds),first_different=count('first_diff')//2,pairs_changed=count('media_diff')//2,mean_shared=round(count('shared_extras')/len(ds),2),regional=count('regional'),tracked=count('followed_tiles'),switch=count('switch'),all_wrong=count('persistent'),repeat_n=len(ds)-count('media_diff'),repeat_disagree=sum(r['response_diff']for r in ds if not r['media_diff']),changed_active=sum(r['active'] for r in ds if r['media_diff']),changed_partner=sum(r['swap'] for r in ds if r['media_diff'])))
    write('accuracy',summaries);write('contrasts',contrasts);write('routing',details)
    items=[]
    for k,q in questions.items():
        mat=np.array([[output[t][k][a]['ok']for a in arms]for t in tags])
        items.append(dict(id=k,clip=q['clip'],question=q['stem'],gold=keys[k]['answer'],**dict(zip(arms,mat.sum(0).tolist())),wins=int((mat[:,3]>mat[:,0]).sum()),losses=int((mat[:,3]<mat[:,0]).sum()),always_wrong=int((mat.sum(1)==0).sum()),active_votes=' '.join(output[t][k]['active']['answer']for t in tags)))
    write('items',items)
    viewer=dict(questions=questions,keys={k:keys[k]['answer']for k in questions},index=index,models=titles,names=dict(zip(arms,names)),out=output,summary=summaries,contrasts=contrasts,items=items)
    Path('data.js').write_text('const STUDY='+json.dumps(viewer,separators=(',',':'))+';\n')
    print(summaries[:3]);print(contrasts[:4]);print(details[:3])
load_time=load('inference.json')['utc']if Path('inference.json').exists()else''
if __name__=='__main__':compute()
