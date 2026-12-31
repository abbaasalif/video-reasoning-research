"""One sensitivity check on synthetic Sonnet verification calls that reached the original limit."""
from hosted import *
p=Path('long_sonnet.jsonl')
done={r['id'] for r in records(p)}
todo={r['id'] for r in records(Path('runs/sonnet.jsonl')) if r['arm']=='verify' and r['stop']=='max_tokens' and not r['output']}
os.environ['EXEC_SONNET_CAP']='6144'
jobs=[(r,[Path('cache',h+'.jpg').read_bytes() for h in r['hashes']]) for r in records(Path('requests.jsonl')) if r['id'] in todo-done]
execute('sonnet',p,jobs)
print(len(jobs))
