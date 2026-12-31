"""Verify local E39 locks, exact prompt equivalences and runtime timing. No model imports."""
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,sys,zipfile
from panel import load,table,write,sha
from references import verify_inputs

def timestamp(obj):
    return datetime.fromisoformat(obj.get('locked_at_utc',obj.get('utc'))).timestamp()
def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='milliseconds')
def verified(root,key):
    d=load(root/key)
    for name,h in d['hashes'].items():assert sha((root/name).read_bytes())==h,(root,key,name)
    return timestamp(d)
def check_locks():
    a,b=Path('.'),Path('robust')
    r=load('registration.json')
    for group in r.values():
        for name,h in group['hashes'].items():assert sha(Path(name).read_bytes())==h,name
    main=verified(a,'development.json')
    late=verified(b,'development.json')
    primary=verified(a,'preflight.json')
    addendum=verified(b,'preflight.json')
    assert main<timestamp(load(a/'dev_receipt.json'))<timestamp(load(a/'selection.json'))<primary
    assert primary<late<=timestamp(r['plan'])<timestamp(load(b/'dev_receipt.json'))<timestamp(load(b/'selection.json'))<addendum
    frozen=timestamp(r['prior_to_test'])
    assert addendum<frozen
    for p in ['test.json','dev.json','legacy.py','engine.py','execute.py']:
        if (b/p).exists():assert (a/p).read_bytes()==(b/p).read_bytes()
    return dict(primary=main,extra=late,test=frozen)
def text_controls(record):
    """The numeric log and natural question are identical in full-evidence controls."""
    by={tuple(t['key']):t for t in record['rows']}
    cn=Counter()
    for args,t in by.items():
        media,play,w,q,o,style,part=args
        if media not in ('matched','bare') or style=='legacy' or part.startswith('ask_') or w=='copy':continue
        no_log,other=('text','other')if media=='matched'else ('names','wrong')
        b,c=[by[(m,*args[1:])]for m in (no_log,other)]
        for key in ('prompt','prefix','options'):
            assert t[key]==b[key]==c[key]
        for key in ('tokens','input_sha','chat_sha'):
            assert t[key]==c[key]
        assert not b['media_sha'] and t['media_sha']!=c['media_sha']
        cn['log_triples' if media=='matched'else 'no_log_triples']+=1
        if media=='bare'and play=='forward':
            z=by['names','reverse',w,q,o,style,part]
            assert all(b[f]==z[f]for f in ('tokens','chat_sha','input_sha','prompt'))
            cn['identical_names']+=1
            cn['same_generation']+=b['generated']==z['generated']
    assert (cn['log_triples'],cn['no_log_triples'],cn['identical_names'])==(288,48,24)
    return cn
def compare_prompts(extra,main):
    """For Qwen, verify exact transposition of user instruction and question, with same prefix."""
    base={tuple(r['key'][:5]+[r['key'][-1]]):r for r in main['rows']if r['key'][0]=='matched' and r['key'][5]=='sentence'}
    count=0
    for u in extra['rows']:
        key=tuple(u['key'][:5]+[u['key'][-1]])
        t=base[key]
        assert t['media_sha']==u['media_sha'] and t['prefix']==u['prefix']
        log,question,instruction=t['prompt'].rsplit('\n',2)
        assert u['prompt']=='\n'.join([log,instruction,question])
        count+=1
    assert count==320
    return count
