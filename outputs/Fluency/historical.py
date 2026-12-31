"""Standardize already released E38 estimates to E39 rank frequencies before new inference."""
from panel import read,load,write,table,sha,Path,Counter
from collections import defaultdict
def run():
    path=Path('../Operators')
    cells={r['id']:r['cell']for r in read(path/'sources.csv')}
    weights=load('census.json')['retained']
    assert len(cells)==256 and set(Counter(cells.values()).values())=={32}
    summaries=defaultdict(lambda:defaultdict(list))
    for t in read(path/'word_traces.csv'):
        if t['field']!='start' or t['order']!='o_first' or t['path'] not in ('independent','second_only'):continue
        for y in ('exact','answer_ok'):
            summaries[t['tie'],t['path'],y][t['id']].append(int(t[y]))
    strata=[];stats=[]
    for (tie,method,y),r in sorted(summaries.items()):
        for strict in (False,True):
            assert len(r)==256 and set(map(len,r.values()))=={4}
            v={k:min(t)if strict else sum(t)/4 for k,t in r.items()}
            rates={s:sum(a for k,a in v.items()if cells[k]==s)/32 for s in weights}
            for s,z in rates.items():
                strata.append(dict(tie=tie,method=method,endpoint=y,strict=int(strict),stratum=s,recordings=32,pass_rate=z))
            stats.append(dict(tie=tie,method=method,endpoint=y,strict=int(strict),e38_mean_pct=100*sum(v.values())/256,
                  e39_weights_pct=100*sum(rates[s]*n for s,n in weights.items())/160))
    table('historical_cells.csv',strata);table('historical.csv',stats)
    write('historical_source.json',{str(x.name):sha(x.read_bytes())for x in (path/'sources.csv',path/'word_traces.csv',Path('census.json'))})
    for r in stats:
        if r['tie']=='first':print(r)
if __name__=='__main__':run()
