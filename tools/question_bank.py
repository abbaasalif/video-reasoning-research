"""Build a question and task index without importing or executing study code.

The unit is a saved task, case or distinct presentation, never a model call.
See evidence/QUESTIONS.md for the unit and scope in each study.
"""
import argparse
import ast
import csv
from collections import Counter
import io
import json
from pathlib import Path
from itertools import product
from build_paper import FOLDERS, ROOT
from try_case import measures, answer

COLS = ['study','case','source_or_clip','origin','variant','wording','question','choices_or_facts',
        'expected','task_file','key_file','notes']
OUT = ROOT / 'outputs'
ALL = []


def rel(i, name):
    return f'outputs/{FOLDERS[i]}/{name}'


def read(i, name):
    p = ROOT / rel(i, name)
    if p.suffix == '.json':
        return json.loads(p.read_bytes())
    with p.open(encoding='utf-8-sig', newline='') as f:
        if p.suffix == '.jsonl':
            return [json.loads(l) for l in f if l.strip()]
        if p.suffix == '.csv':
            return list(csv.DictReader(f))
        return f.read()


def literal(i, name, var, member=None):
    """Read literal question templates from the source file as data only."""
    for t in ast.parse(read(i,name)).body:
        if isinstance(t,ast.Assign) and getattr(t.targets[0],'id','') == var:
            if member:
                return next(ast.literal_eval(v) for k,v in zip(t.value.keys,t.value.values)
                            if k and ast.literal_eval(k)==member)
            return ast.literal_eval(t.value)
    raise ValueError((name,var))


def cell(s):
    if isinstance(s,(list,tuple,dict)):
        return json.dumps(s, ensure_ascii=False,separators=(',',':'))
    return str(s).strip().replace('\r','').replace('\n',r'\n')


def add(i,key,clip,origin,variant,form,question,extra,target,task,reference='',note=''):
    task = task if task.startswith('outputs/') else rel(i,task)
    reference = reference or task
    if not reference.startswith('outputs/'):
        reference = rel(i,reference)
    ALL.append([f'E{i:02}',*map(cell,[key,clip,origin,variant,form,question,extra,target,task,reference,note])])


