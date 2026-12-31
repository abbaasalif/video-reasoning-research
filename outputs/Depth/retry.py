"""Optional longer output sensitivity only. No correctness information is read."""
from hosted import execute
from trial import *
def retry(tag):
    dest=Path('retries',tag+'.jsonl')
    done={r['id'] for r in records(dest)}
    old=[r for folder in ['runs','stress'] for r in records(Path(folder,tag+'.jsonl'))]
    missed={r['id'] for r in old if r['stop'] in ('MAX_TOKENS','max_tokens','incomplete')}-done
    jobs=[(r,[]) for name in ('requests','stress_jobs') for r in records(Path(name+'.jsonl')) if r['id'] in missed]
    print(tag,'retry cutoffs',len(jobs))
    execute(tag,dest,jobs,extended='retry')
if __name__=='__main__':retry(sys.argv[1])
