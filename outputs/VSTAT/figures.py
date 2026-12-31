from prepare import *
from hosted import execute
def build():
    r=next(x for x in rows if x['id']=='dice-0001')
    j=make(r)
    j['arm']='figure9'
    log=next(x['events'] for x in records(Path('solver.jsonl')) if x['id']==r['id'])
    tilt=dict(id='fig11',choices=[],question='Where does the ball finish? Give the corner number.')
    tasks=[j,task(r,'figure9log','Use these automatic visual measurements as given. '+log),task(tilt,'figure11','A covered box has corners 1 top left, 2 top right, 3 bottom right and 4 bottom left. The ball starts at corner 2. The downhill directions are down, left, down, up, right, down. Each tilt takes the ball all the way to that edge.')]
    Path('examples.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in tasks))
if __name__=='__main__':
    if len(sys.argv)==1:build()
    else:
        t=sys.argv[1]
        path=Path('examples',t+'.jsonl')
        done={j['arm'] for j in records(path)}
        execute(t,path,[(j,[Path('cache',h+'.jpg').read_bytes() for h in j['hashes']]) for j in records(Path('examples.jsonl')) if j['arm'] not in done],extended=True)
