from hosted import *
if __name__=='__main__':
    tag=sys.argv[1];out=Path('followup',tag+'.jsonl')
    done={r['id'] for r in records(out)}
    execute(tag,out,[(r,[Path('cache',h+'.jpg').read_bytes() for h in r['hashes']]) for r in records(Path('extra.jsonl')) if r['id'] not in done])
