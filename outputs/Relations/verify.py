"""Independent verification from source frame ranges, raw logits and frozen requests.
No imports from score, summaries, changes, execute or questions.
"""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,csv,json,math,itertools,sys,zipfile
import numpy as np
from references import load,table,sha,verify_inputs,refs
F=('start','length','count')
O=('min','max')
C=('forward','reverse','renamed','reverse_renamed')
V=C+('rows','letters','paraphrase','mentions')
Q=('tie','tie_reverse')
FORMS=('id','row','letter')
STAGES=(*FORMS,'given_id','given_row','given_letter','field','operator','input1','input2','recipe')
ALT=('visual_id','visual_row','visual_letter','text_id','text_row','text_letter','wrong_id')
KEYS=('id','mode','field','request')
def at(r,keys=KEYS):return tuple(r[k]for k in keys)
def safe(csvpath):
    with Path(csvpath).open(encoding='utf-8-sig',newline='')as f:yield from csv.DictReader(f)
def save(name,data):Path(name).write_bytes((json.dumps(data,indent=1,ensure_ascii=False)+'\n').encode())
def filehash(p):
    h=hashlib.sha256()
    with Path(p).open('rb')as f:
        for piece in iter(lambda:f.read(2**20),b''):h.update(piece)
    return h.hexdigest()
def run_row(mapping,values,target,pair,desired_field,desired_op,log,details):
    ids={v['id']:name for name,v in mapping.items()}
    correct_id='X'if target=='TIE'else mapping[target]['id']
    chosen=log['field'],log['operator'],(log['input1'],log['input2'])
    requested=(desired_field,desired_op,tuple(mapping[name]['id']for name in pair))
    def calc(field,op,args):
        if args[0]==args[1]:return 'INVALID'
        aa,bb=[values[ids[x]][field]for x in args]
        if aa==bb:return 'X'
        return args[0] if ((aa<bb and op=='min')or(aa>bb and op=='max'))else args[1]
    assert calc(*requested)==correct_id
    ok={}
    for name,choice in log.items():
        if name=='field':ok[name]=choice==desired_field
        elif name=='operator':ok[name]=choice==desired_op
        elif name in ('input1','input2'):ok[name]=choice==requested[2][int(name[-1])-1]
        else:
            kind=name.split('_')[-1]if name!='recipe'else'id'
            ok[name]=choice==('X'if target=='TIE'else mapping[target][kind])
    ok['ordered']=chosen[2]==requested[2];ok['args']=sorted(chosen[2])==sorted(requested[2])
    ok['exact']=ok['field']and ok['operator']and ok['args']
    if details is not None:
        assert (details['truth'],details['result'])==(correct_id,calc(*chosen))
        assert details['first']==requested[2][0]and details['second']==requested[2][1]
        assert [int(details[k]) for k in ['v1','v2']]==[values[x][desired_field] for x in pair]
        assert all(details['tok_'+k]==v for k,v in log.items())
        assert details['pattern']==''.join(str(int(ok[k]))for k in ('field','operator','args'))
    for rep in itertools.product([0,1],repeat=3):
        components=['field','operator','pair']
        name='reference' if all(rep)else'program'if not any(rep)else'fix_'+'_'.join(k for k,b in zip(components,rep)if b)
        args=[(chosen,requested)[b][ix]for ix,b in enumerate(rep)]
        ok[name]=calc(*args)==correct_id
    for prefix in ('','given_'):
        ans={next((title for title,m in mapping.items()if m[k]==log[prefix+k]),'TIE')for k in FORMS}
        ok[prefix+'agreement']=len(ans)==1
        ok['all_given'if prefix else'all_forms']=ans=={target}
    if 'wrong_id'in log:
        assert target in pair
        ok['follow_wrong']=log['wrong_id']==mapping[next(k for k in pair if k!=target)]['id']
    return {k:int(v)for k,v in ok.items()}
