"""Independent check against the raw next-token scores and the released evidence.
Does not import the scorer, its question generator or the paired statistics module.
"""
import csv,json,hashlib,itertools,math,re,zipfile
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
import numpy as np
from PIL import Image
def sha(name):
    h=hashlib.sha256()
    with open(name,'rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def get(name):return json.loads(Path(name).read_bytes())
def csvrows(name):
    with open(name,encoding='utf-8-sig',newline='')as f:yield from csv.DictReader(f)
def key(row):return tuple(row[k]for k in ('id','axis','task','arm'))
def export(path,records):
    with open(path,'w',newline='',encoding='utf8')as f:
        w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
def check_inputs():
    pre=get('preflight.json')
    assert pre['passed']and pre['expected']==94720 and pre['blocks']==23680 and pre['template_pairs_checked']==10240
    for path,h in {**pre['hashes'],**get('assets.json')}.items():assert sha(path)==h,path
    labels=get('labels.json')
    census=list(csvrows('sources.csv'))
    previous={p['source']for p in csvrows('../Motion/review.csv')}
    assert len(previous)==252 and len(labels)==len(census)==len({c['source']for c in census})==160
    assert not previous.intersection({p['source']for p in csvrows('candidates.csv')})
    assert len(list(csvrows('eligible.csv')))==702
    assert set(Counter(r['cell']for r in census).values())=={20}
    assert {r['id']for r in census}==set(labels)
    assert len(get('assets.json'))==320
    prior=np.load('prior.npz');review=np.load('selected.npz')
    block=prior['codes'];current=review['fp'];seen=set(prior['exact']);names=review['names']
    assert len(block)==1677 and len(seen)==5130
    gaps=[];deltas=[];distances=[];count=0;sheetset=set()
    inputs={r['id']:r for r in get('inputs.json')}
    for idx,row in enumerate(census):
        i=row['id'];g=labels[i]
        assert g['source']==row['source']==names[idx]
        assert inputs[i]=={'id':i,'sheet':g['sheet'],'ends':[g['centers'][0],g['centers'][-1]]}
        assert row['sha256']==sha('sheets/'+i+'.jpg')==g['sheet']and g['sheet']not in sheetset
        sheetset.add(g['sheet'])
        with Image.open('sheets/'+i+'.jpg')as im:assert im.size==(960,384)
        assert len(g['frames'])==len(set(g['frames']))==len(g['hashes'])==15 and g['frames']==sorted(g['frames'])
        assert not seen.intersection(g['hashes']);seen.update(g['hashes'])
        fp=current[idx];old=np.concatenate([block,current[:idx]])
        best=min((old!=v).reshape(len(old),-1).mean(1).min()for v in (fp,fp[::-1]))
        assert best>.18
        distances.append(float(best))
        src=np.array(g['centers'])
        small=np.load('masks/'+i+'.npz')['ids']==g['target']
        assert small.shape==(15,128,192)and small.any(axis=(1,2)).all()
        x,y=g['anchor'];yy,xx=np.mgrid[:128,:192]
        assert small[7][(xx-x)**2+(yy-y)**2<=16].all()
        approx=np.asarray([np.mean(np.argwhere(m),axis=0)[::-1]for m in small])
        gaps.extend(abs(src-approx).flatten().tolist())
        v=src[-1]-src[0];w=approx[-1]-approx[0]
        assert (v*w>0).all()and (abs(v)>=9.6).all()
        assert np.max(abs(v-g['delta']))<1e-10 and np.max(abs(v-[float(row['dx']),float(row['dy'])]))<1e-10
        assert len({format(abs(n),'.3f')for n in v})==2
        cell='LR'[int(v[0]>0)]+'UD'[int(v[1]>0)]+'xy'[int(abs(v[1])>abs(v[0]))]
        assert cell==g['cell']==row['cell']
        deltas.extend(abs(w).tolist());count+=len(w)
    panel=get('panel_checks.json')
    assert abs(min(distances)-panel['min_fingerprint_distance'])<1e-9 and panel['raw_mask_checks']==2400
    return dict(videos=len(labels),small_mask_sign_agreement=count,minimum_resized_motion=min(deltas),
        median_abs_resized_coordinate_error=float(np.median(gaps)),maximum_abs_resized_coordinate_error=max(gaps),
        prior_banks=len(block),minimum_fingerprint_distance=min(distances),prior_source_overlap=0)
def correct_word(r,g):
    c=g['centers'];t=r['task'];axis=r['axis'];rev=r['rev'];arm=r['arm'].removeprefix('text_')
    start,finish=(c[-1],c[0])if rev else(c[0],c[-1])
    x,y=[b-a for a,b in zip(start,finish)];disp=(x,y)[axis]
    want='vertical' if axis else 'horizontal'
    word=('down'if y>0 else'up')if axis else('right'if x>0 else'left')
    sign='positive'if disp>0 else'negative'
    text=r['prompt'];prefix=text.split('\nA. ')[0]
    if arm[:2]in ('xy','yx'):
        values=re.findall(r'(horizontal|vertical) ([+-][\d.]+\d)',prefix,re.I)
        assert len(values)==2
        assert ''.join('x'if name.lower()=='horizontal'else'y'for name,num in values)==arm[:2]
        for name,val in values:
            k=int(name.lower()=='vertical')
            flip=arm.endswith('_both')or (arm.endswith('_other')and k!=axis)or(arm.endswith('_target')and k==axis)
            assert val==format((-1 if flip else 1)*(x,y)[k],'+.3f')
    elif arm in ('single','bare','explicit'):
        assert re.findall(r'([+-]\d+\.\d+)',prefix)==[format(disp,'+.3f')]
    elif arm=='positions':
        assert f'[{start[axis]:.3f}, {finish[axis]:.3f}]' in prefix
    elif arm=='polarity':assert want.capitalize()+' '+sign+'.' in prefix
    elif arm in ('word','word_gloss'):assert 'moved '+word+' on the '+want+' image axis' in prefix
    else:assert arm=='image'
    if t=='axis':return want
    if t=='lookup':return format(disp,'+.3f')
    if t=='sign':return sign
    if t in ('direction','rephrase_dir'):return word
    assert t in ('endpoint','rename','opposite','rephrase_end')
    last=disp<0 if t=='opposite'else disp>0
    if t=='rename':return 'end'if last else'start'
    return 'last frame'if last else'first frame'

def raw_lines():
    # Compare all responses before the runtime boundary to the original checkpoint.
    assert sha('prefix96.zip')=='339cd9ae608867c99eff39898f0e09b21a48658fba2a37dafef652d5523be583'
    with open('predictions.jsonl',encoding='utf8')as f, zipfile.ZipFile('prefix96.zip')as z:
        m=json.loads(z.read('runtime.json'));end=get('runtime.json')
        assert m==get('runtime_first.json')and m['videos']==96 and m['decisions']==56832 and end['resumed']==96
        for k in ('gpu','hashes','revision','model','attention','choice_ids','torch','transformers','pillow','dtype','batch','cache','training','frozen'):
            assert m[k]==end[k],k
        for i in range(1,97):
            block=json.loads(z.read('records/A%03d.json'%i))
            assert len(block['predictions'])==592
            for p in block['predictions']:
                data=json.loads(next(f))
                assert data==p
                yield data
        for text in f:
            data=json.loads(text)
            assert int(data['id'][1:])>96
            yield data
def trials():
    info=get('runtime.json');receipt=get('receipt.json')
    assert info['complete']and info['frozen']and not info['training']and not info['cache']
    assert info['revision']=='89644892e4d85e24eaac8bacfd4f463576704203'
    assert receipt['sha256']==sha('predictions.jsonl')and info['decisions']==94720
    assert info['model']=='Qwen/Qwen3-VL-2B-Instruct' and info['choice_ids']==[[32],[33]]
    labels=get('labels.json')
    keys=set();tokens=Counter();buckets=defaultdict(list);duplicates=defaultdict(dict);actual=Counter()
    answers={};cn=Counter();eq=Counter();sets=defaultdict(set);shifts={}
    for p,r in zip(raw_lines(),csvrows('choices.csv'),strict=True):
        i=p['id'];a='xy'[p['axis']];t=p['task'];u=p['arm'];o=p['order'];v=p['rev']
        k=(i,a,t,u);g=labels[i]
        assert k==key(r) and (str(o),str(v))==(r['order'],r['rev'])and r['source']==g['source']
        assert (k,o,v) not in keys and p['sheet']==g['sheet']
        keys.add((k,o,v))
        text=p['prompt'];visual=not u.startswith('text_')
        field='images'if visual else'text'
        assert text.count('<|image_pad|>')==(15 if visual else 0)
        assert len(p['scores'])==2 and all(map(math.isfinite,p['scores']))
        choices=re.findall(r'^[AB]\. (.+)$',text,re.M)
        assert len(choices)==len(set(choices))==2
        assert choices==[r['A'],r['B']]
        want=correct_word(p,g);truth=choices.index(want);s=p['scores']
        answer=s.index(max(s));tie=int(s[0]==s[1])
        chosen=choices[answer]
        assert r['wanted']==want and r['word']==chosen
        assert 'AB'[answer]==p['answer']==r['answer']and r['truth']=='AB'[truth]
        assert s==[float(r['logit_A']),float(r['logit_B'])]
        assert int(r['ok'])==int(chosen==want)and int(r['tie'])==tie
        gap=s[truth]-s[1-truth]
        assert abs(float(r['correct_gap'])-gap)<1e-10
        tokens[field]+=p['tokens'];actual[field]+=1;eq[field]+=tie
        short=hashlib.sha256(text.encode()).digest()
        identity=(short,i if visual else '',v if visual else -1)
        series=duplicates[a,t,u].setdefault(identity,set())
        series.add((answer,*s))
        cn[(a,t,u)]+=1
        buckets[k].append((o,v,answer,truth,tie,gap))
        if t in ('direction','endpoint')and u[:2]in ('xy','yx'):
            shifts[(i,a,t,u,o,v)]=(gap,answer==truth)
    assert len(keys)==94720 and len(buckets)==23680 and len(duplicates)==148
    assert dict(tokens)==receipt['tokens']and actual==Counter(images=74240,text=20480)
    exposures=[]
    for k,data in sorted(duplicates.items()):
        a,t,u=k
        assert cn[k]==640
        if not u.startswith('text_'):assert len(data)==640
        exposures.append(dict(axis=a,task=t,arm=u,presentations=cn[k],distinct_inputs=len(data),
                    duplicate_presentations=cn[k]-len(data),inputs_with_logit_variation=sum(len(group)>1 for group in data.values()),
                    inputs_with_choice_variation=sum(len({z[0]for z in group})>1 for group in data.values())))
    export('distinct_inputs.csv',exposures)
    agg=defaultdict(Counter)
    case_ids=set()
    for r in csvrows('cases.csv'):
        k=key(r);i,a,t,u=k;assert k not in case_ids;case_ids.add(k)
        seq=sorted(buckets[k])
        assert [(s[0],s[1])for s in seq]==[(0,0),(0,1),(1,0),(1,1)]
        b=[p[2]for p in seq];w=[p[3]for p in seq];z=[p[4]for p in seq];g=[p[5]for p in seq]
        strict=int(w==b)
        strict_B=int(w==[int(q or tied)for q,tied in zip(b,z)])
        ok=sum(x==y for x,y in zip(b,w))
        assert ''.join('AB'[j]for j in b)==r['answers']and ''.join('AB'[j]for j in w)==r['truth']
        assert strict==int(r['strict'])and strict_B==int(r['strict_B'])and ok==int(r['correct'])
        assert sum(z)==int(r['ties']) and abs(float(r['correct_gap'])-sum(g)/4)<1e-10
        answers[k]=strict
        ix=agg[a,t,u]
        ix.update(dict(videos=1,strict=strict,correct=ok,ties=sum(z),strict_B=strict_B,
            original_pair=int(w[:2]==b[:2]),swapped_pair=int(w[2:]==b[2:]),
            reversal_changes=int(b[0]!=b[1])+int(b[2]!=b[3]),swap_changes=int(b[0]==b[2])+int(b[1]==b[3]),
            positive_choices=sum(b[:2])+2-sum(b[2:]),correct_gap_above_zero=int(sum(g)>0)))
    assert case_ids==set(buckets)
    checked=set()
    for r in csvrows('results.csv'):
        k=r['axis'],r['task'],r['arm'];assert k not in checked and k in agg;checked.add(k)
        for f,value in agg[k].items():assert value==int(r[f]),(k,f)
        assert int(r['videos'])==160 and int(r['decisions'])==640
    assert len(checked)==148
    for r in csvrows('both_axes.csv'):
        t=r['task'];u=r['arm']
        assert sum(answers[i,'x',t,u]*answers[i,'y',t,u]for i in labels)==int(r['both'])
    cf_check(shifts,labels)
    return answers,dict(predictions=len(keys),conditions=len(agg),cases=len(buckets),text_only=actual['text'],
                        image_decisions=actual['images'],ties=sum(eq.values()),text_ties=eq['text'],image_ties=eq['images'],
                        flip_comparisons=len(shifts)//4)
def cf_check(shifts,labels):
    count=0
    for r in csvrows('shift_by_video.csv'):
        i,a,t,u=r['id'],r['axis'],r['task'],r['fields']
        records=[(o,v)for o in (0,1)for v in (0,1)]
        obs=[[shifts[i,a,t,u+suffix,o,v]for suffix in ('','_other','_target','_both')]for o,v in records]
        kept=np.array([[e[0]for e in quad]for quad in obs])
        chosen=np.array([[e[1]for e in quad]for quad in obs])
        target=kept[:,:2].mean()-kept[:,2:].mean()
        other=kept[:,::2].mean()-kept[:,1::2].mean()
        aligned=other*np.sign(np.prod(labels[i]['delta']))
        assert all(abs(float(r[k])-val)<1e-8 for k,val in [('target',target),('other',other),('other_aligned',aligned)])
        assert int(r['target_switch'])==(chosen[:,:2]!=chosen[:,2:]).sum()
        assert int(r['other_switch'])==(chosen[:,::2]!=chosen[:,1::2]).sum()
        count+=1
    assert count==1280

def primary_check(answers):
    combos=[('sign.xy','sign.single'),('direction.single','direction.polarity'),
            ('direction.single','sign.single'),('endpoint.word','direction.word')]
    actual=get('primary.json');rows=list(csvrows('primary.csv'))
    keys=sorted(get('labels.json'))
    tests=[]
    matrix=np.random.default_rng(36911).integers(160,size=(20000,160),dtype=np.int32)
    for j,((first,second),got,row)in enumerate(zip(combos,actual,rows,strict=True)):
        assert got['contrast']=='ABCD'[j]and got['scope']=='primary'and got['axis']=='y'
        assert all(str(got[k])==v for k,v in row.items())
        assert (got['base'],got['alternative'])==(first,second)
        def probe(q):return np.array([answers[(k,'y',*q.split('.'))] for k in keys],dtype=np.int16)
        x,y=probe(first),probe(second);v=y-x
        hi=int((v==1).sum());lo=int((v==-1).sum());n=hi+lo
        assert (hi,lo)==(got['fixed'],got['lost'])
        assert (int(x.sum()),int(y.sum()))==(got['before'],got['after'])
        mean=v.sum()*100/160
        assert abs(mean-got['delta_pp'])<1e-6
        ci=np.sort(v[matrix].sum(1))*(100/160)
        def quant(p):
            k=p*(len(ci)-1);return ci[int(k)]*(1-k%1)+ci[int(k)+1]*(k%1)
        assert max(abs(quant(.025)-got['low_pp']),abs(quant(.975)-got['high_pp']))<1e-6
        tail=sum(math.comb(n,k)for k in range(n+1)if abs(2*k-n)>=abs(hi-lo))
        val=Fraction(tail,2**n)
        assert math.isclose(float(val),got['p'],rel_tol=1e-12)
        tests.append(val)
    last=Fraction(0)
    for rank,i in enumerate(sorted(range(4),key=lambda n:tests[n])):
        last=max(last,min(Fraction(1),tests[i]*(4-rank)))
        r=actual[i]
        assert math.isclose(float(last),r['holm_p'],rel_tol=1e-12)
        assert bool(r['clear'])==(abs(r['delta_pp'])>=5 and r['low_pp']*r['high_pp']>0 and last<Fraction(1,20))
def verify():
    check=check_inputs();answers,sizes=trials();primary_check(answers)
    paths='''receipt.json runtime.json runtime_first.json prefix96.zip predictions.jsonl labels.json inputs.json preflight.json protocol.md diagnostics.md
        choices.csv cases.csv results.csv primary.csv primary.json sensitivity.csv distinct_inputs.csv effects.csv stages.csv transitions.csv
        joint.csv both_axes.csv subgroups.csv shift_by_video.csv shifts.csv answer_words.csv preferences.csv
        preference_by_video.csv relations.csv relation_by_video.csv case_notes.csv
        runtime_check.json runtime_split.csv repeated_text.csv'''.split()
    output=dict(passed=True,**check,**sizes,primary_checks=4,hashes={k:sha(k)for k in paths})
    Path('verification.json').write_text(json.dumps(output,indent=1),encoding='utf8')
    print('Verified raw model decisions, paired estimates, field interventions and all inputs.',sizes)
if __name__=='__main__':verify()