def early():
    for i in (1,2):
        for r in read(i,'data/manifest.json'):
            text = ('Read the full eight-letter uppercase string.' if r['kind'] in ('word','code')
                    else 'How many red circles and blue squares are in the underlying image?')
            add(i,r['id'],r['id'],'constructed',r['kind'],'stem',text,'red,blue' if 'How many' in text else 'eight letters',
                r['answer'],'benchmark.py','data/manifest.json','Same cases in E01 and E02.')
    for p in ['data/manifest.json','control/data/manifest.json']:
        for r in read(3,p):
            text={'motion':'Which disk center crossed first?', 'code':'Read the full eight-letter uppercase code.',
                  'count':'Count the red circles and blue squares in the original image, each exactly once.'}[r['kind']]
            add(3,r['id'],r['scene'],'constructed',r['kind'],'stem',text,
                dict(frames=r['n'],copies=r['copies'],matched=r.get('matched','')),r['answer'],'protocol.py',p)
    for i in [4,5,6,7,8,10,11]:
        labels={r['id']:r for r in read(i,'labels.jsonl')}
        for t in read(i,'tasks.jsonl'):
            r=labels[t['id']]
            add(i,t['id'],r.get('key',r.get('filename')),r.get('source','NExT-QA')+' '+r.get('origin','original'),
                '/'.join(str(r.get(k,'')) for k in ['kind','relation','suite']).strip('/'),'saved',
                t['question'],t['options'],r.get('answer',r.get('target')),'tasks.jsonl','labels.jsonl')
    probes = {}
    for r in read(5,'decisions.csv'):
        if r['source'] != 'Probes':
            continue
        item=(r['key'],r['relation'],r['question'],r['options'],r['target'])
        assert probes.setdefault(r['id'],item)==item
    assert len(probes)==32
    for k,(key,direction,text,opts,label) in probes.items():
        add(5,k,key,'authored','paired '+direction,'saved',text,opts,label,'decisions.csv')
    for tier,folder in [('fixed',''),('moving','Challenge/')]:
        text=literal(9,folder+'protocol.py','question')
        truth={}
        for r in read(9,folder+'keys.jsonl'):
            truth[r['id']]=r['target']
            add(9,r['id'],r['scene'],'constructed',tier,'template',text,
                dict(reverse=r['reverse'],mask=r['pattern']),r['target'],folder+'protocol.py',folder+'keys.jsonl')
        for i in (10,11):
            for r in read(i,'synthetic_keys.jsonl'):
                k,item=r['id'].split('_',1)
                if k!=tier: continue
                assert truth[item]==r['target']
                add(i,r['id'],r['scene'],'E09 reuse',tier,'template',text,
                    dict(reverse=r['reverse'],mask=r['pattern']),r['target'],rel(9,folder+'protocol.py'),'synthetic_keys.jsonl')
    for r in read(11,'gap_keys.jsonl'):
        text='Which image is immediately '+r['relation'].upper()+' the reference in the first sheet?'
        assert (r['target']=='E') == (r['original']!=r['alternative'])
        add(11,r['id'],r['key'],r['source']+' authored','hidden neighbor','stem',text,
            dict(shots=r['options'],hidden_positions=r['hidden'],original=r['original'],alternative=r['alternative']),
            r['target'],'gap.py','gap_keys.jsonl','E means the visible evidence does not determine the answer.')
    direction={}
    for item in read(12,'direction_requests.jsonl'):
        question=item['prompt'].splitlines()[-3]
        assert '?' in question and direction.setdefault(item['id'],question)==question
    for r in read(12,'direction_labels.jsonl'):
        add(12,r['id'],r['key'],'constructed','direction '+r['kind'],'saved',direction[r['id']],
            r['choices'],r['target'],'direction_requests.jsonl','direction_labels.jsonl',
            'Separate row-order check on 64 schedules.')
    paired={r['id']:r for r in read(12,'paired_labels.jsonl')}
    for t in read(12,'paired_tasks.jsonl'):
        r=paired[t['id']]
        add(12,t['id'],r['key'],r['source']+' authored','screen '+r['relation'],'saved',t['question'],t['options'],
            r['target'],'paired_tasks.jsonl','paired_labels.jsonl',
            'Screening pool. Only five pairs entered the final timeline test. See the main 10 rows in E12.')
    for r in read(13,'stress_labels.jsonl'):
        add(13,r['id'],r['key'],'constructed log','stress '+r['kind'],'saved',r['question'],r['order'],
            r['target'],'stress_jobs.jsonl','stress_labels.jsonl','Name in saved key: '+str(r['answer']))
    for i in (12,13):
        for r in read(i,'labels.jsonl'):
            add(i,r['id'],r['key'],r.get('source','constructed log'),r['kind'],'saved',r['question'],
                r.get('choices',r.get('order')),r['target'],'requests.jsonl','labels.jsonl',
                ('Name in saved key: '+str(r['answer'])) if i==13 else 'See the request for the complete timeline and choices.')


def tracking():
    original={r['id']:r for r in read(14,'questions.json')}
    cases=read(14,'predictions.csv')
    for k,r in original.items():
        use=sorted({x['set'] for x in cases if x['id']==k})
        add(14,k,r['video_id'],'VSTAT '+r['video_source'],r['source_task'],'saved',r['question'],
            r['choices'],r['answer'],'questions.json',note='Recorded prediction sets: '+', '.join(use))
    panel={x['id'] for x in read(15,'requests.jsonl')}
    for r in read(15,'tracking.csv'):
        k=r['id']
        tag='development' if r['dev']=='1' else 'reader and tracker' if k in panel else 'tracker only'
        t=original[k]
        add(15,k,k,'VSTAT',tag,'saved',t['question'],t['choices'],r['gold'],
            rel(14,'questions.json'),'tracking.csv','Correct position, expressed as a name.')
    flashes={}
    for item in read(16,'evaluation_v2/test.json'):
        n=item['case']
        assert flashes.setdefault(n,item['windows'])==item['windows']
    for n,windows in flashes.items():
        for j,window in enumerate(windows):
            a,b=window[:2]
            add(16,f'{n}-{j+1}',n,'constructed','coverage','diagnostic','Did a selected frame land in this flash?',
                window,f'{a} through {b} inclusive','evaluation_v2/test.json',note='Coverage check only. No reader question.')
    for r in read(16,'sources.csv'):
        k=r['id']
        add(16,k,k,'VSTAT','workspace example','diagnostic','What moments did the sampler retain?',
            original[k]['question'] if k in original else '', 'coverage only','sources.csv','sources.csv',
            'Context only. Never count these as new question answering results.')
    intervals={}
    for r in read(16,'interval_check.csv'):
        fact={k:r[k]for k in ('group','source','start','end')}
        assert intervals.setdefault(r['key'],fact)==fact
    assert len(intervals)==23
    for k,d in intervals.items():
        add(16,k,d['group'],d['source'],'reference interval','diagnostic',
            'Did any selected frame fall in the agreed reference interval?',
            d,f"{d['start']} through {d['end']} inclusive",'interval_check.csv',
            note='Coverage only. E11 reference reused across four selectors and three budgets. No reader question.')
    for i in (17,18):
        gold=read(i,'gold.json')
        for k,r in read(i,'cases.json').items():
            label=gold.get(k,original[k])
            add(i,k,k,'VSTAT',r['split'],'saved',r['question'],label['choices'],label['answer'],
                'cases.json','gold.json' if k in gold else rel(14,'questions.json'))
    for k,t in read(18,'extra_gold.json').items():
        add(18,k,k,'VSTAT','supplemental tracking','saved',original[k]['question'],t['choices'],t['answer'],
            rel(14,'questions.json'),'extra_gold.json','Extra tracker check, not new reader calls.')
    for i in (19,23,24,25,26):
        labels=read(i,'labels.json')
        for k,t in read(i,'questions.json').items():
            r=labels[k]
            add(i,k,r['source'],'VSTAT' if i<25 else 'Perception Test',r['family'],'saved',t,r['choices'],
                r['answer'],'questions.json','labels.json','E19 and E23 overlap.' if i in (19,23) else '')
    for i in (20,21,22):
        for k,r in read(i,'labels.json').items():
            add(i,k,r['pair'],'superseded prototype' if i==20 else 'MuJoCo',
                r['query'],'saved',r['question'],r['choices'],r['answer'],'labels.json',
                note='No reader study. Do not score.' if i==20 else 'Variant '+str(r['variant']))


