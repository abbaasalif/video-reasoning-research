"""Technical sensitivity audit after the Colab timeout. Never edits model decisions."""
from collections import Counter,defaultdict
from score import save,load,read,dump,raw
from paired import groups
import hashlib,itertools
def compare():
    a=load('runtime_first.json');b=load('runtime.json')
    fields=['gpu','python','torch','transformers','pillow','attention','batch','choice_ids','training','cache','dtype','model','revision','hashes']
    assert a['videos']==b['resumed']==96 and b['complete']and b['videos']==160
    assert all(a[k]==b[k]for k in fields)
    copies=defaultdict(lambda:[[],[]])
    for r in raw():
        if not r['arm'].startswith('text_'):continue
        key=('xy'[r['axis']],r['task'],r['arm'],r['prompt'])
        copies[key][int(int(r['id'][1:])>96)].append((r['answer'],*r['scores'],r['tokens']))
    records=[]
    for (axis,task,arm,message),(before,after)in sorted(copies.items()):
        if not before or not after:continue
        data=before+after
        unique=set(data)
        choices=set(t[0]for t in unique)
        max_range=max(max(t[k]for t in unique)-min(t[k]for t in unique) for k in (1,2))
        records.append(dict(axis=axis,task=task,arm=arm,prompt_sha256=hashlib.sha256(message.encode()).hexdigest(),
            original=len(before),resumed=len(after),distinct_outputs=len(unique),choice_changed=int(len(choices)>1),
            maximum_logit_range=max_range,token_counts=len(set(r[3]for r in unique))))
    assert records
    save('repeated_text.csv',records)
    blocks=[]
    for (axis,task,arm),rs in groups(read('cases.csv'),'axis','task','arm').items():
        first=[r for r in rs if int(r['id'][1:])<=96];second=[r for r in rs if int(r['id'][1:])>96]
        assert (len(first),len(second))==(96,64)
        blocks.append(dict(axis=axis,task=task,arm=arm,n_first=96,n_resumed=64,
            passes_first=sum(int(r['strict'])for r in first),passes_resumed=sum(int(r['strict'])for r in second),
            decisions_correct_first=sum(int(r['correct'])for r in first),decisions_correct_resumed=sum(int(r['correct'])for r in second)))
    save('runtime_split.csv',blocks)
    overview=dict(identical_environment=fields,recordings_original=96,recordings_resumed=64,
         common_text_prompts=len(records),common_text_decisions=sum(r['original']+r['resumed']for r in records),
         max_logit_difference=max(r['maximum_logit_range']for r in records),prompts_with_changed_choice=sum(r['choice_changed']for r in records),
         prompts_with_different_raw_outputs=sum(r['distinct_outputs']>1 for r in records),
         scope='Repeated text-only questions provide a technical cross-check. Visual questions cover different recordings on either side of the recovery boundary.')
    dump('runtime_check.json',overview)
    print('Checked',overview['common_text_prompts'],'distinct text-only prompts shared across sessions. Choice changes',overview['prompts_with_changed_choice'],'max raw difference',overview['max_logit_difference'])
if __name__=='__main__':compare()
