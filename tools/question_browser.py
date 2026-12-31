"""Make the offline question browser from the CSV, tagged studies and saved E39 rulings."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import gzip
import json
from pathlib import Path
from build_paper import ROOT, parse_studies
from question_bank import COLS

E = ROOT / 'evidence'
DATA = ROOT / 'outputs/Fluency/trials.csv.gz'
ARMS = [(m,h) for m in ('qwen','smol') for h in ('independent','conditional')]
NAMES = ['Qwen3-VL 2B', 'SmolVLM2 2.2B']
HEAD = ['separate','prefix']


def decisions():
    answers=defaultdict(dict)
    # Only the test condition described on the primary E39 page. Exclude alternate
    # parsers, copy controls, the later English format and evidence substitutions.
    with gzip.open(DATA,'rt',encoding='utf-8-sig',newline='') as stream:
        rows=csv.reader(stream)
        names=next(rows)
        indexes={name:i for i,name in enumerate(names)}
        needles=dict(media='matched',family='natural',parser='main')
        tests=tuple((indexes[name],value)for name,value in needles.items())
        mi,wi=indexes['method'],indexes['wording']
        for values in rows:
            if values[mi] not in ('independent','conditional') or values[wi] not in ('short','alternate','new'):
                continue
            if any(values[idx]!=value for idx,value in tests):
                continue
            row=dict(zip(names,values,strict=True))
            variant='/'.join(row[k] for k in ('play','wording','field','op'))
            key=(row['id'],variant)
            arm=ARMS.index((row['reader'],row['method']))
            assert arm not in answers[key]
            # Retain the exact scored meaning and interruption reason without
            # inventing an unobserved rule for an unusable reply.
            answers[key][arm]=[row[k] for k in ('selected_field','selected_op','answer','reason','expected','valid','exact','answer_ok')]
    assert len(answers)==7680
    assert all(len(v)==4 for v in answers.values())
    return answers


def validate(row,facts,rules):
    title=row['variant'].split('/')
    field,op=title[-2:]
    events={e['id']:e for e in facts['events']}
    a,b=facts['pair']
    def pick(col,how):
        x,y=events[a][col],events[b][col]
        assert x!=y
        return a if (x<y)==(how=='min')else b
    assert pick(field,op)==row['expected']
    for arm in range(4):
        q,o,answer,reason,winner,valid,exact,correct=rules[arm]
        assert winner==row['expected']
        if valid=='1':
            assert reason=='valid'and answer==pick(q,o)
            assert (q==field and op==o)==(exact=='1')
        else:
            assert exact=='0'and correct=='0' and answer=='INVALID'
        assert (answer==winner)==(correct=='1')


def build():
    # Dictionary encoding keeps repeated facts, source paths and question texts
    # in the document once. No local server or network fetch is required.
    pool=[]
    ids={}
    def intern(value):
        if value not in ids:
            ids[value]=len(pool)
            pool.append(value)
        return ids[value]
    predicted=decisions()
    stats=Counter()
    table=[]
    scored={}
    pair_checks=defaultdict(dict)
    with (E/'questions.csv').open(encoding='utf8',newline='') as f:
        questions=csv.DictReader(f)
        assert questions.fieldnames==COLS
        for i,r in enumerate(questions):
            table.append([intern(r[k])for k in COLS])
            stats[r['study']]+=1
            if r['study']!='E39' or r['case'].startswith('D'):continue
            key=(r['case'],r['variant'])
            rules=predicted.pop(key)
            validate(r,json.loads(r['choices_or_facts']),rules)
            scored[i]=[[intern(z)for z in rules[j][:4]]for j in range(4)]
            play,word,field,op=r['variant'].split('/')
            if field=='start':
                for j in range(4):
                    pair_checks[j,r['case'],play,word][op]=[int(q)for q in rules[j][-2:]]
    assert not predicted and len(table)==56828 and len(stats)==39
    for j in range(4):
        pairs=[v for k,v in pair_checks.items() if k[0]==j]
        assert len(pairs)==960 and all(set(v)=={'min','max'} for v in pairs)
        exact,answer=(sum(v['min'][i]*v['max'][i]for v in pairs)for i in [0,1])
        assert (exact,answer)==(0,[171,193,92,0][j])
    docs={}
    for s in parse_studies():
        docs[s['code']]=[s['title'],s['source'],stats[s['code']],s['intro']]
    data=dict(studies=docs,cols=COLS,pool=pool,rows=table,scored=scored,
              readers=NAMES,methods=HEAD)
    content=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    assert json.loads(content)['rows']==table
    tpl=Path(__file__).with_name('question_browser.html.in').read_text(encoding='utf8')
    assert tpl.count('@@STUDY_DATA@@')==1
    return tpl.replace('@@STUDY_DATA@@',content).encode('utf8')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    options=ap.parse_args()
    result=build()
    path=E/'Questions.html'
    if options.check:
        if path.read_bytes()!=result:
            raise SystemExit('The saved question browser differs from the checked records.')
    else:
        path.write_bytes(result)
    print('OK. 56,828 indexed presentations, 30,720 primary E39 decisions and four start-pair totals.')