def verify_raw():
    original,checks=verify_inputs()
    run=load('runtime.json');receipt=load('receipt.json');lock=load('preflight.json')
    assert run['complete']and run['frozen'] and not run['training']and run['expected']==run['decisions']==94464
    assert run['revision']=='89644892e4d85e24eaac8bacfd4f463576704203' and len(run['vocab'])==28
    assert receipt['sha256']==filehash('predictions.jsonl') and len(receipt['source_sha256'])==144
    for p,h in {**lock['hashes'],**run['hashes']}.items():assert filehash(p)==h,p
    slots=iter(safe('choices.csv'))
    scores=[{at(r):r for r in safe(n)}for n in ('questions.csv','questions_alt.csv')]
    details={at(r):r for r in safe('programs.csv')}
    additions=iter(safe('binding_choices.csv'))
    assert len(details)==len(scores[0])==len(scores[1])==7488
    writer=hashlib.sha256()
    wrappers={r['images']:(r['prefix'],r['suffix'])for r in receipt['wrapper']}
    out=[{},{}];rawcount=total=ties=pixels=legal=right=0
    with Path('predictions.jsonl').open('r',encoding='utf8')as f:
        for seq,item in enumerate(load('inputs.json')):
            code=item['id'];assert code==f'R{seq+1:03d}'
            expected={(v,m,o,s)for v in V for m in F for o in O for s in STAGES+(ALT if v in C[:2]else())}
            expected.update((v,'count',o,s)for v in Q for o in O for s in STAGES)
            current={}
            for rank in range(656):
                row=json.loads(next(f))
                assert row.pop('id')==code and row.pop('sheet')==item['sheet']and row['slot']==rank
                current[rank]=row
            original_record=dict(id=code,sheet=item['sheet'],hashes=run['hashes'],decisions=list(current.values()))
            stream=(json.dumps(original_record,ensure_ascii=False,separators=(',',':'))+'\n').encode()
            assert sha(stream)==receipt['source_sha256'][seq],code
            for triple,part in itertools.groupby(current.values(),key=lambda v:tuple(v['key'][:3])):
                mode,m,o=triple;case=(code,*triple)
                book,pair,values,winner=refs(item,original[code],mode,m,o)
                view=[{},{}];marginals={}
                for raw in part:
                    v,metric,request,stage=raw['key']
                    expected.remove(tuple(raw['key']))
                    a=next(slots);assert at(a)==case and a['stage']==stage and int(a['slot'])==raw['slot']
                    prompt=raw['prompt'];n=0 if stage.startswith('text_')else 15
                    prefix,suffix=wrappers[n]
                    assert prompt.startswith(prefix)and prompt.endswith(suffix)and prompt.count('<|image_pad|>')==n
                    msg=prompt[len(prefix):-len(suffix)]
                    writer.update((json.dumps([code,raw['slot'],raw['key'],msg,raw['options']],ensure_ascii=False,separators=(',',':'))+'\n').encode())
                    named=[book[name]['id']for name in pair]
                    assert '\nCompare ID '+named[0]+' with ID '+named[1]+'. 'in msg
                    for title,mapping in book.items():
                        p=[mapping['row'],mapping['id'],mapping['letter']]
                        if not stage.startswith('visual_'):p.extend(str(values[title][f])for f in F)
                        assert (' | '.join(p+[title])) in msg.splitlines()
                    if stage=='recipe':assert f'calculation is {o} of {m} over IDs {named[0]} and {named[1]}.'in msg
                    if stage.startswith(('given_','wrong_')):
                        ref=winner
                        if stage=='wrong_id':ref=next(k for k in pair if k!=winner)
                        expected_name='"'+ref+'"'if ref!='TIE'else'TIE'
                        assert 'supplied selection is '+expected_name+'.'in msg
                    else:assert 'supplied selection' not in msg
                    if stage in ('field','operator','input1','input2'):
                        wanted=dict(field=m,operator=o,input1=named[0],input2=named[1])[stage]
                    else:
                        form=stage.split('_')[-1]if stage!='recipe'else'id'
                        wanted=book[winner][form]if winner!='TIE'else'X'
                    opts=raw['options'];logits=raw['logits']
                    if stage in ('input1','input2'):marginals[stage]=dict(zip(opts,logits,strict=True))
                    assert all(math.isfinite(x)for x in logits)and len(logits)==len(opts)==len(set(opts))
                    high=max(logits);which=[k for k,x in zip(opts,logits)if x==high]
                    view[0][stage]=which[0];view[1][stage]=which[-1]
                    assert raw['choice']==which[0]==a['chosen']and a['last_tie_choice']==which[-1]
                    assert a['target']==wanted and int(a['correct'])==int(wanted==which[0])
                    b=logits[opts.index(wanted)]-max(x for k,x in zip(opts,logits)if k!=wanted)
                    assert float(a['margin'])==b and int(a['tokens'])==raw['tokens']
                    assert raw['top_logit']>=high and math.isfinite(raw['top_logit'])
                    best=raw['top_id']
                    assert (best in [run['vocab'][x]for x in opts])==(raw['top_text']in opts)
                    assert (run['vocab'][wanted]==best)==bool(int(a['unrestricted_correct']))
                    if best in [run['vocab'][x]for x in opts]:
                        assert run['vocab'][raw['top_text']]==best and logits[opts.index(raw['top_text'])]==high
                        legal+=1
                    if best==run['vocab'][wanted]:right+=1
                    ties+=len(which)>1;rawcount+=1;pixels+=n==15
                for j,tokens in enumerate(view):
                    ok=run_row(book,values,winner,pair,m,o,tokens,details[case]if j==0 else None)
                    assert {k[3:]:int(v) for k,v in scores[j][case].items()if k.startswith('ok_')and v!=''}==ok,case
                    if mode in C:
                        add=next(additions)
                        assert at(add)==case and add['tie']==('first','last')[j]
                        assert [add[k]for k in ('orig_a','orig_b','chosen_field','chosen_operator')]==[tokens[k]for k in ('input1','input2','field','operator')]
                        # Independent logit ranking over the six ordered, distinct possibilities.
                        ids=sorted(u['id']for u in book.values())
                        val={(x,y):marginals['input1'][x]+marginals['input2'][y]for x,y in itertools.permutations(ids,2)}
                        tieset=sorted(k for k,v0 in val.items()if v0==max(val.values()))
                        chosen=tieset[-j]
                        assert (add['chosen_a'],add['chosen_b'])==chosen and int(add['equal_best'])==len(tieset)
                        assert [add['first'],add['second']]==named and add['target']==book[winner]['id']
                        again=run_row(book,values,winner,pair,m,o,dict(tokens,input1=chosen[0],input2=chosen[1]),None)
                        for k0 in ('id','args','exact','program','fix_pair'):
                            assert int(add['ok_'+k0])==ok[k0]
                        for k0 in ('args','exact','program'):
                            assert int(add['ok_joint_'+k0])==again[k0]
                        assert int(add['accidental'])==again['program']-again['exact']
                        assert int(add['wrong_pair'])==1-again['args']
                        assert int(add['duplicate'])==int(tokens['input1']==tokens['input2'])
                    assert case not in out[j];out[j][case]=ok
                total+=1
            assert not expected
        assert not f.readline()
    assert next(slots,None)is None and next(additions,None)is None and (total,rawcount,pixels)==(7488,94464,89280)
    assert writer.hexdigest()==lock['prompt_sha256']
    return out,dict(videos=len(original),intervals=checks['intervals'],calls=rawcount,with_images=pixels,text_only=rawcount-pixels,
                questions=total,ties=ties,top_legal=legal,top_correct=right,matched_sources=144,all_prompt_hash=writer.hexdigest())
