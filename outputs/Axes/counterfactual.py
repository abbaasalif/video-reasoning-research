"""Cross the two signs within the same frames, question, option order and playback.

Letters are mapped to meanings before comparison. Logit differences are in raw
model units. A switch of choice and a shift of scores are recorded separately.
"""
from score import save
from paired import groups,interval
from itertools import groupby,product
from collections import defaultdict
import csv,numpy as np
SUFFIX=('','_target','_other','_both')
def factorial(rows):
    """Inputs ordered true, target flipped, other flipped, both flipped."""
    assert len(rows)==4
    ref=rows[0]
    for r in rows:
        assert all(r[k]==ref[k]for k in ('id','axis','task','rev','order','truth','wanted','A','B','agree','larger'))
    gap=[float(r['correct_gap']) for r in rows]
    ok=[int(r['ok']) for r in rows]
    a,b,c,d=gap
    e,f,g,h=ok
    side=2*int(ref['agree'])-1
    goal=(a-b+c-d)/2
    unrelated=(a-c+b-d)/2
    assert abs(a-d-goal-unrelated)<1e-7
    return dict(target=goal,other=unrelated,other_aligned=side*unrelated,
                target_when_other_true=a-b,target_when_other_false=c-d,
                other_when_target_true=a-c,other_when_target_false=b-d,
                both=a-d,interaction=(a-b)-(c-d),gap_true=a,gap_both_false=d,
                target_switch=abs(e-f)+abs(g-h),other_switch=abs(e-g)+abs(f-h),
                target_fix=int(e>f)+int(g>h),target_loss=int(e<f)+int(g<h),
                other_fix=int(e>g)+int(f>h),other_loss=int(e<g)+int(f<h),
                check_ties=sum(int(r['tie']) for r in rows),
                switch_target_only=abs(e-f),switch_other_only=abs(e-g),switch_both=abs(e-h),
                true_ok=e,target_false_ok=f,other_false_ok=g,both_false_ok=h,
                true_correct_then_follows_false_target=int(e>f),true_wrong_then_rejects_false_target=int(e<f))

MEANS=('target','other','other_aligned','target_when_other_true','target_when_other_false',
       'other_when_target_true','other_when_target_false','both','interaction','gap_true','gap_both_false')
def summarize_video(rows):
    video=rows[0]['id']
    assert len(rows)==592 and all(r['id']==video for r in rows)
    d={(r['axis'],r['task'],r['arm'],int(r['order']),int(r['rev'])):r for r in rows}
    assert len(d)==592
    for axis,task,field in product('xy',('direction','endpoint'),('xy','yx')):
        quad=[]
        for order,rev in product(range(2),repeat=2):
            rs=[d[axis,task,field+s,order,rev]for s in SUFFIX]
            quad.append(factorial(rs))
        head=rs[0]
        entry={k:head[k]for k in ('id','source','cell','axis','task','agree','larger')}
        entry.update(fields=field,target_first=int(axis==field[0]),presentations=4,flip_pairs_per_field=8)
        for k in quad[0]:
            total=sum(q[k]for q in quad)
            entry[k]=total/4 if k in MEANS else total
        assert entry['target_fix']+entry['target_loss']==entry['target_switch']
        assert entry['other_fix']+entry['other_loss']==entry['other_switch']
        entry['always_follows_target']=int(entry['target_fix']==8)
        entry['always_follows_other']=int(entry['other_fix'if int(entry['agree'])else'other_loss']==8)
        yield entry
def mean(x):return round(float(np.mean(x)),7)
def tables(rows):
    out=[]
    for (axis,task,field),part in groups(rows,'axis','task','fields').items():
        for cols in [(),('agree',),('larger',),('agree','larger')]:
            for key,rs in sorted(groups(part,*cols).items()):
                n=len(rs)
                assert n==160//(2**len(cols))==len({r['id']for r in rs})
                note=dict(zip(cols,key))
                line=dict(axis=axis,task=task,fields=field,agree=note.get('agree','all'),larger=note.get('larger','all'),
                          n=n,presentations=n*4,flip_pairs_per_field=n*8)
                for k in MEANS:
                    vals=[r[k]for r in sorted(rs,key=lambda r:r['id'])]
                    line[k]=mean(vals)
                    if k in ('target','other','other_aligned','both','interaction'):
                        line[k+'_up']=sum(v>0 for v in vals)
                        line[k+'_flat']=sum(v==0 for v in vals)
                        line[k+'_down']=sum(v<0 for v in vals)
                        if n>=80:
                            line[k+'_lo'],line[k+'_hi']=[round(x,7)for x in interval(vals)]
                        else:line[k+'_lo']=line[k+'_hi']=''
                for k in rs[0]:
                    if k not in MEANS and k not in ('id','source','cell','axis','task','agree','larger','fields','target_first','presentations','flip_pairs_per_field'):
                        line[k]=sum(r[k]for r in rs)
                out.append(line)
    return out
def conditional_word(r):
    if r['task']=='lookup':
        # The lookup probe tests field identity. Literal printed values vary on every recording.
        pick='xy'[int(r['pick'])]
        wanted=r['axis']
    else:
        pick=r['word'];wanted=r['wanted']
    return pick,wanted
def words(data):
    table=[]
    for key,rs in sorted(data.items()):
        axis,task,arm,wanted=key
        n=len(rs)
        answers=sorted(set(r[0]for r in rs)|{wanted})
        assert len(answers)<=2
        assert n==(640 if task in ('axis','lookup')else 320)
        got=sum(int(p==wanted)for p,_,_,_,_,_ in rs)
        blank=next((p for p in answers if p!=wanted),'')
        table.append(dict(axis=axis,task=task,arm=arm,wanted=wanted,n=n,correct=got,wrong=n-got,
              wrong_word=blank if n>got else '',mean_correct_gap=mean([g for _,g,_,_,_,_ in rs]),
              ties=sum(t for _,_,t,_,_,_ in rs),choices_A=sum(k=='A'for _,_,_,k,_,_ in rs),
              choices_B=sum(k=='B'for _,_,_,k,_,_ in rs),
              normal_correct=sum(p==wanted and o==0 for p,_,_,_,o,_ in rs),
              swapped_correct=sum(p==wanted and o==1 for p,_,_,_,o,_ in rs),
              forward_correct=sum(p==wanted and v==0 for p,_,_,_,_,v in rs),
              reverse_correct=sum(p==wanted and v==1 for p,_,_,_,_,v in rs)))
    return table
def analyze():
    out=[];data=defaultdict(list)
    with open('choices.csv',newline='',encoding='utf8')as f:
        for k,rows in groupby(csv.DictReader(f),key=lambda r:r['id']):
            rs=list(rows)
            out.extend(summarize_video(rs))
            for r in rs:
                w,t=conditional_word(r)
                assert int(w==t)==int(r['ok'])
                data[r['axis'],r['task'],r['arm'],t].append((w,float(r['correct_gap']),int(r['tie']),r['answer'],int(r['order']),int(r['rev'])))
    assert len(out)==1280
    stats=tables(out);answers=words(data)
    assert len(stats)==72 and sum(r['n']for r in answers)==94720
    save('shift_by_video.csv',out);save('shifts.csv',stats);save('answer_words.csv',answers)
    print('Verified',len(out)*4,'sign intervention sets and',sum(r['n']for r in answers),'answers.')
if __name__=='__main__':analyze()
