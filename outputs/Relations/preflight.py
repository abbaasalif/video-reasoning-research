"""Lock the E37 evidence and every question before making model calls."""
from pathlib import Path
import csv,json,hashlib,sys
from collections import Counter
from references import verify_inputs,load,table,sha,refs
from questions import prompt,schedule,alias,given_frames
from datetime import datetime,timezone
def test():
    labels,check=verify_inputs()
    plan=list(schedule());assert len(plan)==len(set(plan))==656
    inputs=load('inputs.json')
    screens=table('overlap.csv')
    assert len(screens)==144 and all(r['exact_prior']=='False'and int(r['previous'])==1837 for r in screens)
    flags=sorted({x['id']for x in screens if min(float(x['previous_distance']),float(x['panel_distance']))<=.18})
    if flags:
        review=load('review.json');assert review['flags']==flags and review['cleared']
    check['screen_flags']=flags
    check['smallest_previous_distance']=min(float(x['previous_distance'])for x in screens)
    check['smallest_panel_distance']=min(float(x['panel_distance'])for x in screens)
    proof=hashlib.sha256()
    freq=Counter();n=0;lengths=[];idx=Counter();bank=set()
    for row in inputs:
        facts=labels[row['id']]
        for pos,args in enumerate(plan):
            mode,m,op,stage=args
            words,tokens=prompt(row,*args)
            codes,asked,values,win=refs(row,facts,mode,m,op)
            displayed,pair=alias(row,mode)
            assert [displayed[j]['title']for j in pair]==asked
            for entry in displayed:
                title=entry['title']
                assert all(entry[k]==v for k,v in {**codes[title],**values[title]}.items())
            assert all(f'{codes[title]["id"]} | {codes[title]["letter"]} | 'in words for title in codes)
            assert all(z not in words for z in ('<|',row['id'],'video_','Ground truth'))
            assert len(tokens)==len(set(tokens))in (2,3,4)
            bank.update(tokens)
            assert (('supplied selection'in words)==stage.startswith(('given_','wrong_')))
            if stage.startswith('given_'):
                title='TIE'if win=='TIE'else '"'+win+'"'
                assert 'supplied selection is '+title+'. Report'in words
            if stage=='wrong_id':
                wrong=next(x for x in asked if x!=win)
                assert win!='TIE'and 'supplied selection is "'+wrong+'". Report'in words
            if stage in ('id','row','letter'):
                base=words.rsplit('\n',1)[0]
                assert all(prompt(row,mode,m,op,v)[0].rsplit('\n',1)[0]==base for v in ('id','row','letter'))
                answer='X'if win=='TIE'else codes[win][stage]
                assert answer in tokens
                if mode=='forward':idx[m,op,stage,tokens.index(answer)]+=1
                if not mode.startswith('tie'):assert win!='TIE'
            if stage=='recipe':assert 'required calculation is '+op+' of '+m in words
            assert ('Use the verified playback log.'in words)==(not stage.startswith('visual_'))
            assert ('These 15 sampled frames'in words)==given_frames(stage)
            if stage.startswith('visual_'):
                assert all(' | '+s+' | ' not in words for s in ('length','count','start'))
            assert ('tie'in mode)==(win=='TIE')
            msg=json.dumps([row['id'],pos,list(args),words,tokens],ensure_ascii=False,separators=(',',':'))
            proof.update(msg.encode()+b'\n')
            n+=1;lengths.append(len(words))
            freq['visual'if given_frames(stage)else'text']+=1
    assert n==94464 and freq=={'visual':89280,'text':5184}
    assert len(idx)==54 and set(idx.values())=={48}
    check.update(prompt_sha256=proof.hexdigest(),expected=n,per_recording=len(plan),answers_by_input=freq,
                 max_prompt_chars=max(lengths),forward_balance='Each legal non-tie token position is correct 48 times per field, polarity and format.',
                 answer_tokens=sorted(bank),passed=True)
    files=('panel.py fetch.py assign.py material.py references.py questions.py reader.py preflight.py protocol.md '
           'sources.csv selected.json prior.csv eligible.csv downloads.csv census.json codes.csv allocation.json inputs.json '
           'samples.json overlap.csv fingerprints.json streams.json diagnostics.md execute.py sanity.py').split()
    if flags:files+=['review.json']
    check['hashes']={f:sha(Path(f).read_bytes())for f in files}
    return check
if __name__=='__main__':
    check=test();p=Path('preflight.json')
    if p.exists():
        old=load(p);old.pop('locked_at_utc')
        assert old==json.loads(json.dumps(check))
    else:
        assert not any(Path(f).exists()for f in ['runtime.json','predictions.jsonl'])
        check['locked_at_utc']=datetime.now(timezone.utc).isoformat()
        p.write_bytes((json.dumps(check,indent=1,ensure_ascii=False)+'\n').encode())
    print('PASS',check['expected'],check['intervals'],check['code_permutation_groups'],check['prompt_sha256'])
    print('Timing',check['frame_count_differences'],check['max_annotation_error_frames'],check['max_decode_error_frames'])