def check_pairs(out):
    pairs=[]
    for j,ans in enumerate(out):
        sums=defaultdict(dict);ca={}
        for k,v in ans.items():
            row=k[:3]
            if k[-1]!='min':continue
            y=ans[(*row,'max')]
            ca[row]={key:int(val==y[key]==1)for key,val in v.items()}
        assert len(ca)==3744
        rows=table('pairs_alt.csv'if j else'pairs.csv')
        assert len(rows)==len(ca)
        for row in rows:
            assert ca[at(row,KEYS[:3])]=={k[3:]:int(v)for k,v in row.items()if k.startswith('ok_')and v!=''}
        scopes={'core':C,'standard':C[:2],'main_all':V,'tie':Q,**{k:(k,)for k in V}}
        agg={}
        for (code,mode,m),rec in ca.items():
            for scope,modes in scopes.items():
                if mode not in modes:continue
                for typ in ((m,)if scope=='tie'else('all',m)):
                    for method,passed in rec.items():
                        if scope in ('core','main_all')and method in (*ALT,'follow_wrong'):continue
                        group=(scope,typ,method)
                        if group not in agg:agg[group]=[0,0,0,defaultdict(list)]
                        count=agg[group];count[0]+=1;count[1]+=passed
                        count[2]+=sum(ans[code,mode,m,o][method]for o in O)
                        count[3][code,m].append(passed)
        original=table('results_alt.csv'if j else'results.csv')
        assert len(original)==len(agg)
        for r in original:
            n,p,s,g=agg.pop((r['scope'],r['relation'],r['method']))
            assert [int(r[f])for f in ('pairs','both','singles','correct','strict','recording_fields','recordings')]==[n,p,2*n,s,sum(all(t)for t in g.values()),len(g),144]
        assert not agg
        pairs.append(ca)
    return pairs,len(original)*2
