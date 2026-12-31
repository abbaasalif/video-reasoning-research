"""Validate the complete E38 release against primary records. Requires NumPy and the project recount file."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import groupby,product
from datetime import datetime
import csv,sys,math,hashlib
import numpy as np
from panel import load,table,read,write,sha
from receive import check as check_runtime
from retry import corrected
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'research'))
from operators_check import recount,digest
FILES="""verify.py predictions.jsonl tokens.csv routes.csv routes_last.csv pairs.csv pairs_last.csv
 primary.csv tie_check.csv start_splits.csv by_video.csv decision.csv
 results.csv results_last.csv strict.csv strict_last.csv singles.csv confusion.csv polarity.csv
 conflict.csv secondary.csv secondary_last.csv recoding.csv conditional.csv conditional_pairs.csv
 position_use.csv letter_use.csv tokens_summary.csv changes.csv pair_changes.csv single_changes.csv
 exclusions.json sensitivity.csv case_flags.csv case_notes.csv
 summary.py diagnostics.py casebook.py decompose.py word_diagnostic.md word_paths.csv word_steps.csv word_traces.csv transitions.csv
 format_check.py format_tokens.csv format_pairs.csv letter_subsets.csv top_choices.csv descriptive.py word_intervals.csv"""
def live():
    before=load('preflight.json');meta=load('runtime.json');run=load('run_record.json');receipt=load('receipt.json')
    trace=load('resume.json');check_runtime(meta)
    assert run['released']and run['active_assignments_after_release']==0 and run['status']=='complete'
    assert run['recording_count']==meta['videos']==256 and run['decisions']==receipt['decisions']==184320
    assert run['missing']==run['repeats']==0 and meta['resumed']==run['resumes']==1
    assert meta['complete']and meta['block_size']==16 and len(meta['blocks'])==16
    assert meta['gpu']==run['gpu']=='NVIDIA L4'and meta['seed']==380629
    assert run['image_and_text']==163840 and run['text_only']==20480
    assert corrected(Path('reader.py').read_bytes())==Path('reader_fixed.py').read_bytes()
    assert trace['original']==digest(Path('reader.py'))and trace['executed']==digest(Path('reader_fixed.py'))
    assert trace['preserved']==receipt['source_sha256'][0]==run['preserved']
    assert datetime.fromisoformat(before['locked_at_utc']).timestamp()<trace['original_runtime_file_mtime']<trace['first_record_mtime']<trace['resume_utc_unix']<meta['start_unix']
    assert 'unsupported operand' in Path('first_attempt.log').read_text(encoding='utf8')
    starts=[];clips=[];points=[]
    for line in Path('run.log').read_text(encoding='utf8').splitlines():
        if line.startswith('Scored '):
            a=line.split();i=int(a[1]);assert int(a[4])==720*i
            clips.append(i)
        if line.startswith('CHECKPOINT '):points.append(int(line.split()[1]))
        if line.startswith('Frozen '):starts.append(int(line.split()[-1]))
    assert clips==list(range(2,257))and points==[2]+list(range(4,257,4))and starts==[0,1]
    verified=[]
    for step in run['local_prefix_checks']:
        n=step['through']
        assert sha((''.join(x+'\n'for x in receipt['source_sha256'][:n])).encode())==step['member_digest']
        verified.append(n)
    assert verified==sorted(set(verified))and verified[-1]==256
    return dict(restarted_at_record=2,prefix_checks=verified,uploaded_manifest_verified=True,first_record_unchanged=True,clock_only_change=True)
def pair_counts(path,dest,strict_dest):
    seen=defaultdict(Counter)
    strict=defaultdict(lambda:defaultdict(Counter))
    with open(path,encoding='utf8',newline='')as f:
        for row in csv.DictReader(f):
            w=row['wording'];m=row['method'];k=row['id']
            scope=[w]
            if w in ('short','alternate'):
                scope.extend(['main',row['play']])
                if row['book']in ('A','B'):
                    scope.append('map_'+row['book'])
                    if w=='short':scope.append('short_'+row['book'])
            elif w=='copy':scope.append(w+'_'+row['book'])
            ex=int(row['exact']or 0);win=int(row['answer_ok'])
            assert 0<=ex<=win<=1 and (row['accidental']==''if m=='direct'else int(row['accidental'])==win-ex)
            for label,field in product(scope,('all',row['field'])):
                key=label,field,m
                seen[key].update(n=1,right=win,exact=ex,q=int(row['quantity_ok']or 0),op=int(row['comparison_ok']or 0),
                         accidental=int(row['accidental']or 0),same_event=int(row['min_answer']==row['max_answer']))
                strict[key][k].update(n=1,exact=ex,right=win)
    for r in read(dest):
        c=seen.pop((r['scope'],r['field'],r['method']))
        assert all(int(r[t]or 0)==v for t,v in c.items())
        if r['method']!='direct':
            assert sum(int(r[t])for t in ('exact','quantity_only','comparison_only','neither'))==c['n']
            assert int(r['quantity_only'])+c['exact']==c['q']and int(r['comparison_only'])+c['exact']==c['op']
    assert not seen
    for r in read(strict_dest):
        c=strict.pop((r['scope'],r['field'],r['method']))
        assert len(c)==256 and all(d['n']==int(r['required_pairs'])for d in c.values())
        assert int(r['exact']or 0)==sum(d['exact']==d['n']for d in c.values())
        assert int(r['answers'])==sum(d['right']==d['n']for d in c.values())
    assert not strict
def bootstrap():
    # Same resampling plan as preregistered. Compute the distribution via per-video multiplicities.
    cells=defaultdict(list);names=[]
    for ix,r in enumerate(sorted(read('sources.csv'),key=lambda u:u['id'])):
        cells[r['cell']].append(ix);names.append(r['id'])
    prng=np.random.default_rng(380633)
    reps=20000
    drawn=np.column_stack([prng.choice(cells[y],(reps,len(cells[y])))for y in sorted(cells)])
    freq=np.zeros((reps,len(names)),dtype=np.int16)
    for j in range(reps):freq[j]=np.bincount(drawn[j],minlength=len(names))
    assert np.all(freq.sum(1)==256)
    tests=read('tie_check.csv')
    by={(r['analysis'],r['id'],r['interface'],r['endpoint']):r for r in read('by_video.csv')}
    assert len(by)==3072
    for label,path in [('first','pairs.csv'),('last','pairs_last.csv')]:
        raw=defaultdict(Counter)
        with Path(path).open(encoding='utf8',newline='')as f:
            for row in csv.DictReader(f):
                if row['wording']not in ('short','alternate'):continue
                for scope in (['all','start']if row['field']=='start'else['all']):
                    for measure in ('exact','answer_ok'):
                        raw[scope,measure,row['method']][row['id']]+=int(row[measure]or 0)
        for d in tests:
            if d['analysis']!=label:continue
            a,b=(raw[d['scope'],d['endpoint'],method]for method in [d['base'],d['alternative']])
            diff=np.array([b[k]-a[k]for k in names],dtype=np.int32)
            if d['scope']=='all':
                for k,z in zip(names,diff):
                    r=by[label,k,d['interface'],d['endpoint']]
                    assert int(r['fixed'])-int(r['lost'])==z
            lb,ub=np.quantile((freq@diff)*100/int(d['pairs']),[.025,.975])
            assert np.allclose([lb,ub],[float(d['lo']),float(d['hi'])],rtol=0,atol=1e-9)
    return dict(bootstrap_repetitions=reps,bootstrap_intervals=len(tests))
def extra():
    exclusions=load('exclusions.json');lock=load('preflight.json')
    assert exclusions['remove_O200']==['O200']
    assert set(exclusions['exact_frame_count'])==set(lock['count_discrepancies'])
    assert exclusions['omit_similar']==['O096','O129','O164','O217']
    assert set(exclusions['both_filters'])==set(exclusions['exact_frame_count'])|set(exclusions['omit_similar'])
    sensitivity=read('sensitivity.csv')
    assert len(sensitivity)==96
    for r in sensitivity:
        assert int(r['recordings'])+len(exclusions[r['subset']])==256
        assert int(r['after'])-int(r['before'])==int(r['fixed'])-int(r['lost'])
    gates=read('decision.csv');tests=read('tie_check.csv');subs=read('start_splits.csv')
    assert len(subs)==128 and len(gates)==3
    for g in gates:
        rows=[d for d in tests if d['interface']==g['interface']]
        part=[d for d in subs if d['interface']==g['interface']and d['split']!='book'and d['value']!='0']
        assert len(part)==28 and len(rows)==8
        ok=sum(int(x['material'])and int(x['after'])>int(x['before'])for x in rows)
        robust=sum(int(x['after'])>int(x['before'])for x in part)
        assert ok==int(g['primary_pass'])and robust==int(g['start_direction_pass'])
        assert int(g['replace'])==int(ok==8 and robust==28)
    for r in read('recoding.csv'):
        assert int(r['n'])==sum(int(r[k]) for k in ('same_letter','same_meaning','neither_stable'))
        assert int(r['both'])<=int(r['same_meaning'])
    for path in ['recoding','pair_changes','single_changes','conditional','conditional_pairs']:
        for r in read(path+'.csv'):
            assert int(r['n'])==sum(int(r[k])for k in ('fix','loss','both','neither'))
            assert int(r['after'])-int(r['before'])==int(r['fix'])-int(r['loss'])
    for r in read('polarity.csv'):
        assert int(r['n'])==sum(int(r['selected_'+k])for k in ('start','end','count','length'))
        assert int(r['n'])==sum(int(r['selected_'+k])for k in ('min','max'))
        assert int(r['right'])==int(r['exact'])+int(r['accidental'])
    for r in read('secondary.csv')+read('secondary_last.csv'):
        assert int(r['after'])-int(r['before'])==int(r['fixed'])-int(r['lost'])
        assert int(r['recordings'])==256
    return dict(sensitivity_tests=len(sensitivity),screened_clips={k:len(v)for k,v in exclusions.items()},decision_rules=gates)
def recombinations():
    def records(filename):
        with Path(filename).open(encoding='utf8',newline='')as f:
            for k,d in groupby(csv.DictReader(f),key=lambda row:row['id']):
                yield k,list(d)
    checked=0
    inputs=load('inputs.json')
    count=defaultdict(Counter)
    for item,(k,tokens),(name,paths)in zip(inputs,records('tokens.csv'),records('word_traces.csv'),strict=True):
        assert item['id']==k==name and len(tokens)==720 and len(paths)==256
        assert len(set(tuple(p[f]for f in ('play','wording','field','order','tie','path'))for p in paths))==256
        for p in paths:
            qt=p['order']=='q_first'
            first,other=('word_q','word_o')if qt else('word_o','word_q')
            a=p['order']if p['path']in ('first_only','both')else first
            col='meaning_last'if p['tie']=='last'else'meaning'
            q=o=right=0
            for op in ('min','max'):
                x,y=[tokens[int(i)]for i in p[op+'_slots'].split()]
                assert x['part']==a and y['part']==('given_'+x[col]if p['path']in ('second_only','both')else other)
                assert all(r['operator']==op and r['book']=='words'and all(r[u]==p[u] for u in ('play','wording','field'))for r in (x,y))
                f,v=(x[col],y[col])if qt else (y[col],x[col])
                assert f==p[op+'_quantity'] and v==p[op+'_comparison']
                q+=int(f==p['field']);o+=int(v==op)
                ranks={}
                for e in item['events']:
                    spans=e['spans']
                    if p['play']=='reverse':spans=[(item['frames']-b-1,item['frames']-a0-1)for a0,b in reversed(spans)]
                    ranks[e['id']]={'start':min(a0 for a0,_ in spans),'end':max(b for _,b in spans),
                      'length':sum(1+b-a0 for a0,b in spans),'count':len(spans)}
                def best(s,t):return sorted(ranks,key=lambda label:ranks[label][s])[int(t=='max')]
                assert best(f,v)==p[op+'_answer']and best(p['field'],op)==p[op+'_reference']
                right+=int(best(f,v)==best(p['field'],op))
            exact=int(q==o==2)
            assert int(p['exact'])==exact and int(p['right_members'])==right and int(p['answer_ok'])==int(right==2)
            for style,field in product(('main',p['wording']),('all',p['field'])):
                count[p['tie'],p['order'],style,field,p['path']].update(pairs=1,exact=exact,answers=int(right==2),
                    quantities=int(q==2),comparisons=int(o==2),accidental=int(right==2)-exact)
            checked+=1
    assert checked==256*len(inputs) and len(count)==240
    for p in read('word_paths.csv'):
        totals=count.pop(tuple(p[f]for f in ('tie','order','scope','field','path')))
        assert all(int(p[k])==v for k,v in totals.items())
    assert not count
    return dict(recombined_program_pairs=checked)
def verify():
    assert __debug__
    a=live()
    b=recount(Path.cwd());print('Independent recount of original files',b['prompts'],flush=True)
    for tag in ('','_last'):
        pair_counts('pairs'+tag+'.csv','results'+tag+'.csv','strict'+tag+'.csv')
    x=bootstrap();y=extra();z=recombinations()
    assert z['recombined_program_pairs']==65536
    counts=Counter()
    for row in read('top_choices.csv'):
        counts[row['scope'],row['probe']]+=int(row['n'])
    for row in read('format_tokens.csv'):
        assert 0<=int(row['top_same'])<=int(row['top_allowed'])<=int(row['n'])==counts.pop((row['scope'],row['probe']))
    assert not counts
    intervals=read('word_intervals.csv')
    assert len(intervals)==400
    for d in intervals:
        assert int(d['recordings'])==256 and int(d['fixed'])-int(d['lost'])==int(d['after'])-int(d['before'])
        assert math.isclose(float(d['delta_pp']),100*(int(d['after'])-int(d['before']))/int(d['pairs']))
        assert float(d['lo'])<=float(d['hi'])
    assert sum(int(r['n'])for r in read('tokens_summary.csv')if r['scope']!='main')==184320
    assert sum(int(r['ties'])for r in read('tokens_summary.csv')if r['scope']!='main')==b['top_score_ties']
    files=FILES.split()
    report=dict(verified=True,**a,**b,**x,**y,**z,hashes={f:digest(Path(f))for f in files})
    write('verification.json',report)
    print('Verified',len(files),'files, decisions, primary tests, all record estimates and declared sensitivities.')
if __name__=='__main__':verify()
