"""Validate unique model trials and export the exact comparison used in the viewer."""
from score import *
from expand import limited
def main():
    finished=[]
    roi=[]
    decisions=[]
    expected={(x['id'],x['arm']) for x in data('requests')+data('lookup')}
    order={(x['id'],x['arm']) for x in data('direction_requests')}
    assert len(expected)==1054 and len(order)==256
    for tag in names:
        a,b,c,d,e=[data(s+'/'+tag) for s in ('runs','control','direction','expanded','fixed')]
        def keys(rows):
            s={(x['id'],x['arm']) for x in rows}
            assert len(rows)==len(s)
            return s
        assert keys(a+b)==expected and keys(c)==order and len(a)==798 and len(b)==256,tag
        if not e:
            assert keys(d)==keys([x for x in a+b if limited(x)]),tag
        else:assert keys(e)=={(i,'fixed_'+arm) for i,arm in expected}
        assert len({x['model'] for x in a+b+c+d+e})==1
        prefix='fixed_' if e else 'expanded_'
        finished.append(dict(tag=tag,model=a[0]['model'],main=len(a),lookup=len(b),order=len(c),unique=len(a+b+c),longer_retries=len(d),one_letter=len(e),annotations=len(data('checks/'+tag)),budget=len(data('budget/'+tag)),protocol=prefix.rstrip('_')))
        with open(prefix+'decisions.csv',encoding='utf-8-sig') as f:rows=[x for x in csv.DictReader(f) if x['tag']==tag]
        assert len(rows)==266 and len({x['id'] for x in rows})==266
        for row in rows:row['n']=int(row['n'])
        decisions.extend(rows)
        for k in ['all']+kinds:
            v=[x for x in rows if x['source']=='controlled' and (k=='all' or x['kind']==k)]
            visual=[r for r in v if r['image']!=r['target']]
            fail=[r for r in v if r['ordered']!=r['target']]
            valid=[r for r in fail if r['ordered']!='?' and r['lookup']!='?']
            paired=[r for r in v if r['ordered']!='?' and r['lookup']!='?' and r['image']!='?' and r['image']!=r['target']]
            roi.append(dict(tag=tag,kind=k,n=len(v),image_misses=len(visual),fixed_by_log=counts(visual,'ordered'),new_errors=sum(r['image']==r['target'] for r in fail),ordered_misses=len(fail),ordered_invalid=sum(r['ordered']=='?' for r in fail),valid_ordered_miss_and_valid_lookup=len(valid),valid_ordered_miss_lookup_correct=counts(valid,'lookup'),image_misses_all_three_valid=len(paired),image_miss_log_miss_lookup_correct=sum(r['ordered']!=r['target'] and r['lookup']==r['target'] for r in paired)))
    table('completion',finished)
    table('main_residuals',roi)
    report(decisions,'main_')
if __name__=='__main__':main()
