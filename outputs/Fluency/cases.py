"""Build an offline viewer index of every model reply with verified program and event scores."""
from pathlib import Path
from itertools import product
import json,zipfile,sys
from collections import Counter
from panel import work,read,load,table,sha,write
from score import evaluate
from questions import FIELDS,PLAYS,OPS,WORDS,facts,plan,build
from receive import read_records
from references import labeled,winner
ROOT=Path(__file__).resolve().parent
def compressed_str(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
def file_data(path,name,obj):
    path.write_bytes((name+'('+compressed_str(obj)+');\n').encode())
def view_code(row,stage):
    name=row['method']
    if stage=='extra':return [('extra',name)]
    if row['family']=='legacy':
        k,m=name.split('_')
        return [('restricted'if k=='first'else 'tie'if k=='last'else 'free',m)]
    return [('main',name)]
def compress(record,tag,r,source,stage):
    """Store exact responses, prefixes, truncation and option scores. Deduplicate shared prompt text."""
    prompts=[];ref={};slots=[]
    for row in record['rows']:
        key=row['prompt']
        if key not in ref:
            ref[key]=len(prompts);prompts.append(key)
        options=dict(zip(row['options'],row['scores']))
        assert row['slot']==len(slots)
        slots.append([ref[key],row['prefix'],row['reply'],row['stop'],row['tokens'],len(row['generated']),options or None])
    labels={p:labeled(source,r,p=='reverse')for p in PLAYS}
    tasks={}
    for row in evaluate(r,record,labels,source['cell']):
        if row['parser']!='main':continue
        for area,m in view_code(row,stage):
            key='/'.join([area,row['media'],row['play'],row['wording'],row['field'],row['op']])
            z=tasks.setdefault(key,{})
            assert m not in z
            indexes=list(map(int,row['slots'].split()))
            z[m]=[row['selected_field'],row['selected_op'],row['answer'],row['exact'],row['answer_ok'],row['reason'],indexes]
            if m=='conditional'and len(indexes)==2:
                prefix=record['rows'][indexes[-1]]['prefix']
                assert prefix.strip().endswith(('min','max','larger','smaller'))
    assert {j for d in tasks.values()for m,v in d.items()for j in v[-1]}.issubset(range(len(slots)))
    probes={}
    for row in record['rows']:
        media,play,w,q,o,style,part=row['key']
        if part in ('min','max','ask_min','ask_max','given_min','given_max','o_first'):
            area='legacy'if style=='legacy'else 'extra'if stage=='extra'else'main'
            key='/'.join((area,media,play,w,q,o))
            probes.setdefault(key,{})[part]=row['slot']
    return dict(prompts=prompts,replies=slots,results=tasks,probes=probes)
def record_files(stage,tag):
    folder=ROOT if stage=='main'else ROOT/'robust'
    yield from read_records('test',tag,folder/'raw'/'test'/tag)
def read_sample():
    with zipfile.ZipFile(work/'test'/'qwen'/'block00.zip')as z:return json.loads(z.read('F001.json'))
def run(preview=False):
    out=work/'preview'if preview else ROOT
    folder=out/'cases';folder.mkdir(exist_ok=True,parents=True)
    inputs=load('test.json');sel=load('selected.json')
    samples=load('samples.json')
    stream={('main','qwen'):iter([read_sample()])}if preview else {(stage,tag):record_files(stage,tag)for stage,tag in product(['main','extra'],['qwen','smol'])}
    kinds={stage:{tag:load((ROOT if stage=='main'else ROOT/'robust')/'selection.json')['chosen'][tag]for tag in ['qwen','smol']}for stage in sorted(set(key[0]for key in stream))}
    meta=dict(fields=FIELDS,styles=kinds,wordings=WORDS,items={},modes=list(stream),preview=preview)
    totals=Counter()
    for r in inputs[:1]if preview else inputs:
        k=r['id'];sc=sel[k];s=samples[k]
        meta['items'][k]=dict(source=sc['source'],frames=r['frames'],ids=r['pair'],events=r['events'],
           indices=s['indices'],donor=r['donor'],other_samples=samples[r['donor']]['indices'],camera=bool(sc['metadata']['is_camera_moving']),fps=s['fps'])
        if preview:
            import shutil
            (out/'sheets').mkdir(exist_ok=True)
            for j in [k,r['donor']]:shutil.copy2('sheets/'+j+'.jpg',out/'sheets'/(j+'.jpg'))
        one={'id':k}
        for (stage,tag),generator in stream.items():
            rec=next(generator);assert k==rec['id']
            payload=one[stage+'_'+tag]=compress(rec,tag,r,sc,stage)
            totals['generations']+=len(payload['replies'])
            totals['cases']+=len(payload['results'])
            totals['decisions']+=sum(len(x)for x in payload['results'].values())
            totals['unique_prompts_per_reader_recording']+=len(payload['prompts'])
        file_data(folder/(k+'.js'),'loadEvidence',one)
    if not preview:
        assert totals['generations']==506880
        assert all(next(g,None)is None for g in stream.values())
    file_data(folder/'index.js','loadIndex',meta)
    for fname in ['Explore.html','casebook.js','casebook.css']:
        if preview and (ROOT/fname).is_file():
            (out/fname).write_bytes((ROOT/fname).read_bytes())
    print('Case files',len(meta['items']),totals)
if __name__=='__main__':run('--preview'in sys.argv)
