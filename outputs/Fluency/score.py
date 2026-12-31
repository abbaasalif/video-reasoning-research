"""E39. Reconstruct complete methods and evaluate the fixed interpreter against independent labels."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,gzip,io,itertools,json
from references import verify_inputs,winner
from policies import groups,routes
from receive import read_records,validate
from questions import facts,OPS,FIELDS,WORDS,STYLES
from execute import compare,INVALID
from responses import read_reply
from panel import load,table,write,read
TAGS=('qwen','smol')
METHODS=('independent','conditional','joint','followup','direct')
def write_rows(path,rows):
    first=next(rows)
    def produce(f):
        writer=csv.DictWriter(f,fieldnames=list(first),lineterminator='\n')
        writer.writeheader();writer.writerow(first);writer.writerows(rows)
    if path.endswith('.gz'):
        with gzip.GzipFile(path,'wb',mtime=0,compresslevel=5)as stream, io.TextIOWrapper(stream,encoding='utf8',newline='')as f:produce(f)
    else:
        with open(path,'w',encoding='utf8',newline='')as f:produce(f)
def data(path):
    with (gzip.open if path.endswith('.gz')else open)(path,'rt',encoding='utf8',newline='')as f:yield from csv.DictReader(f)
def evaluate(r,rec,ref,cell):
    """A malformed response is an error, including when a scored branch cannot be completed."""
    ids=r['pair'];tag=rec['tag']
    for (media,play,w,q,o,fmt),g in groups(rec['rows']).items():
        printed=facts(r,play);true=ref[play];gold=winner(true,q,o)
        assert compare(printed,q,o,*ids)==gold
        conflict=''.join('+'if winner(true,'start','max')==winner(true,col,'max')else '-'for col in ('end','length','count'))
        label='legacy' if fmt=='legacy'else 'copy'if w=='copy'else 'natural'
        for strict in ([False,True]if fmt!='legacy'else [False]):
            for m,x,y,direct,slots in routes(g,ids,fmt,strict):
                known=fmt!='id'
                valid=bool(x and y)if known else bool(direct)
                ans=compare(printed,x,y,*ids)if valid and known else direct if valid else INVALID
                exact=bool(q==x and o==y)if known else False
                ok=ans==gold
                assert (not exact or ok)and (not ok or valid)
                samples=[rec['rows'][v]for v in slots]
                forced=m.startswith(('first_','last_'))
                stopped=(not forced and any(v['stop']=='cap'for v in samples))
                reason='valid'if valid else 'cap'if stopped else 'malformed'
                entry=dict(reader=tag,id=r['id'],cell=cell,play=play,wording=w,field=q,op=o,media=media,
                        family=label,style=fmt,parser='strict'if strict else 'main',method=m,ranks=conflict,
                        selected_field=x or '',selected_op=y or '',expected=gold,answer=ans,valid=int(valid),
                        reason=reason,field_ok=int(q==x)if known else '',op_ok=int(o==y)if known else '',
                        exact=int(exact)if known else '',answer_ok=int(ok),accidental=int(ok and not exact)if known else '',
                        calls=len(samples),input_tokens=sum(v['tokens']for v in samples),
                        output_tokens=len(samples)if forced else sum(len(v['generated'])for v in samples),
                        slots=' '.join(map(str,slots)))
                yield entry
def singles():
    labels,_=verify_inputs();inputs=load('test.json');chosen=load('selected.json')
    for tag in TAGS:
        audit=validate('test',tag);assert audit==load('test_receipt.json')['readers'][tag]
        for r,rec in zip(inputs,read_records('test',tag),strict=True):
            assert rec['id']==r['id']
            yield from evaluate(r,rec,labels[r['id']],chosen[r['id']]['cell'])
KEY=('reader','id','cell','play','wording','field','media','family','style','parser','method','ranks')
def pair_rows(rows):
    pending={};seen=set()
    for r in rows:
        key=tuple(r[t]for t in KEY)
        if r['op']=='min':
            assert key not in pending and key not in seen
            pending[key]=r;continue
        a=pending.pop(key);b=r;seen.add(key);assert b['op']=='max'and b['expected']!=a['expected']
        out={t:r[t]for t in KEY}
        for col in ('valid','field_ok','op_ok','exact','answer_ok'):
            out[col]=''if a[col]==''else int(int(a[col])and int(b[col]))
        out['accidental']=''if out['exact']==''else int(out['answer_ok']and not out['exact'])
        for col in ('calls','input_tokens','output_tokens'):
            out[col]=int(a[col])+int(b[col])
        for k,u in [('lo',a),('hi',b)]:
            for col in ('slots','expected','answer','selected_field','selected_op','reason'):
                out[k+'_'+col]=u[col]
        yield out
    assert not pending
def summary(rows):
    overall=defaultdict(Counter);per=defaultdict(Counter)
    for r in rows:
        k=tuple(r[c]for c in ('reader','media','family','parser','method'))
        for f in [r['field'],'all']:
            a=overall[k+(f,)];a['n']+=1
            t=per[k+(f,r['id'])];t['n']+=1
            for col in ('valid','field_ok','op_ok','exact','answer_ok','accidental','calls','input_tokens','output_tokens'):
                a[col]+=int(r[col]or 0)
                t[col]+=int(r[col]or 0)
    for k,a in sorted(per.items()):
        z=overall[k[:-1]];z['recordings']+=1
        for c in ('answer_ok','exact','valid'):z['strict_'+c]+=int(a[c]==a['n'])
    out=[]
    for (tag,media,family,parser,m,f),a in sorted(overall.items()):
        assert a['recordings']==160 and a['n']==160*(2 if family=='copy'else 4 if family=='legacy'else 6)*(4 if f=='all'else 1)
        if m=='direct':
            for col in ('field_ok','op_ok','exact','accidental','strict_exact'):a[col]=''
        out.append(dict(reader=tag,media=media,family=family,parser=parser,method=m,field=f,**a))
    return out
def main():
    write_rows('trials.csv.gz',singles())
    write_rows('pairs.csv.gz',pair_rows(data('trials.csv.gz')))
    out=summary(data('pairs.csv.gz'));table('scores.csv',out)
    print('Paired summaries',len(out))
    for r in out:
        if r['media']=='matched'and r['parser']=='main' and r['family']=='natural'and r['field']=='start':print(r)
if __name__=='__main__':main()
