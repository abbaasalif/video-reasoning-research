from pathlib import Path
for f in ['indexer','bank']:
 p=Path(f+'.py');p.write_text(p.read_text().replace('work/tempo/index','work/reader/index'))
p=Path('sample.py')
x=p.read_text().replace('4511907','813722').replace("'Branch']","'Branch','Tempo']").replace("if p.parts[1]!='Tempo'","if p.parts[1]!='Reader'")
x=x[:x.index('    tags=')]+'''    import re
    chosen=[];counts={}
    for group in ['before','after','random']:
        def accept(q):
            return group=='random' or (re.search(r'\\b'+group+r'\\b',q['question'].lower()) and ('after' if group=='before' else 'before') not in q['question'].lower())
        eligible=[k for k in pool if k not in chosen and any(map(accept,pool[k]))]
        counts[group]=len(eligible)
        n=32 if group=='random' else 16
        print(group,len(eligible),flush=True)
        assert len(eligible)>=n
        for k in eligible[:n]:
            chosen.append(k)
            first=next(q for q in pool[k] if accept(q))
            pool[k]=[first,next(q for q in pool[k] if q!=first)]
    for j,k in enumerate(chosen):
'''+x[x.index("        key='v"):]
p.write_text(x.replace("'random'if j<32 else'temporal'","'before' if j<16 else 'after' if j<32 else 'random'").replace('eligible=len(pool)','counts=counts,eligible=len(pool)'))
