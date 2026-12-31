from tracker import *
def ablate(k):
    r=json.loads(Path('measure',k+'.json').read_text())
    d=np.array(r['det'],float);R=real(k)
    if R:d=combine(k,d)[34:]
    p,h,c=sweep(d,R,beam=1)
    return order(p[0,-1]).tolist()
if __name__=='__main__':
    path=Path('ablation.jsonl')
    done={r['id'] for r in records(path)}
    for k in keys:
        if k in done:continue
        while not Path('measure',k+'.json').exists():time.sleep(5)
        a=ablate(k);append(path,dict(id=k,greedy=a))
