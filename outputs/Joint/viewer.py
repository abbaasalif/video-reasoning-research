from score import *
rows=list(csv.DictReader(open('answers.csv',encoding='utf8')))
test={x['video']:dict(f=x['frames'],fps=x['fps'])for x in load('test.json')}
for r in rows:
    if r['reversed']=='True':continue
    for m in models:r[m+'_ok']=r[m+'_ok']=='True'
    if r['kind']=='paired':
        t=rows[int(r['id'][1:])+1]
        assert t['video']==r['video'] and t['reversed']=='True'
        r['back']={m:t[m] for m in models+['answer']}
    else:r['back']=None
data=json.dumps(dict(rows=[r for r in rows if r['reversed']=='False'],test=test)).replace('<','\\u003c')
Path('Explore.html').write_text(Path('view.tpl').read_text(encoding='utf-8-sig').replace('__DATA__',data),encoding='utf8')