def audit_run(section,split,who,locks,history=False,checked_slots=None):
    path=Path('.')if section=='primary' else Path('robust')
    head=path/'raw'/split/who
    run=load(head/'runtime.json')
    start=run['start_unix']
    lock=locks['test'if split=='test'else section]
    assert run['split']==split and run['tag']==who and run['complete']
    assert run['gpu']=='NVIDIA L4'and run['training']==False and run['frozen']
    assert run['attention']=='sdpa'and run['dtype']=='torch.bfloat16'and run['cap']==20
    assert lock<start
    receipt=load(path/(split+'_receipt.json'));summary=receipt['readers'][who]
    assert start+run['elapsed']<=timestamp(receipt) + 1
    snap=path/'raw'/split/who/'checked.json'
    previous={row['recordings']:row for row in load(snap)}if snap.exists()else {}
    seen=Counter();shift=[];spotted=[];timing=[];comps=Counter();idx=0;trace=hashlib.sha256();tokens=0
    for filename,block in run['blocks'].items():
        assert sha((head/filename).read_bytes())==block['sha']
        with zipfile.ZipFile(head/filename) as z:
            for member in z.namelist():
                idx+=1;b=z.read(member);trace.update(b);r=json.loads(b);t=r['done_unix']
                timing.append((t,r['seconds']));assert t>lock and t-r['seconds']>lock
                assert member==r['id']+'.json' and r['tag']==who
                assert len(r['rows'])==sum(g['generated']for g in r['groups'])==run['per_video']
                tokens+=sum(len(u['generated'])for u in r['rows'])
                if split=='test':
                    if section=='primary':comps.update(text_controls(r))
                    elif who=='qwen':
                        with zipfile.ZipFile(Path('raw')/split/who/filename)as src:
                            comps['reordered']+=compare_prompts(r,json.loads(src.read(member)))
                for g in r['groups']:
                    if g['checks']:spotted.append(idx)
                    if g['visual_tokens']:
                        assert g['visual_tokens']==(360 if who=='qwen'else 1215)
                        assert g['delta']==(-270 if who=='qwen'else 0)
                    else:assert not g['delta']
                    for c in g['checks']:
                        assert c['cosine']>.98 and c['regret']<1.5
                        assert c['step']in (0,1)
                        if len(r['rows'][c['slot']]['generated'])>c['step']:
                            assert c['top']==r['rows'][c['slot']]['generated'][c['step']]
                        if checked_slots is not None:
                            answer=r['rows'][c['slot']]
                            keys=dict(zip(('media','play','wording','field','op','style','part'),answer['key'],strict=True))
                            checked_slots.append(dict(run=section,split=split,reader=who,id=r['id'],**keys,
                                **c,consumed=int(len(answer['generated'])>c['step']),same_top=int(c['top']==c['full_top'])))
                        shift.append(c);seen[c['step']]+=1
                if idx in previous:
                    v=previous[idx]
                    assert trace.hexdigest()==v['sha256'] and tokens==v['generated']and v['rows']==idx*run['per_video']
        assert block['through']==idx
    assert idx==run['videos']==(16 if split=='dev'else 160)
    assert len(shift)==summary['spot_checks']and sum(x['top']==x['full_top']for x in shift)==summary['same_top']
    assert set(spotted)==({1,2,8,16}if split=='dev'else {1,32,64,96,128,160})
    assert tokens==sum(summary['generated_tokens'].values()) and run['requests']==summary['requests']
    assert timing[-1][0]<=start+run['elapsed']+1
    if history and split=='test':assert previous[idx]['complete']
    for (t0,_),(t1,elapsed)in zip(timing,timing[1:]):assert t1-elapsed>=t0-.1
    return dict(run=section,split=split,reader=who,recordings=idx,replies=run['requests'],closed=summary['stops'].get('eos',0),
        capped=summary['stops'].get('cap',0),tokens_generated=tokens,tokens_input=sum(summary['input_tokens'].values()),
        visual_tokens=summary['visual_tokens'][0],resumed_after=run['resumed'],checked_archives=len(previous),
        start_utc=iso(start),last_utc=iso(timing[-1][0]),runtime_seconds=round(run['elapsed'],3),
        recording_seconds=round(sum(t[1]for t in timing),3),peak_allocated_GB=round(run['peak_gb'],3),
        step1_checks=seen[0],step1_top=sum(c['step']==0 and c['top']==c['full_top']for c in shift),
        step2_checks=seen[1],step2_top=sum(c['step']==1 and c['top']==c['full_top']for c in shift),
        minimum_cosine=summary['lowest_cosine'],largest_regret=summary['max_top_regret'],hash_uncompressed=trace.hexdigest()),comps
def run(dev=False):
    refs,checks=verify_inputs();lock=check_locks()
    out=[];controls={};checked_slots=[]
    for stage in ['dev'] if dev else ['dev','test']:
        for key in ['primary','extra']:
            for model in ['qwen','smol']:
                row,comps=audit_run(key,stage,model,lock,not dev,checked_slots)
                out.append(row)
                if comps:controls[key+'_'+model]=dict(comps)
                print(key,stage,model,row['replies'],'responses',row['tokens_generated'],'tokens, checks passed',flush=True)
    assert sum(d['replies']for d in out)==(7680 if dev else 514560)
    if dev:return
    for key in ('primary_qwen','primary_smol'):
        c=controls[key]
        assert c['log_triples']==46080 and c['no_log_triples']==7680 and c['identical_names']==3840
    assert controls['extra_qwen']['reordered']==51200
    assert len(checked_slots)==sum(x['step1_checks']+x['step2_checks'] for x in out)
    assert sum(c['same_top']for c in checked_slots)==sum(x['step1_top']+x['step2_top']for x in out)
    table('batch_checks.csv',checked_slots)
    table('runtime.csv',out)
    write('input_checks.json',dict(controls=controls,locks_utc={k:iso(t) for k,t in lock.items()},selection=checks))
if __name__=='__main__':run('--dev'in sys.argv)
