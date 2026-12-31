"""Run before GPU development and, again, with the selected styles before shipping held-out prompts."""
import hashlib,itertools,sys,ast
from collections import Counter
from datetime import datetime,timezone
from panel import sha,Path,load,read,write
from questions import plan,expected,build,facts,material,FIELDS,OPS,STYLES,PLAYS,WORDS,FULL,RAW,CORE
from references import verify_inputs,winner
from execute import compare
from receive import digest
from responses import checks
def freeze(filename,result):
    if Path(filename).exists():
        before=load(filename);before.pop('locked_at_utc')
        import json
        assert before==json.loads(json.dumps(result))
    else:write(filename,dict(locked_at_utc=datetime.now(timezone.utc).isoformat(),**result))
def input_review():
    labels,check=verify_inputs()
    reject=load('screened_out.json');assert reject['excluded']['source']=='video_10156'
    assert reject['replacement']=='video_1684' and load('selected.json')['F112']['source']=='video_1684'
    assert all(r['source']!='video_10156'for r in read('sources.csv'))
    assert load('duplicate_check.json')['exact_frames']==676
    screens=read('overlap.csv');src=load('source_check.json')
    assert src['all_verified']and src['prior_mp4']==1365 and src['recordings']==176 and src['overlaps']==0
    assert len(screens)==176 and all(r['exact_prior']=='False'and int(r['previous'])==2237 for r in screens)
    flags=sorted(x['id']for x in screens if min(float(x['previous_distance']),float(x['panel_distance']))<=.18)
    if flags:
        review=load('review.json')
        assert review['flags']==flags and review['cleared']
    times=load('timing.json')
    assert set(check['count_discrepancies'])=={t['id']for t in times}
    for entry in times:
        assert entry['all_monotonic']and entry['max_published_rate_error_frames']<.5 and entry['decoded']==entry['valid_frames']
        assert len(entry['winner_checks'])==16 and all(t['decoded']==t['metadata']for t in entry['winner_checks'])
    check.update(screen_flags=flags,nearest_previous=min(float(x['previous_distance'])for x in screens),
         nearest_within=min(float(x['panel_distance'])for x in screens))
    assert sha(Path('legacy.py').read_bytes())=='760f698b5604d5eb5ba8a3d2a2cbd8d527a28fa846733f4abd6dce7272bc4fcf'
    assert sha(Path('execute.py').read_bytes())=='a020801b50b74347c6400f1fd5d425a41322d0a38d7688a941cb88b5e2e10dcc'
    n=0
    for r in load('inputs.json'):
        for play in PLAYS:
            ref=labels[r['id']][play];observed=facts(r,play);assert observed==ref
            for f,o in itertools.product(FIELDS,OPS):
                assert compare(observed,f,o,*r['pair'])==compare(observed,f,o,*r['pair'][::-1])==winner(ref,f,o)
                n+=1
    assert n==2816
    check['positive_controls']=n
    return check
def prompts(tag,split,style):
    items=load(split+'.json')
    design=list(plan(tag,split,style))
    assert len(design)==len(set(design))==expected(tag,split)
    proof=hashlib.sha256();count=Counter();total=0
    for r in items:
        seen=set();content={};joint={}
        for ix,args in enumerate(design):
            media,play,w,q,o,fmt,part=args
            body,pfx,opts=build(r,args)
            h=material(r,media);total+=1;count[media]+=1
            assert (body,pfx,h,play)not in seen
            seen.add((body,pfx,h,play))
            assert not any(z in body for z in ('video_',r['id'],'<|','Ground truth','Correct answer'))
            assert (w=='copy')==('operation is given'in body)
            if w!='copy':assert WORDS[w][q][OPS.index(o)]in body
            if fmt=='legacy':
                assert tag=='qwen'and len(opts)in(2,4)and media=='matched'and 'These 15 sampled frames'in body
            else:
                assert len(opts)==0 and 'These 15 sampled frames' not in body
                assert ('ID | Start time'in body)==(media in FULL)
                key=(media in FULL,play,w,q,o,fmt,part)
                if key in content:assert content[key]==(body,pfx)
                content[key]=body,pfx
            if part in ('joint','o_first'):joint[args[:-1]]=body
            if pfx:
                assert part in ('min','max','given_min','given_max') and joint[args[:-1]]==body
            digest(proof,r['id'],ix,args,body,pfx,opts,h)
        if split=='test':
            assert len(content)==(48*6+48*2+16*5+48)
            assert r['other']!=r['sheet'] and r['other']is not None
    assert total==sum(count.values())==len(design)*len(items)
    return proof.hexdigest(),count,total
def run(split):
    checks();check=input_review()
    common=('panel.py fetch.py material.py assign.py inventory.py references.py timing.py timing.json '
       'sources.csv selected.json prior.csv eligible.csv census.json downloads.csv assignment.json events.csv streams.json '
       'fingerprints.json overlap.csv samples.json source_check.json inputs.json dev.json test.json '
       'protocol.md questions.py legacy.py execute.py responses.py policies.py calibrate.py duplicate_check.py duplicate_check.json '
       'reserve.py screened_out.json historical.py historical_cells.csv historical.csv historical_source.json').split()
    if check['screen_flags']:common.append('review.json')
    if split=='dev':
        proof,counts,n=prompts('qwen','dev',None)
        assert n==1280 and prompts('smol','dev',None)==(proof,counts,n)
        check.update(development_generations=2*n,prompt_sha256=proof)
        lock='development.json'
    else:
        initial=load('development.json')
        for name,h in initial['hashes'].items():assert sha(Path(name).read_bytes())==h,name
        choice=load('selection.json')
        for k,h in choice['proof'].items():assert sha(Path(k).read_bytes())==h
        proofs={};counts={};total=0
        for tag,fmt in choice['chosen'].items():
            assert fmt in STYLES
            proofs[tag],counts[tag],n=prompts(tag,'test',fmt)
            total+=n
        assert total==404480
        check.update(test_generations=total,prompt_sha256=proofs,requests_by_input=counts,chosen=choice['chosen'])
        common+=('development.json selection.json dev_receipt.json dev_scores.csv dev_trials.csv dev_calls.csv '
                 'reader.py engine.py preflight.py receive.py ship.py launch.py warmup.py transfer.py score.py inference.py test_scoring.py screen.md').split()
        lock='preflight.json'
    for f in common:
        if f.endswith('.py'):ast.parse(Path(f).read_text(encoding='utf8'))
    check['hashes']={f:sha(Path(f).read_bytes())for f in common}
    check['passed']=True
    freeze(lock,check)
    print('PASS',split,check['intervals'],'intervals',check['positive_controls'],'valid operations',check['prompt_sha256'],flush=True)
if __name__=='__main__':run(sys.argv[1])
