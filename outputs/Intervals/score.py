"""Join frozen predictions with answer keys and calculate paired effects by clip."""
from metrics import *
from functools import lru_cache
names=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',gemini='Gemini 3.5 Flash-Lite',neon='Gemini 4 Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B')
def data(n):return records(Path(n+'.jsonl'))
def index(n):return {v['id']:v for v in data(n)}
def read(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
def split(rows,field):
    g=defaultdict(list)
    for x in rows:g[x[field]].append(x)
    return g
def pair(s):
    lines=s.strip().upper().replace('*','').replace(chr(96),'').splitlines()
    m=re.fullmatch(r'(?:THE )?(?:(?:FINAL )?ANSWER(?: IS)?\s*[:=]?\s*)?[\[(]?([RGBY?])[, /\-→]*([RGBY?])[\]).! ]*',lines[-1].strip()) if lines else None
    return ''.join(m.groups()) if m else '--'
def hits(z,k):return sum(r[k]==r['target'] for r in z)
@lru_cache(None)
def picks(n):return np.random.default_rng(557).integers(0,n,(5000,n))
def compare(z,a,b):
    g=list(split(z,'key').values())
    idx=picks(len(g))
    changes=np.array([hits(u,a)-hits(u,b) for u in g])
    sizes=np.array(list(map(len,g)))
    lo,hi=np.percentile(100*changes[idx].sum(1)/sizes[idx].sum(1),[2.5,97.5]).round(2)
    return dict(arm=a,base=b,n=len(z),correct=hits(z,a),baseline=hits(z,b),wins=sum(x[a]==x['target']!=x[b] for x in z),losses=sum(x[b]==x['target']!=x[a] for x in z),change=round(100*(hits(z,a)-hits(z,b))/len(z),2),low=lo,high=hi)
def units(z,arms):
    rows=[]
    for tag,rs in split(z,'tag').items():
        for k,ab in split(rs,'key').items():
            assert len(ab)==2
            rows.append(dict(tag=tag,key=k,target=1,**{a:int(hits(ab,a)==2) for a in arms}))
    return rows
def output(rows,fname,subsets,arms,contrasts):
    table=[];effect=[]
    for tag,v in [*split(rows,'tag').items(),('all',rows)]:
        for subset in subsets:
            if subset=='both':z=units([x for x in v if x.get('origin','authored')=='authored'],arms)
            elif subset=='all':z=v
            else:z=[x for x in v if subset in [x.get('relation'),x.get('source'),x.get('origin'),x.get('type'),x.get('origin','')+' '+x.get('source',''),x.get('origin','')+' '+x.get('relation','')]]
            if not z:continue
            table.append(dict(tag=tag,subset=subset,n=len(z),**{a:hits(z,a) for a in arms}))
            for a,b in contrasts:
                if tag=='all' or subset in ('all','original','authored','both'):
                    effect.append(dict(tag=tag,subset=subset,**compare(z,a,b)))
    csvout(fname,table);csvout(fname+'_effects',effect)
def usage(tag,rows):
    out=[]
    for arm,z in split(rows,'arm').items():
        first=z[0]
        out.append(dict(tag=tag,arm=arm,model=first['model'],device=first.get('device','API'),quant=first.get('quant',''),revision=first.get('revision',''),requests=len(z),inputs=sum(x.get('usage',x).get('input_tokens',0) for x in z),outputs=sum(x.get('usage',x).get('output_tokens',0) for x in z),stops=json.dumps(Counter(x['stop'] for x in z)),start=min(x['utc'] for x in z),end=max(x['utc'] for x in z)))
    return out
def main():
    jobs={(r['id'],r['arm']):r for r in data('requests')}
    sel=index('selection');tasks=index('tasks');gp=index('gap_predictions');mp=index('motion_predictions')
    runs={};status=[];times=[]
    for tag in names:
        rows=data('runs/'+tag);e=data('events/'+tag)
        status.append(dict(tag=tag,name=names[tag],completed=len(rows),expected=len(jobs),error=e[-1]['reason'] if e and not rows else ''))
        if len(rows)!=len(jobs):continue
        assert len(rows)==len(set((x['id'],x['arm']) for x in rows))==592
        out={}
        for x in rows:
            i=x['id'],x['arm']
            assert all(x[k]==v for k,v in jobs[i].items())
            out[i]=pair(x['output']) if x['arm']=='verify' else parse(x['output'])
        runs[tag]=out
        times.extend(usage(tag,rows))
        if tag in ['claude','sonnet']:
            times.extend(usage(tag,data('annotations/'+tag)+data('annotations/box_'+tag)))
    csvout('coverage',status);csvout('usage',times)
    real=[];gap=[];motion=[];fail=[];gstat=[]
    for tag,o in runs.items():
        for t in data('labels'):
            u=t['id'];q=sel[u];assert q['relation']==t['relation']
            valid='ABCDE'[:len(tasks[u]['options'].splitlines())-1]
            z={k:o[u,k] for k in ('direct','focus','extent','persist')}
            for k in ['focus','extent','persist']:
                z['retry_'+k]=z['direct'] if z['direct'] in valid else z[k]
            real.append(dict(tag=tag,**t,**z,changed=int(q['changed']),type='marked' if q['changed'] else 'unmarked',eligible=int(z['direct'] not in valid)))
        for t in data('gap_keys'):
            u=t['id'];x=gp[u]
            z=dict(direct=o[u,'gap'],assisted=o[u,'assisted'])
            z.update(guarded='E' if x['hidden'] else z['assisted'],program=x['match'])
            gap.append(dict(tag=tag,id=u,key=t['key'],target=t['target'],source=t['source'],relation=t['relation'],type='unknown' if t['target']=='E' else 'visible',**z))
        for t in data('synthetic_keys'):
            u=t['id'];tier=u.split('_')[0]
            motion.append(dict(tag=tag,id=u,key=tier+str(t['scene']),tier=tier,target=t['target'],program=mp[u]['answer'],verify=o[u,'verify']))
    assert runs
    csvout('decisions',real);csvout('gap_decisions',gap);csvout('motion_decisions',motion)
    cols='direct focus extent persist retry_focus retry_extent retry_persist'.split()
    output(real,'real_scores',['all','original','authored','both','NExT-QA','Video-MME','before','after','original before','original after','original NExT-QA','original Video-MME','authored NExT-QA','authored Video-MME','marked','unmarked'],cols,[('focus','direct'),('extent','focus'),('persist','extent'),('persist','direct'),('persist','focus'),('retry_persist','direct'),('retry_persist','retry_focus')])
    output(gap,'gap_scores',['all','unknown','visible','both','NExT-QA','Video-MME','before','after'],['direct','assisted','guarded','program'],[('assisted','direct'),('guarded','direct')])
    for tag,z in [*split(real,'tag').items(),('all',real)]:
        for k in ['direct','focus','extent','persist']:
            fail.append(dict(tag=tag,arm=k,initial_nonanswer=sum(x['eligible'] for x in z),rescued=sum(x['eligible'] and x[k]==x['target'] for x in z),wrong_to_right=sum(not x['eligible'] and x[k]==x['target']!=x['direct'] for x in z),right_to_miss=sum(x[k]!=x['target']==x['direct'] for x in z),invalid=sum(x[k]=='?' for x in z)))
    for tag,z in [*split(gap,'tag').items(),('all',gap)]:
        for a in ['direct','assisted','guarded']:
            gstat.append(dict(tag=tag,arm=a,n=len(z),false_abstain=sum(x[a]=='E'!=x['target'] for x in z),unsupported_guess=sum(x[a] in 'ABCD' and x['target']=='E' for x in z),invalid=sum(x[a] not in 'ABCDE' for x in z),both=hits(units(z,[a]),a)))
    csvout('changes',fail);csvout('abstention',gstat)
    sy=[]
    for tag,z in split(motion,'tag').items():
        for tier,zz in split(z,'tier').items():
            sy.append(dict(tag=tag,tier=tier,n=len(zz),program=hits(zz,'program'),verify=hits(zz,'verify'),invalid=sum(x['verify']=='--' for x in zz),both=hits(units(zz,['verify']),'verify')))
    csvout('motion_scores',sy)
    print('Models',list(runs),len(real),'real',len(gap),'visibility',len(motion),'motion')
if __name__=='__main__':main()
