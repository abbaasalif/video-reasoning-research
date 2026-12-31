"""Verify the entire question matrix and lock input hashes without inference."""
import itertools,hashlib,ast,re,json,sys,collections
from pathlib import Path
from questions import blocks,prompt,versions,DUAL,PLAN
sys.path.insert(0,str(Path('../Motion').resolve()))
from prompts import stimulus as e35
def read(k):return json.loads(Path(k).read_bytes())
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def check():
    assert not Path('predictions.jsonl').exists() and not Path('runtime.json').exists()
    movies=read('inputs.json')
    labels=read('labels.json')
    panel=read('panel_checks.json')
    assert len(movies)==len(labels)==panel['videos']==160
    assert panel['raw_mask_checks']==2400 and panel['outline_inside']==160
    assert (panel['min_axis_motion_pixels']>=9.6 and panel['min_fingerprint_distance']>.18)
    for path,h in read('assets.json').items():assert digest(path)==h
    for k,h in read('../Motion/preflight.json')['hashes'].items():
        if k in ['prompts.py','protocol.md','review.csv','eligibility.csv','source.json','historical.npz']:
            assert digest(Path('../Motion')/k)==h
    seen=set();counts=collections.Counter();legacy=0;total=0;sample=[]
    for movie in movies:
        key=movie['id'];ends=movie['ends']
        g=labels[key];vec=g['delta']
        assert ends==[g['centers'][0],g['centers'][-1]]
        assert all(abs(ends[1][u]-ends[0][u]-vec[u])<1e-9 for u in (0,1))
        assert digest('sheets/'+key+'.jpg')==movie['sheet']
        for axis,q,a in blocks():
            for swap,rev in versions():
                text=prompt(ends,axis,q,a,swap,rev)
                uid=(key,axis,q,a,swap,rev)
                assert uid not in seen and text.endswith('\nReply with only A or B.')
                seen.add(uid);total+=1
                flip=text.split('\nA. ')[0]
                matches=re.findall(r'^([AB])\. (.+)$',text,re.MULTILINE)
                assert len(matches)==2 and matches[0][1]!=matches[1][1]
                alt=prompt(ends,axis,q,a,1-swap,rev)
                assert alt.split('\nA. ')[0]==flip
                assert [m[1]for m in re.findall(r'^([AB])\. (.+)$',alt,re.MULTILINE)]==[m[1]for m in matches][::-1]
                assert ('These 15 frames'in text)==(not a.startswith('text_'))
                if q in ('direction','endpoint') and a in ('image','xy','xy_both','text_xy'):
                    old=dict(image='image',xy='exact',xy_both='wrong',text_xy='text_exact')[a]
                    legacy+=1
                    assert text==e35(dict(axis=axis,form=q,arm=old,order=swap,rev=rev),{'exact':vec})
                kind=a.removeprefix('text_')
                if kind in DUAL:
                    numbers=re.findall(r'(horizontal|vertical) ([+-]\d+\.\d{3})',flip,re.I)
                    assert len(numbers)==2 and [z[0].lower()[0]for z in numbers]==(['h','v']if kind.startswith('xy')else['v','h'])
                    for name,v in numbers:
                        u=int(name.lower()=='vertical')
                        invert=kind.endswith('_both')or kind.endswith('_target'if u==axis else'_other')
                        assert abs(float(v)-vec[u]*(-1 if rev^int(invert)else 1))<.000501
                    if q=='lookup':assert sorted([r[1]for r in matches])==sorted([v for n,v in numbers])
                if kind in ('single','bare','explicit'):
                    value=re.findall(r'[+-]\d+\.\d{3}',flip);assert len(value)==1
                    assert abs(float(value[0])-(-1 if rev else 1)*vec[axis])<.000501
                counts['text'if a.startswith('text_')else'images']+=1
                if key=='A001' and axis==1 and rev==swap==0:sample.append(dict(question=q,arm=a,stimulus=text))
    assert len(seen)==total==94720 and counts=={'images':74240,'text':20480}
    assert legacy==10240 and len(sample)==74
    files='protocol.md questions.py reader.py inputs.json labels.json sources.csv assets.json panel.py material.py verify_panel.py preflight.py overlap.py panel_checks.json screening.csv candidates.csv eligible.csv review.json similarities.csv selected.npz prior.npz'.split()
    for k in ['corpus.py','prepare.py','history.py','prompts.py','source.json','eligibility.csv','review.csv','historical.npz']:
        files.append('../Motion/'+k)
    for k in files:
        if k.endswith('.py'):ast.parse(Path(k).read_text(encoding='utf-8-sig'))
    hashes={k:digest(k)for k in files}
    result=dict(passed=True,expected=total,recordings=len(movies),counts=dict(counts),blocks=total//4,
                template_pairs_checked=legacy,question_conditions={k:len(v)for k,v in PLAN.items()},hashes=hashes)
    Path('examples.json').write_text(json.dumps(sample,indent=1),encoding='utf8')
    Path('preflight.json').write_text(json.dumps(result,indent=1),encoding='utf8')
    print('Preflight passed',total,counts,legacy,'prompts match E35 templates')
if __name__=='__main__':check()