def check_primary(pairs):
    p=load('primary.json')
    all_ids={r['id']:r['cell']for r in table('sources.csv')}
    for i,tag in enumerate(('primary','tie_check','distinct_setting_check')):
        scores=pairs[int(i==1)]
        ids=sorted(k for k in all_ids if i!=2 or k not in ('R024','R104'))
        order=[k for a in sorted(set(all_ids.values()))for k in ids if all_ids[k]==a]
        rng=np.random.default_rng(370617);draw=[];low=0
        for cell in sorted(set(all_ids.values())):
            size=sum(all_ids[k]==cell for k in ids)
            draw.append(low+rng.integers(size,size=(20000,size)));low+=size
        # Count appearances of each recording once and multiply each paired difference.
        sample=np.concatenate(draw,axis=1)
        trials=[]
        for record in p[tag]:
            alt=record['alternative']
            data=np.asarray([[scores[k,m,f][alt]-scores[k,m,f]['id'] for m in C for f in F]for k in order])
            d=data.sum(axis=1)
            assert record['fixed']==int((data==1).sum())and record['lost']==int((data==-1).sum())
            assert record['pairs']==data.size and record['recordings']==len(ids)
            assert math.isclose(100*data.mean(),record['delta_pp'],abs_tol=1e-10)
            ends=np.percentile(d[sample].sum(1)*100/data.size,[2.5,97.5])
            assert np.allclose(ends,[record['lo'],record['hi']],rtol=0,atol=1e-10)
            # Distribution of negative contributions, keeping equal-sized differences in blocks.
            from math import comb
            counts=Counter({0:1})
            for size,n in Counter(map(abs,d.tolist())).items():
                if not size:continue
                new=Counter()
                for a,b in counts.items():
                    for t in range(n+1):new[a+(2*t-n)*size]+=b*comb(n,t)
                counts=new
            expected=sum(n for val,n in counts.items()if abs(val)>=abs(d.sum()))/sum(counts.values())
            assert math.isclose(record['p'],expected,rel_tol=1e-12)
            trials.append((expected,record))
        prev=0
        for u,(pval,record) in enumerate(sorted(trials,key=lambda r:r[0])):
            prev=max(prev,min(1,pval*(5-u)))
            assert math.isclose(record['holm'],prev,rel_tol=1e-12)
            assert bool(record['passes_rule'])==(prev<.05 and abs(record['delta_pp'])>=5 and record['lo']*record['hi']>0)
    return 15
