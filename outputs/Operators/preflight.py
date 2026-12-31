"""Lock all prompts, sampling records, answer maps, comparison and release inputs before inference."""
from datetime import datetime,timezone
from pathlib import Path
from collections import Counter
import json,hashlib,itertools
from references import verify_inputs,table,load,sha,winner
from questions import prompt,schedule,context,facts,given_frames,prefix,FIELDS,OPS,CODE,WORDS
from execute import compare
def run():
    labels,checks=verify_inputs()
    inputs=load('inputs.json');screens=table('overlap.csv');raw=load('source_check.json')
    assert raw['all_verified']and raw['prior_mp4']==1109 and raw['recordings']==256 and raw['overlaps']==0
    assert len(screens)==256 and all(d['exact_prior']=='False'and int(d['previous'])==1981 for d in screens)
    flags=sorted(x['id']for x in screens if min(float(x['previous_distance']),float(x['panel_distance']))<=.18)
    if flags:
        review=load('review.json');assert review['flags']==flags and review['cleared']
    checks.update(screen_flags=flags,nearest_previous=min(float(x['previous_distance'])for x in screens),nearest_within=min(float(x['panel_distance'])for x in screens))
    design=list(schedule());assert len(design)==len(set(design))==720
    proof=hashlib.sha256();counts=Counter();tokens=set();tries=0;opposites=0;valid_ids=0;winners=Counter();lengths=[]
    for r in inputs:
        bundle=set()
        for play in ('forward','reverse'):
            reference=labels[r['id']][play]
            assert facts(r,play)==reference
            for m in FIELDS:
                pair=[winner(reference,m,o)for o in OPS]
                assert set(pair)==set(r['pair'])
                opposites+=1
                for op,expected in zip(OPS,pair):
                    assert compare(facts(r,play),m,op,*r['pair'])==expected
                    assert compare(facts(r,play),m,op,*r['pair'][::-1])==expected
                    winners[play,m,op,sorted(r['pair']).index(expected)]+=1
                    valid_ids+=1
        for slot,args in enumerate(design):
            play,wording,m,o,book,part=args
            body,options=prompt(r,*args);pfx=prefix(part);a,b=r['pair']
            link=context(r,play,wording)+f'Compare ID {a} with ID {b}. '
            assert body.startswith(link)
            assert len(options)==len(set(options))in (2,4,8)
            assert all(x not in body for x in ('<|','video_',r['id'],'Ground truth'))
            assert given_frames(wording)==('These 15 sampled frames'in body)
            assert ('operation is given'in body)==(wording=='copy')
            if wording=='copy':
                assert 'Use quantity '+m+' and comparison '+o+'.' in body
            else:
                assert body.startswith(link+WORDS['short' if wording=='text'else wording][m][OPS.index(o)]+'\n')
            if part in CODE:
                menu=r['menus'][book][part]
                assert options==list(menu.values())
                assert all(('\n'+v+' = '+k)in body for k,v in menu.items())
                assert menu[dict(quantity=m,comparison=o,program=m+' '+o)[part]] in options
            elif part=='direct':assert set(options)==set(r['pair'])
            elif pfx:
                first='q_first'if pfx in FIELDS else'o_first'
                top,opts=prompt(r,*args[:-1],first)
                assert body==top and pfx in opts and all(x.startswith(' ')for x in options)
            else:assert set(options)==set(FIELDS if part in ('word_q','q_first')else OPS)
            tokens.update(options)
            assert (body,pfx)not in bundle
            bundle.add((body,pfx));lengths.append(len(body));counts['images'if given_frames(wording)else'text']+=1
            msg=json.dumps([r['id'],slot,list(args),body,pfx,options],ensure_ascii=False,separators=(',',':'))
            proof.update(msg.encode()+b'\n');tries+=1
        assert len(bundle)==720
    assert len(winners)==32 and set(winners.values())=={128}
    assert tries==184320 and counts==dict(images=163840,text=20480)
    assert sha(Path('execute.py').read_bytes())=='a020801b50b74347c6400f1fd5d425a41322d0a38d7688a941cb88b5e2e10dcc'
    checks.update(prompt_sha256=proof.hexdigest(),expected=tries,per_recording=len(design),decisions_by_input=counts,answer_tokens=sorted(tokens),
                  max_prompt_chars=max(lengths),validated_reference_programs=valid_ids,both_polarities=opposites,passed=True)
    files=('panel.py fetch.py material.py assign.py inventory.py references.py questions.py reader.py execute.py protocol.md preflight.py '
           'sources.csv census.json prior.csv eligible.csv selected.json downloads.csv assignment.json mappings.csv events.csv streams.json '
           'fingerprints.json overlap.csv samples.json inputs.json source_check.json screen.md interpretation.md '
           'score.py decode.py inference.py test_scoring.py timing.py timing.json robustness.py').split()
    if flags:files.append('review.json')
    checks['hashes']={f:sha(Path(f).read_bytes())for f in files}
    return checks
if __name__=='__main__':
    p=Path('preflight.json');check=run()
    if p.exists():
        before=load(p);before.pop('locked_at_utc')
        assert before==json.loads(json.dumps(check))
    else:
        assert not Path('predictions.jsonl').is_file() and not Path('runtime.json').is_file()
        check['locked_at_utc']=datetime.now(timezone.utc).isoformat()
        p.write_bytes((json.dumps(check,indent=1,ensure_ascii=False)+'\n').encode())
    print('PASS',check['expected'],'decisions,',check['intervals'],'intervals,',check['prompt_sha256'])
