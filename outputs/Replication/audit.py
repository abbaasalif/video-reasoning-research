"""Integrity checks and usage totals for archived logs. Run after score.py."""
from score import *
from collections import Counter
def load(tag):
    return list(map(json.loads,Path(tag+'.jsonl').read_text().splitlines()))
def main():
    usage=[]
    for tag in ['gpt','programs','actions','functions','reasoning','claude','claude_low']:
        rows=load(tag)
        blocks=[u for x in rows for u in (x['usage'] if isinstance(x['usage'],list) else [x['usage']])]
        usage.append(dict(log=tag,results=len(rows),calls=len(blocks),input_tokens=sum(u['input_tokens'] for u in blocks),output_tokens=sum(u['output_tokens'] for u in blocks)))
    save('usage',usage)
    pred=list(csv.DictReader(open('predictions.csv',encoding='utf-8-sig')))
    assert {x['id']:x['prompt'] for x in load('gpt') if x['arm']=='video'}=={x['id']:x['prompt'] for x in load('reasoning')}
    assert len({(x['run'],x['id'],x['arm']) for x in pred})==len(pred)
    for s in ['matched2','matched3','functions']:
        data=load(s)
        for r in items():
            p=[x for x in data if x['id']==r['id'] and (s!='functions' or x['arm'].endswith('equal'))]
            assert len(p)==2 and p[0]['prompt']==p[1]['prompt']
            if s!='functions':
                assert p[0]['tokens']==p[1]['tokens']
            else:
                for x in p:
                    if x['tool']=='FUSE':assert x['tool_result']==r['sha256']
                    if x['tool']=='COMPONENTS':assert x['tool_result']==r['answer']
    for r in items():
        f=inputs(r,'video')
        clip=cv.VideoCapture(str(root/r['id']/'clip.avi'))
        assert all(np.array_equal(clip.read()[1],x) for x in f)
        assert not clip.read()[0]
        clip.release()
        assert all(hashlib.sha256(recover(p).tobytes()).hexdigest()==r['sha256'] for p in itertools.permutations(f))
    for group in ['gpt','claude','gemini_web','qwen','qwen3']:
        for arm in ['whole','grid','video','opencv']:
            assert sum(1 for x in pred if x['run']==group and x['arm']==arm)==32,(group,arm)
    print(len(pred),'predictions verified. All primary arms have 32 unique IDs.')
if __name__=='__main__':main()
