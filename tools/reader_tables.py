"""Extract file coverage and descriptive paired counts from saved decisions."""
import argparse
import csv
from collections import Counter, defaultdict
from io import StringIO
from build_paper import FOLDERS, ROOT

FILES = {
 **{i:'predictions.csv' for i in [1,2,3,4,14,15]},
 **{i:'decisions.csv' for i in [5,6,7,8,13]},
 9:'Challenge/decisions.csv',10:'control_decisions.csv',11:'search_decisions.csv',
 12:'main_decisions.csv',16:'evaluation_v2/test.json',20:'README.md',
 **{i:'trials.csv' for i in [17,18,19,21,*range(23,31)]},
 22:'../Transfer/race_diagnostic.csv',31:'items.csv',32:'items.csv',33:'answers.csv',
 34:'trials.csv',35:'trials.csv',36:'cases.csv',37:'questions.csv',
 38:'pairs.csv',39:'primary.csv'}
NAMES=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',
           gemini='Flash-Lite',neon='Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',
           qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2',muse='Muse Glimmer')
ARMS={27:'active',28:'active',29:'simulation',30:'adapter'}
CHECKS={27:(382,387,34,29,640),28:(489,487,49,51,768),29:(706,703,57,60,1152),30:(805,801,65,69,1536)}

def make(check):
    def write(name,b):
        f=ROOT/name
        if check:
            if f.read_bytes()!=b:raise ValueError('File has changed: '+name)
        else:f.write_bytes(b)
    def stream(items):
        fh=StringIO(newline='')
        csv.writer(fh,lineterminator='\n').writerows(items)
        return fh.getvalue().encode('utf8')
    coverage=[['study','evidence_file','rows','reader_field','tags_or_scope','unit_note']]
    counts=[['study','tag','method','uniform','tested','fixes','losses','n','source']]
    table={}
    for i in range(1,40):
        f=(ROOT/'outputs'/FOLDERS[i]/FILES[i]).resolve()
        path=f.relative_to(ROOT).as_posix()
        if i in (16,20):
            assert f.is_file()
            coverage.append([f'E{i:02}',path,'','','sampling' if i==16 else 'prototype','No reader panel in this file'])
            continue
        with f.open(encoding='utf-8-sig',newline='')as fd:
            d=list(csv.DictReader(fd))
        field={1:'run',11:'tag',12:'tag',13:'tag',14:'system',15:'tag',21:'tag',39:'reader'}.get(i,'model')
        if 31<=i<=38:
            field=''
            labels='qwen3'
        else:
            labels=' '.join(sorted({r[field] for r in d}))
        note={1:'Run names can include interface controls',7:'native is a Qwen4 input condition',
              8:'native is a Qwen4 input condition',9:'Moving test, includes partial records',
              14:'state is the task-specific program',22:'Race table stored with the following study',
              27:'Ten complete readers only',28:'Completed edition',
              39:'Four primary contrasts, see scores.csv for breakdowns'}.get(i,'Rows in the named file, not independent trials')
        coverage.append([f'E{i:02}',path,len(d),field,labels,note])
        if i not in ARMS:continue
        pairs=defaultdict(dict)
        label,reply,ok=('gold','prediction','correct')if i==27 else ('key','answer','ok' if i==28 else 'correct')
        for row in d:
            arm=row['arm']
            if arm not in ('uniform',ARMS[i]):continue
            key=row['model'],row['source'],row['id']
            assert arm not in pairs[key]
            assert len(set(map(int,row['frames'].split())))==16
            assert int(row[ok])==int(row[label]==row[reply])
            pairs[key][arm]=int(row[ok])
        assert set(k[0] for k in pairs)==set(NAMES)-({'gemini','neon'} if i==27 else set())
        data=[]
        for tag in NAMES:
            obs=Counter((v['uniform'],v[ARMS[i]])for k,v in pairs.items() if k[0]==tag)
            if not obs:continue
            fixed,lost,both=obs[0,1],obs[1,0],obs[1,1]
            rec=(both+lost,both+fixed,fixed,lost,sum(obs.values()))
            data.append(rec)
            assert rec[-1]=={27:64,28:64,29:96,30:128}[i]
            table[i,tag]=rec
            counts.append([f'E{i:02}',tag,ARMS[i],*rec,path])
        assert tuple(map(sum,zip(*data)))==CHECKS[i]
    tex=[]
    for tag,name in NAMES.items():
        vals=[]
        for i in ARMS:
            if (i,tag) not in table: vals.append('--');continue
            a,b=table[i,tag][:2]
            vals.append(f'{a} to {b}')
        tex.append(' & '.join([name,*vals])+r'\\')
        print(name,', '.join(vals))
    write('evidence/reader-files.csv',stream(coverage))
    write('evidence/reader-changes.csv',stream(counts))
    write('paper/reader-changes.tex',('\\newcommand{\\readerrows}{%\n'+'\n'.join(tex)+'%\n}\n').encode('utf8'))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    make(parser.parse_args().check)
