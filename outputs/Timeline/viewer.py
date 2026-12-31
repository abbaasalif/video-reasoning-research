from score import *
def read(s):return list(csv.DictReader(open(s+'.csv',encoding='utf-8-sig')))
def render():
    jobs=defaultdict(dict)
    for r in data('requests')+data('lookup'):
        jobs[r['id']][r['arm']]=dict(prompt=r['prompt'],img=r['hashes'][0] if r['hashes'] else '')
    runs={}
    for pre,label in [('','First response'),('expanded_','Longer retry for cutoffs'),('fixed_','One-letter decoding')]:
        if Path(pre+'scores.csv').exists():
            v=read(pre+'decisions')
            runs[label]=dict(rows=[{k:r[k] for k in ['id','tag']+arms} for r in v],scores=read(pre+'scores'))
    if 'One-letter decoding' in runs:
        fx=runs['One-letter decoding']
        ex=runs['Longer retry for cutoffs']
        tags={r['tag'] for r in fx['rows']}
        main={n:[x for x in ex[n] if x['tag'] not in tags]+fx[n] for n in ['rows','scores']}
        runs={'Main comparison':main,**runs}
    bundle=dict(runs=runs,jobs=jobs,names=names,arms=arms,questions={x['id']:x for x in data('labels')},test=read('order_scores'))
    Path('Study.html').write_text(Path('template.html').read_text(encoding='utf-8-sig').replace('__DATA__',json.dumps(bundle).replace('</','<\\/')),encoding='utf8')
if __name__=='__main__':render()
