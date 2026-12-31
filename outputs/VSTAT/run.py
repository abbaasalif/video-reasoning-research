from solve import *
from hands import det
def run():
    byid={r['id']:r for r in rows}
    tasks=[j for j in records(Path('requests.jsonl')) if j['arm']=='direct']
    assert len(tasks)==24
    results=[]
    Path('tracks').mkdir(exist_ok=True)
    jobs=tasks.copy()
    for j in tasks:
        r=byid[j['id']];k=r['source_task']
        if k=='shell_game':
            m=[det(f) for h in j['hashes'] for row in np.vsplit(cv.imread('cache/'+h+'.jpg'),4) for f in np.hsplit(row,5)]
        else:m=sparse(j,k)
        for arm,obs in [('matched',m),('dense',json.loads(Path('measure',r['id']+'.json').read_text()))]:
            a,msg,c=solve(r,obs)
            Path('tracks',r['id']+'-'+arm+'.json').write_text(json.dumps(c))
            jobs.append(task(r,arm,'Use these automatic visual measurements as given. '+msg))
            results.append(dict(id=r['id'],arm=arm,pred=a,steps=len(obs),events=msg))
        if k=='dice':
            jobs.append(task(r,'rules','The three contact sheets give 60 frames in chronological order, 5 columns by 4 rows per sheet, read row-wise. Opposite faces are Red/Pink, Green/White and Blue/Yellow. Inspect the top face at each stop, infer its opposite and count separate runs.'))
            jobs[-1]['hashes']=j['hashes']
        jobs.append(task(r,'blind','No video or observations are available. Make your best guess using the question alone.'))
    assert len(jobs)==102
    Path('requests.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in jobs))
    for r in rows:
        if subset(r):continue
        path=Path('measure',r['id']+'.json')
        if not path.is_file():continue
        m=json.loads(path.read_text())
        a,msg,c=solve(r,m)
        Path('tracks',r['id']+'-dense.json').write_text(json.dumps(c))
        results.append(dict(id=r['id'],arm='dense',pred=a,steps=len(m),events=msg))
    Path('solver.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in results))
    print(len(results))
if __name__=='__main__':run()
