"""Score E39's supplementary prompts with the main parser, reference, executor and paired analysis."""
import sys
from pathlib import Path
sys.path.append(str(Path('..').resolve()))
from panel import read,load,write,table
from questions import OPTIONS
from receive import read_records,validate
from score import evaluate,pair_rows,summary,write_rows,data
from references import labeled
from inference import compare_rows,contrast,collect
from collections import Counter,defaultdict
def trials():
    chosen=load('../selected.json')
    items=load('test.json')
    for tag in ['qwen','smol']:
        assert validate('test',tag)==load('test_receipt.json')['readers'][tag]
        for r,z in zip(items,read_records('test',tag),strict=True):
            v=chosen[r['id']]
            assert r['id']==z['id']
            ref={p:labeled(v,r,p=='reverse')for p in ('forward','reverse')}
            for t in evaluate(r,z,ref,v['cell']):
                if t['parser']=='main':yield t
def main():
    write_rows('trials.csv.gz',trials())
    write_rows('pairs.csv.gz',pair_rows(data('trials.csv.gz')))
    results=summary(data('pairs.csv.gz'));table('scores.csv',results)
    assert len(results)==2*2*3*5
    bank=collect();copy=defaultdict(Counter);out=[];parts=[];copy_checks=[];cross=[]
    for r in data('trials.csv.gz'):
        if r['family']=='copy':
            t=copy[r['reader'],r['method']];t['n']+=1;t['valid']+=int(r['valid']);t['exact']+=int(r['exact'])
    for tag in ['qwen','smol']:
        def group(m):return bank[tag,'matched','natural','main',m]
        a=group('independent')
        for m in ['conditional','joint','independent']:
            c=copy[tag,m]
            assert c['n']==2560
            copy_checks.append(dict(reader=tag,method=m,**c,passes=int(c['exact']>=.90*2560)))
            if m=='independent':continue
            b=group(m)
            for field in ['all','start','end','length','count']:
                rows=list(compare_rows(a,b,field))
                for strict in [False,True]:
                    for i in [0,1]:
                        out.append(dict(reader=tag,field=field,base='independent',alternative=m,strict=int(strict),**contrast(rows,i,strict=strict)))
            if m!='conditional':continue
            for split,vals in [('play',['forward','reverse']),('wording',['short','alternate','new']),('end',['+','-']),('parseable',['both'])]:
                for v in vals:
                    rows=list(compare_rows(a,b,split=split,v=v))
                    if rows:
                        for i in [0,1]:parts.append(dict(reader=tag,split=split,value=v,**contrast(rows,i)))
    table('comparisons.csv',out);table('splits.csv',parts);table('test_copy.csv',copy_checks)
    print('Supplementary counts',len(results),len(out),copy_checks)
if __name__=='__main__':main()
