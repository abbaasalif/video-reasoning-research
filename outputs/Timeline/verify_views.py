from hosted import execute
from trial import *
import csv
def rows():return list(csv.DictReader(open('scenes.psv',encoding='utf-8-sig'),delimiter='|'))
def jobs(tag):
    q=[]
    for row in rows():
        k=row['key']
        data=Path('review',k+'.jpg').read_bytes()
        for field in ['earlier','pivot','later']:
            phrase=row[field]
            prompt=('Identify all views showing this description.' if tag=='claude' else 'Independently locate the described view in a sequence of stills.')+' The sheet has 32 numbered thumbnails in row order. Description: '+phrase+'. Report the earliest and latest matching sample numbers, even if non-contiguous. If only one matches, repeat its number. Mark clear only for convincing visual evidence, partial if ambiguous, absent if none. Reply ONLY with two integers and quality, e.g. 5 6 clear or 0 0 absent.'
            q.append((dict(id=k+'-'+field,key=k,arm='blind',hashes=[hashlib.sha256(data).hexdigest()],prompt=prompt),[data]))
    random.Random(tag).shuffle(q)
    return q
if __name__=='__main__':
    tag=sys.argv[1]
    path=Path('checks',tag+'.jsonl')
    done={r['id'] for r in records(path)}
    execute(tag,path,[x for x in jobs(tag) if x[0]['id'] not in done][:int(sys.argv[2]) or None])
