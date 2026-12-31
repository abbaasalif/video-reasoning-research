from score import *
pairs=list(csv.DictReader(open('pairs.csv',encoding='utf8')))
metrics=list(csv.DictReader(open('object_summary.csv',encoding='utf8')))
seqs={r['seq']:r for r in load('clips.json')}
path=load('coordinates.json')
prompts={x['id']:[q['text'].splitlines()[0]for q in x['q'][::2]] for x in load('movies.json')}
data=[]
for m in metrics:
    k=m['id']
    p=[r for r in pairs if r['id']==k];assert len(p)==3
    data.append(dict(id=k,seq=m['video'],metrics=m,positions=path[k],frames=seqs[m['video']]['frames'],q=prompts[k],pairs=p))
Path('Explore.html').write_text(Path('view.tpl').read_text(encoding='utf-8-sig').replace('__DATA__',json.dumps(data).replace('<','\\u003c')),encoding='utf8')