def check_binding():
    rows=table('binding_choices.csv')
    assert len(rows)==6912
    groups=table('binding_results.csv')
    effects=table('binding_effects.csv');assert len(effects)==120
    assert len(groups)==24
    for group in groups:
        subset=[r for r in rows if r['tie']==group['tie']and group['metric']in ('all',r['field'])and
                (group['split']=='all'or (int(r['id'][1:])>24)==(group['split']=='held_out'))]
        items=defaultdict(list)
        for r in subset:items[r['id'],r['mode'],r['field']].append(r)
        assert len(items)==int(group['pairs'])==len(subset)//2
        assert int(group['recordings'])==len({r['id']for r in subset})
        assert sum(int(r['duplicate'])for r in subset)==int(group['duplicates'])
        assert sum(int(r['duplicate'])*int(r['wrong_pair'])for r in subset)==int(group['distractor_given_duplicate'])
        assert sum(int(r['duplicate'])*int(r['accidental'])for r in subset)==int(group['fixed_accidental'])
        combined={}
        for key in (k for k in subset[0]if k.startswith('ok_')):
            combined[key[3:]]={tup for tup,ls in items.items()if all(int(r[key])for r in ls)}
            assert len(combined[key[3:]])==int(group['pair_'+key[3:]])
            assert sum(int(r[key])for r in subset)==int(group['single_'+key[3:]])
        for r in effects:
            if any(r[w]!=group[w]for w in ('split','metric','tie')):continue
            a=combined[r['base']];b=combined[r['alternative']]
            assert int(r['fixed'])==len(b-a)and int(r['lost'])==len(a-b)
            assert math.isclose(float(r['delta_pp']),100*(len(b)-len(a))/len(items),abs_tol=1e-12)
    return len(rows)
def main():
    raw,info=verify_raw()
    pairs,checked=check_pairs(raw)
    n=check_primary(pairs)
    files=['predictions.jsonl','preflight.json','protocol.md','inputs.json','results.csv','results_alt.csv','primary.csv','primary.json','pairs.csv','pairs_alt.csv',
           'questions.csv','questions_alt.csv','programs.csv','choices.csv','run.log','runtime.json','receipt.json','sources.csv','samples.json',
           'selected.json','diagnostics.md','source_check.json','operation_patterns.csv','steps.csv','pair_steps.csv','response_groups.csv',
           'first_token.csv','semantic_agreement.csv','changes.csv','changes_by_query.csv','by_video.csv','subgroups.csv','sensitivity.csv','secondary.csv',
           'references.py','verify.py','score.py','summaries.py','changes.py','statistics37.py','execute.py','reader.py','questions.py',
           'examples.py','positions.py','case_flags.csv','case_notes.csv','cue_effects.csv','component_errors.csv','pathways.csv',
           'format_patterns.csv','unrestricted.csv','format_ties.csv','positions.csv','position_changes.csv','duplicate_ids.csv',
           'component_choices.csv','response_tokens.csv','run_record.json','binding.py','binding_lock.json',
           'binding_plan.md','binding_choices.csv','binding_results.csv','binding_effects.csv']
    info.update(pair_rows=len(pairs[0]),aggregate_rows=checked,contrast_checks=n,distinct_id_checks=check_binding(),verified=True)
    print('Independently verified',info,flush=True)
    info['hashes']={name:filehash(name)for name in files}
    save('verification.json',info)
if __name__=='__main__':main()
