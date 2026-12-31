"""Build the clickable paired evidence for the findings page. All counts use scored replies."""
from collections import Counter,defaultdict
from panel import table,read,write,load
from score import data
from itertools import product,groupby

def decode(row,aux):
    if row['family']=='legacy':
        kind,m=row['method'].split('_')
        return {'first':'restricted','last':'tie','free':'free'}[kind],m
    return 'extra'if aux else 'main',row['method']
def target(row,mode,field,reading):
    return 'Explore.html#'+'/'.join([row['id'],row['reader'],mode,row['media'],row['play'],row['wording'],field,reading])
def issue(row):
    if not int(row['valid']):return 'invalid'
    if not int(row['answer_ok']):return 'wrong'
    if row['exact']=='':return 'correct_id'
    if int(row['exact']):return 'exact'
    return 'accidental'
def which_side(row,reference,method):
    for k,v in [('hi','max'),('lo','min')]:
        if method=='invalid' and row[k+'_reason']!='valid':return v
        if method in ('wrong','lost')and row[k+'_answer']!=row[k+'_expected']:return v
        if method in ('accidental','lost_rule')and (row[k+'_selected_field']!=row['field']or row[k+'_selected_op']!=v):return v
        if method=='fixed' and reference[k+'_answer']!=reference[k+'_expected']:return v
        if method=='fixed_rule' and (reference[k+'_selected_field']!=row['field'] or reference[k+'_selected_op']!=v):return v
    return 'max'
def run():
    examples={};tracks=defaultdict(Counter);turnover=defaultdict(Counter);scores={}
    for aux,sub in enumerate(['','robust/']):
        for r in read(sub+'scores.csv'):
            if r['parser']!='main':continue
            mode,m=decode(r,aux)
            sig=(r['reader'],mode,r['media'],'copy' if r['family']=='copy'else'questions',r['field'],m)
            assert sig not in scores
            scores[sig]=r
        for (tag,k),cases in groupby(data(sub+'pairs.csv.gz'),key=lambda r:(r['reader'],r['id'])):
            grouped=defaultdict(dict)
            for r in cases:
                if r['parser']!='main':continue
                mode,m=decode(r,aux)
                key=mode,r['media'],r['play'],r['wording'],r['field']
                group=grouped[key]
                assert m not in group;group[m]=r
            for (mode,media,p,w,q),d in grouped.items():
                compare=d.get('independent')
                heading=(tag,mode,media,'copy'if w=='copy'else 'questions')
                for m,r in d.items():
                    outcome=issue(r)
                    events=[outcome]
                    if m!='independent'and compare:
                        if int(r['answer_ok'])!=int(compare['answer_ok']):events.append('fixed'if int(r['answer_ok'])else 'lost')
                        if m!='direct'and int(r['exact'])!=int(compare['exact']):events.append('fixed_rule'if int(r['exact'])else 'lost_rule')
                    for col in [q,'all']:
                        group_key=(*heading,col,m)
                        totals=tracks[group_key]
                        totals['n']+=1
                        if compare:turnover[(*group_key,issue(compare),outcome)]['pairs']+=1
                        for name in events:
                            totals[name]+=1
                            example_key=(*group_key,name)
                            if example_key not in examples:
                                link=target(r,mode,q,which_side(r,compare,name))
                                examples[example_key]=dict(id=k,playback=p,wording=w,quantity=q,path=link)
    assert set(tracks)==set(scores)
    pairs=[];index={}
    for key,t in sorted(tracks.items()):
        r=scores[key]
        valid,exact,right,n=int(r['valid']),int(r['exact']or 0),int(r['answer_ok']),int(r['n'])
        assert t['n']==n==t['exact']+t['accidental']+t['correct_id']+t['wrong']+t['invalid']
        assert t['invalid']==n-valid and t['wrong']==valid-right and t['exact']==exact and t['accidental']==int(r['accidental']or 0)
        assert t['correct_id']==(right if key[-1]=='direct'else 0)
        if key[-1]!='independent'and key[:-1]+('independent',)in scores:
            other=scores[key[:-1]+('independent',)]
            assert int(other['answer_ok'])+t['fixed']-t['lost']==right
            if key[-1]!='direct':assert int(other['exact'])+t['fixed_rule']-t['lost_rule']==exact
        samples={}
        for name in ('fixed','lost','fixed_rule','lost_rule','accidental','wrong','invalid','exact','correct_id'):
            demo=examples.get((*key,name))
            if not demo:continue
            samples[name]=demo['path']
            pairs.append(dict(zip(['reader','mode','evidence','task','field','method'],key),outcome=name,frequency=t[name],denominator=n,**demo))
        group='/'.join(key[:-1])
        index.setdefault(group,{})[key[-1]]=dict(n=n,exact=exact,answers=right,valid=valid,incidental=t['accidental'],
            strictID=int(r['strict_answer_ok']),strictOp=int(r['strict_exact']or 0),fixed=t['fixed'],lost=t['lost'],
            opUp=t['fixed_rule'],opDown=t['lost_rule'],samples=samples)
    headers=['reader','mode','evidence','task','field','method','separate_status','method_status']
    table('turnover.csv',[dict(zip(headers,k),**v)for k,v in sorted(turnover.items())])
    table('examples.csv',pairs)
    write('chart.json',index)
    print(len(index),'views,',len(scores),'score rows and',len(pairs),'traceable examples')
if __name__=='__main__':run()