def training():
    for i in range(27,33):
        labels=read(i,'keys.json')
        for k,r in read(i,'questions.json').items():
            b=labels[k]
            add(i,k,b['source'],'Perception Test','published','saved',r['question'],b['original']['options'],
                b['answer'],'questions.json','keys.json','Source choices are in original order. Use displayed choices for the scored letter.')
        if i>=31:
            for k,r in read(i,'events.json').items():
                original=next(v for v in labels.values() if v['clip']==r['clip'])
                add(i,k,original['source'],'Perception Test intervals','authored '+r['direction'],'saved',
                    r['question'],r['options'],r['answer'],'events.json')
    for r in read(33,'answers.csv'):
        add(33,r['id'],r['video'],'TempCompass '+r['kind'],r['screen']+' '+r['task'],'saved',
            r['question'],[r[t] for t in 'ABCD' if r[t]],r['answer'],'questions.json','keys.json',
            'Reversed: '+r['reversed']+'. Screened cases are included in the full set.')


def stem(task,axis):
    name=('horizontal','vertical')[axis]
    side=(('leftmost','highest') if task=='opposite' else ('rightmost','lowest'))[axis]
    alt=('farther to the right','lower down')[axis]
    if task in ('direction','swapped'):
        return f'From the first frame to the last, which way does its visible center move on the {name} image axis?'
    if task=='axis':
        return f'To decide in which of the first and last frames the visible center is {side}, which image axis should you compare?'
    if task=='lookup':
        return f'Which of the two printed changes is the {name} change in pixels?'
    if task=='sign':
        return f'What is the sign of the printed {name} change?'
    if task=='rephrase_dir':
        return f'Compare the two ends of this clip. On the {name} image axis, where does its center finish relative to where it started?'
    if task=='rephrase_end':
        return f'Looking only at the two ends of this clip, when is the visible center {alt} on the screen?'
    assert task in ('endpoint','opposite','rename')
    return f'In which frame is its visible center {side} in the image? Compare the first and last frames only.'


def motion():
    for i in [34,35]:
        for r in read(i,'trials.csv'):
            task=r.get('task',r.get('form'))
            text=stem(task,'xy'.index(r['axis']))
            var='/'.join([r['id'],task,r['axis'],'reverse' if r['rev']in ('1','True') else 'forward'])
            add(i,r['j'],r.get('source',r['video']),'DAVIS 2017' if i==34 else 'YouTube-VOS 2019',
                var,'stem',text,dict(A=r['A'],B=r['B']),r.get('answer',r.get('truth')),
                'prepare.py' if i==34 else 'prompts.py','trials.csv')
    cases=read(36,'cases.csv')
    for r in cases:
        key=r['id']
        form='/'.join([r['task'],r['axis'],r['arm']])
        add(36,key,r['source'],'YouTube-VOS 2019',form,'stem',
            stem(r['task'],'xy'.index(r['axis'])),dict(requested=r['requested'],other=r['other']),r['truth'],
            'questions.py','cases.csv','Four letters. Default forward, default reverse, swapped forward, swapped reverse.')


