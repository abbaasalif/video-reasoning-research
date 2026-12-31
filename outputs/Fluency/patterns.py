"""Post hoc response diagnostics only. Started after seeing Qwen main scores and F001.
Describe the chosen column under both possible prefixes. Never rescore or select a new parser.
"""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import product
from receive import read_records
from panel import load,table,read
from policies import groups
from responses import read_reply
from score import data
def prefixes(records,tag,stage):
    out=defaultdict(Counter);phrases=defaultdict(Counter)
    for r in records:
        for (media,p,w,q,o,style),calls in groups(r['rows']).items():
            if media!='matched'or style in ('id','legacy'):continue
            task='copy'if w=='copy'else 'questions'
            first=read_reply(calls['order'])
            for token in ('min','max'):
                part=calls[token];resp=read_reply(part);col=resp[0]if resp else 'unreadable'
                if resp:assert resp[1]==token
                for subset in (['all','selected']if token==first else ['all']):
                    for f,polarity,word in [('any','any','any'),(q,'any','any'),(q,o,'any'),(q,o,w)]:
                        a=out[stage,tag,task,subset,token,f,polarity,word]
                        a['n']+=1;a[col]+=1;a['right_column']+=int(col==q);a['matches_instruction']+=int(token==o)
                        a['cap']+=part['stop']=='cap'
            for part in ['amount','order','joint','min','max']:
                t=calls[part];v=read_reply(t)
                reason='cap'if t['stop']=='cap'else 'unreadable'if not v else 'readable'
                phrases[stage,tag,task,part,reason][t['prefix']+t['reply']]+=1
    valid=[]
    for key,cnt in sorted(out.items()):
        assert cnt['n']==sum(cnt[v]for v in ('start','end','length','count','unreadable'))
        scope,token,f,o,w=key[-5:]
        valid.append(dict(zip('format reader task subset prefix target comparison wording'.split(),key),**{v:cnt[v]for v in 'n start end length count unreadable right_column matches_instruction cap'.split()}))
    examples=[]
    for key,a in sorted(phrases.items()):
        for i,(reply,n)in enumerate(a.most_common(5),1):
            examples.append(dict(zip('format reader task request classification'.split(),key),rank=i,total=sum(a.values()),
               frequency=n,unique_replies=len(a),example=repr(reply)))
    return valid,examples
def consistency(folder):
    rows=defaultdict(Counter)
    for p in data(folder+'pairs.csv.gz'):
        if p['media']!='matched' or p['parser']!='main' or p['family']!='natural' or p['method']=='direct':continue
        f=p['field'];tag=p['reader'];m=p['method']
        for q in [f,'all']:
            for lang in [p['wording'],'all']:
                t=rows['extra'if folder else 'main',tag,m,q,lang]
                t['n']+=1
                t['id_pair']+=int(p['answer_ok'])
                t['correct_direction_both']+=int(p['op_ok']);t['right_column_both']+=int(p['field_ok'])
                t['exact']+=int(p['exact'])
                if p['valid']=='0':t['unusable']+=1;continue
                x,y=p['lo_selected_field'],p['hi_selected_field']
                a,b=p['lo_selected_op'],p['hi_selected_op']
                t['both_readable']+=1
                t['quantity_changed']+=x!=y;t['same_incorrect_column']+=x==y!=f
                t['same_comparison']+=a==b;t['comparison_inverted']+=a=='max'and b=='min'
                t['comparison_correct_column_wrong']+=(a,b)==('min','max')and not(x==y==f)
                t['column_correct_comparison_wrong']+=(a,b)!=('min','max')and x==y==f
                t['both_components_incomplete']+=(a,b)!=('min','max')and not(x==y==f)
                t['correct_id_despite_changing_column']+=int(x!=y and int(p['answer_ok']))
    result=[]
    fields='n id_pair exact unusable both_readable quantity_changed same_incorrect_column same_comparison comparison_inverted correct_direction_both right_column_both comparison_correct_column_wrong column_correct_comparison_wrong both_components_incomplete correct_id_despite_changing_column'.split()
    for key,c in sorted(rows.items()):
        assert c['n']==c['both_readable']+c['unusable']
        assert c['both_readable']==sum(c[n] for n in ('exact','comparison_correct_column_wrong','column_correct_comparison_wrong','both_components_incomplete'))
        assert c['quantity_changed']+c['same_incorrect_column']<=c['both_readable']
        result.append(dict(zip('format reader method target wording'.split(),key),**{v:c[v]for v in fields}))
    return result
def run():
    total=[];samples=[];composed=[]
    for sub,stage in [('', 'main'),('robust/','extra')]:
        for tag in ('qwen','smol'):
            rows,typical=prefixes(read_records('test',tag,Path(sub+'raw/test/'+tag)),tag,stage)
            for purpose,n in [('questions',7680),('copy',2560)]:
                for key in ['min','max']:
                    r=next(x for x in rows if x['task']==purpose and x['target']=='any'and x['subset']=='all'and x['prefix']==key)
                    assert r['n']==n and r['matches_instruction']==n//2
                selected=[x for x in rows if x['task']==purpose and x['target']=='any'and x['subset']=='selected']
                assert sum(x['n']for x in selected)<=n
            total.extend(rows);samples.extend(typical)
        composed.extend(consistency(sub))
    table('prefix_choices.csv',total);table('common_replies.csv',samples);table('component_pairs.csv',composed)
    print('Descriptive prefix choices, actual replies and opposite-pair failures',len(total),len(samples),len(composed))
if __name__=='__main__':run()
