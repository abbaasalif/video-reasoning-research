"""Rebuild the result tables from signed-off inputs, responses and labels."""
from metrics import *
def load(p):return records(Path(p+'.jsonl'))
def ix(x):return x['id'],x['arm']
def key(rows):return {ix(x):x for x in rows}
tasks={x['id']:x for x in load('tasks')}
truth={x['id']:x for x in load('labels')}
tracks={x['group']:x for x in load('tracks')}
req=key(load('requests')+load('native'))
assert len(req)==456 and len(truth)==104 and set(tasks)==set(truth)
for i,t in tasks.items():
    if i.endswith('-before'):
        j=i.replace('-before','-after')
        assert t['question'].replace('BEFORE','AFTER')==tasks[j]['question'] and t['options']==tasks[j]['options']
        assert truth[i]['target']!=truth[j]['target']
        for a in ('actor','tracked','global32','native'):assert req[i,a]['hashes']==req[j,a]['hashes']
    assert len({r['hashes'][0] for (q,a),r in req.items() if i==q and a!='native'})==1
    assert len({r['prompt'] for (q,a),r in req.items() if i==q and a!='native'})==1
def dec(tag,r,extended):
    i,a=ix(r);y=truth[i]
    p=parse(r['output'])
    if p=='?' and r['stop']=='end_turn':
        last=r['output'].strip().replace('**','').splitlines()
        if last and last[-1].strip() in tasks[i]['options'].splitlines():p=last[-1].strip()[0]
    if p not in r['valid']:p='?'
    result='hit' if p==y['target'] else 'invalid' if p=='?' else 'abstain' if p==r['valid'][-1] else 'miss'
    return dict(model=tag,arm=a,**y,group=tasks[i]['group'],pred=p,result=result,hit=int(result=='hit'),stop=r['stop'],extended=int(extended),zoomed=tracks[tasks[i]['group']]['zoomed'],changed_pixels=int(req[i,'actor']['hashes']!=req[i,'tracked']['hashes']))
def subsets(rows):
    return dict(all=rows,original=[x for x in rows if x['origin']=='original'],balanced=[x for x in rows if x['suite']=='balanced'],pairs=[x for x in rows if x['origin']=='authored'],
      **{o+'_'+d:[x for x in rows if x['origin']==o and x['relation']==d] for o in ['authored','original'] for d in ['before','after']},
      **{o+'_'+d:[x for x in rows if x['origin']==o and x['source']==d] for o in ['authored','original'] for d in ['Video-MME','NExT-QA']},
      zoom=[x for x in rows if x['changed_pixels']],same=[x for x in rows if not x['changed_pixels']])
def score(partial):
    rows=[];first=[];costs=[];tags=[]
    for tag in MODELS:
        logs=load('runs/'+tag);extra=load('extensions/'+tag);ext=key(extra)
        if partial and len(logs)<(104 if tag=='native' else 352):continue
        want={k for k in req if (k[1]=='native')==(tag=='native')}
        assert len(logs)==len(want) and set(key(logs))==want and len(ext)==len(extra) and set(ext)<=want,tag
        for r in logs+extra:assert all(r[k]==v for k,v in req[ix(r)].items())
        for r in logs:
            initial=dec(tag,r,False);first.append(initial)
            if ix(r) in ext:assert r['stop'] in ('incomplete','MAX_TOKENS','max_tokens') and initial['result']=='invalid'
            rows.append(dec(tag,ext.get(ix(r),r),ix(r) in ext))
        tags.append(tag)
        for kind,arr in [('answers',logs),('extensions',extra),('pilot',load('pilot/'+tag)),('wide_retry',load('repeat/'+tag))]:
            if arr:costs.append(dict(model=tag,version=arr[0]['model'],stage=kind,**cost(tag,arr)))
    for stage in ['find','verify','seed']:
        a=load('locator/'+stage)
        assert len(a)==72 and {r['id'] for r in a}==set(tracks)
        costs.append(dict(model='gpt',version=a[0]['model'],stage=stage,**cost('gpt',a)))
    csvout('usage',costs);csvout('decisions',rows);csvout('initial',first)
    print(tags,round(sum(r['estimated_usd'] or 0 for r in costs),3))
    agg=[];pairs=[];deltas=[];prior=[]
    for tag in tags+['pool']:
        match=lambda x:(x['model']==tag or tag=='pool' and x['model']!='native')
        group=list(filter(match,rows))
        for name,arr in subsets(group).items():
            for a in ['global32','phrase','actor','tracked','native']:
                sub=[x for x in arr if x['arm']==a]
                if not sub or (a=='phrase' and name in ('all','balanced','zoom','same')):continue
                agg.append(dict(model=tag,subset=name,arm=a,**summarize(sub)))
                if name=='pairs':
                    by={(x['model'],x['key'],x['relation']):x for x in sub}
                    for x in sub:
                        if x['relation']!='before':continue
                        y=by[x['model'],x['key'],'after']
                        pairs.append(dict(model=tag,checkpoint=x['model'],arm=a,key=x['key'],before=x['pred'],after=y['pred'],both=x['hit']*y['hit'],same=int(x['pred']==y['pred']!='?'),reversed=int(x['pred']==y['target'] and y['pred']==x['target']),invalid=int('?' in (x['pred'],y['pred']))))
            if tag=='native':
                arr=[dict(x,model='qwen4') for x in arr]+[x for x in subsets([x for x in rows if x['model']=='qwen4'])[name]]
                tests=[(a,'native') for a in ['global32','actor','tracked']]
            else:tests=[('global32','actor'),('global32','tracked'),('actor','tracked')]+([('phrase','actor'),('phrase','tracked')] if name.startswith('original') else [])
            for a,b in tests:
                if any(x['arm']==a for x in arr) and any(x['arm']==b for x in arr):deltas.append(contrast(arr,a,b,name,tag))
        if tag!='pool':
            for a in set(x['arm'] for x in group):
                prior.append(dict(model=tag,arm=a,**summarize([x for x in first if match(x) and x['arm']==a])))
    csvout('scores',agg);csvout('first_pass',sorted(prior,key=lambda x:(x['model'],x['arm'])));csvout('pairs',pairs);csvout('effects',deltas)
    tr=[]
    for t in tracks.values():
        r={k:t[k] for k in ['group','key','status','center','candidate','zoomed']}
        for target,v in t['tracks'].items():
            r[target+'_coverage']=sum(bool(b['box']) and b['index'] in t['indices'] for b in v)
            r[target+'_exit']=' '.join(b['state'] for b in v if not b['box'])
        tr.append(r)
    csvout('coverage',tr)
    for tag in tags+['pool']:
        print(tag,[(x['subset'],x['arm'],x['correct'],x['invalid']) for x in agg if x['model']==tag and x['subset'] in ['original','pairs']])
if __name__=='__main__':score('--partial' in sys.argv)