def events():
    partial=literal(37,'questions.py','REQUEST')
    alternate=literal(37,'questions.py','OTHER')
    old=literal(38,'questions.py','WORDS')
    assert old==literal(39,'legacy.py','WORDS')
    new=literal(39,'questions.py','WORDS','new')
    for i in [37,38,39]:
        observed = {}
        if i!=37:
            for r in read(i,'events.csv'):
                observed[r['id'],r['event_id']]={t:int(r[t])for t in ('start','end','length','count')}
        for r in read(i,'inputs.json'):
            key,ev,n=r['id'],r['events'],r['frames']
            if key.startswith('D') and i==39:
                # The development clips were used only to copy named operations.
                fields={'start':'start time','end':'finish time','length':'duration','count':'count'}
                for field,op in product(fields,('min','max')):
                    phrase=('smaller ' if op=='min' else 'larger ')+fields[field]
                    add(39,key,key,'Perception Test intervals development','copy/'+field+'/'+op,'stem',
                        'The requested operation is given. Use the '+phrase+'.',
                        dict(pair=r['pair'],events=ev),phrase,'questions.py','dev.json',
                        'Supplied-operation copying only. Both word styles and the five calls share this instruction.')
                continue
            if i==37:
                variants=[(m,'reverse' in m,alternate if m=='paraphrase' else partial) for m in
                    ('forward','reverse','renamed','reverse_renamed','rows','letters','paraphrase','mentions','tie','tie_reverse')]
            else:
                variants=[(name,rev,words)for rev in (False,True) for name,words in
                          (old if i==38 else dict(**old,new=new)).items()]
            for mode,rev,requests in variants:
                tie=mode.startswith('tie')
                events=[dict(e) for e in ev]
                ids=r['tie' if tie else 'pair']
                if i==37:
                    a,b=ids
                    rename='id' if 'renamed' in mode else 'row' if mode=='rows' else 'letter' if mode=='letters' else None
                    if rename:
                        events[a][rename],events[b][rename]=events[b][rename],events[a][rename]
                    pair=[events[j]['id']for j in (ids[::-1] if mode=='mentions' else ids)]
                else:
                    pair=ids
                values={e['id']:measures(e,n,rev)for e in events}
                if i!=37 and not rev:
                    for k,v in values.items():
                        assert v==observed[key,k],(key,v,observed[key,k])
                facts=dict(pair=pair,events=[{**{k:v for k,v in e.items()if k!='spans'},
                    **{t:x for t,x in values[e['id']].items()if i!=37 or t!='end'}} for e in events])
                var=mode if i==37 else ('reverse' if rev else 'forward')+'/'+mode
                tag='development' if key.startswith('D') else 'test'
                for field,words in requests.items():
                    if tie and field!='count': continue
                    for op,text in zip(('min','max'), words,strict=True):
                        result=answer(values,pair,field,op)
                        assert tie==(result=='tie')
                        add(i,key,key,'Perception Test intervals '+tag,var+'/'+field+'/'+op,
                            'stem',text,facts,'X' if tie else result,'questions.py','inputs.json',
                            'Target is an event ID. X denotes a tie in E37. Correct rule is the final two parts of variant.')


def build():
    ALL.clear()
    early()
    tracking()
    training()
    motion()
    events()
    ALL.sort(key=lambda r:r[0])
    source={z for r in ALL for z in (r[-3],r[-2])}
    for f in source:
        assert (ROOT/f).is_file(),f
    assert not any('None' in (r[6],r[8]) or not r[6] or not r[8] for r in ALL)
    assert len({(r[0],r[1],r[4])for r in ALL})==len(ALL)
    stats=Counter(r[0]for r in ALL)
    assert len(stats)==39 and stats['E16']==171 and stats['E37']==7488 and stats['E38']==8192 and stats['E39']==7808
    dest=io.StringIO(newline='')
    w=csv.writer(dest,lineterminator='\n')
    w.writerow(COLS)
    w.writerows(ALL)
    print(len(ALL),'indexed tasks and presentations. Repeated cases are included.')
    print(', '.join(k+' '+str(v)for k,v in stats.items()))
    return dest.getvalue().encode('utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    file=ROOT/'evidence'/'questions.csv'
    result=build()
    if parser.parse_args().check:
        if file.read_bytes()!=result:
            raise SystemExit('Question index differs. Review the input documents first.')
    else:
        file.write_bytes(result)
