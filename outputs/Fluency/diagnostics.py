"""Descriptive diagnostics specified in interpretation.md. No changes to any model answer."""
from panel import load,table,read,write,Path,sha
from questions import FIELDS,OPS,WORDS,facts
from collections import defaultdict,Counter
from score import data,TAGS
from responses import read_reply
from receive import read_records
from references import labeled,winner
from execute import compare
from policies import groups
from itertools import groupby
from pathlib import Path
import statistics
def counts(name,headers,items):
    rows=[dict(zip(headers,key),**d)for key,d in sorted(items.items())]
    fields=sorted({x for r in rows for x in r}-set(headers))
    table(name,[{h:r.get(h,0)for h in [*headers,*fields]}for r in rows])
def by_question():
    assignments={r['id']:r for r in load('test.json')}
    src=load('selected.json')
    agg=defaultdict(Counter);breakdown=defaultdict(Counter);substitutions=defaultdict(Counter);usage=defaultdict(Counter)
    changes=defaultdict(Counter);reversal=defaultdict(Counter)
    for (tag,k),block in groupby(data('trials.csv.gz'),key=lambda x:(x['reader'],x['id'])):
        row=assignments[k]; labels={p:labeled(src[k],row,p=='reverse')for p in ('forward','reverse')}
        lookup={};both=defaultdict(list)
        for r in block:
            if r['parser']!='main':continue
            media,play,w,q,o,m,fam=[r[a]for a in ('media','play','wording','field','op','method','family')]
            x,y=r['selected_field'],r['selected_op']
            truth=winner(labels[play],q,o)
            assert truth==r['expected']
            result=int(r['answer_ok'])
            valid=int(r['valid'])
            for f in (q,'all'):
                a=agg[tag,media,fam,m,f]
                a['questions']+=1;a['valid']+=valid;a['wrong_valid']+=valid-result
                a['correct_id']+=result;a['malformed']+=int(r['reason']=='malformed');a['cap']+=int(r['reason']=='cap')
                if m!='direct':
                    a['exact']+=int(r['exact']);a['accidental']+=int(r['accidental'])
                    a['field_ok']+=int(r['field_ok']);a['comparison_ok']+=int(r['op_ok'])
                    a['wrong_field_only']+=int(valid and x!=q and y==o);a['wrong_op_only']+=int(valid and x==q and y!=o)
                    a['both_wrong']+=int(valid and x!=q and y!=o)
            a=usage[tag,media,fam,m]
            for v in ('calls','input_tokens','output_tokens'):a[v]+=int(r[v])
            a['questions']+=1
            if fam=='natural' and m!='direct':
                for lang in [w,'all']:
                    a=breakdown[tag,media,m,lang,q,o]
                    a['n']+=1;a['yes']+=result;a['valid']+=valid
                    a['exact']+=int(r['exact'])
                    a['reads_'+(x or 'none')]+=1;a['picks_'+(y or 'none')]+=1
                    a['accidental']+=int(r['accidental'])
                    if x=='end' and y=='max':a['latest_finish']+=1
                    if x=='start' and y=='max':a['latest_start']+=1
                if media=='matched':
                    options=[result]
                    for u,v in [(x,o),(q,y),(q,o)]:
                        options.append(int(compare(facts(row,play),u,v,*row['pair'])==truth))
                    assert options[-1]
                    both[m,play,w,q].append(options)
            if fam=='natural':
                assert (media,play,w,q,o,m) not in lookup
                lookup[media,play,w,q,o,m]=r
        for (m,p,w,q),calls in both.items():
            assert len(calls)==2
            vals=[i*j for i,j in zip(*calls)]
            for f in [q,'all']:
                for i,choice in enumerate(('comparison','quantity','both'),1):
                    a=substitutions[tag,m,f,choice];a['pairs']+=1;a['baseline']+=vals[0]
                    a['after']+=vals[i];a['fixed']+=int(vals[0]<vals[i]);a['lost']+=int(vals[0]>vals[i])
        for (media,p,w,q,o,m),r in lookup.items():
            if m=='independent':
                z=lookup[media,p,w,q,o,'conditional']
                assert z['selected_op']==r['selected_op']and z['slots'].split()[0]==r['slots'].split()[0]
                if media=='matched':
                    fields=[r['selected_field']or 'none',z['selected_field']or 'none']
                    for lang in (w,'all'):
                        a=changes[(tag,lang,q,o,r['selected_op']or 'none',*fields)]
                        a['n']+=1
                        for col in ('answer_ok','exact','valid'):
                            a['old_'+col]+=int(r[col]);a['new_'+col]+=int(z[col])
            if p!='forward' or m!='direct':continue
            z=lookup[media,'reverse',w,q,o,m]
            need=z['expected']!=r['expected'];valid=int(z['valid'])*int(r['valid'])
            got=z['answer']!=r['answer']
            for sub in [w,'all']:
                a=reversal[tag,media,sub,q,'change'if need else 'same']
                a['n']+=1;a['answered_both']+=valid;a['switched']+=int(got and valid)
                a['correct_response_to_reversal']+=int(need==got and valid)
                a['both_ids_right']+=int(z['answer_ok'])*int(r['answer_ok'])
                a['different_parsed_replies']+=int(got)
    for key,a in agg.items():
        assert a['valid']+a['malformed']+a['cap']==a['questions']
        if key[3]!='direct':
            assert a['valid']==a['wrong_field_only']+a['wrong_op_only']+a['both_wrong']+a['exact']
            assert a['correct_id']==a['exact']+a['accidental']
    counts('singles.csv','reader media family method field'.split(),agg)
    counts('polarity.csv','reader media method wording field op'.split(),breakdown)
    counts('substitutions.csv','reader method field replaced'.split(),substitutions)
    counts('changes.csv','reader wording field op choice old_field new_field'.split(),changes)
    counts('reversal.csv','reader media wording field required'.split(),reversal)
    for a in usage.values():
        for col in ('calls','input_tokens','output_tokens'):a['mean_'+col]=a[col]/a['questions']
    counts('budgets.csv','reader media family method'.split(),usage)
def call_types():
    raw=defaultdict(Counter);prefix=defaultdict(Counter);compliance=defaultdict(Counter);identical=defaultdict(Counter)
    for tag in TAGS:
        for record in read_records('test',tag):
            all_groups=groups(record['rows']);k=record['id']
            ids=next(r['pair']for r in load('test.json')if r['id']==k)
            for args,g in all_groups.items():
                media,p,w,q,o,style=args
                family='copy'if w=='copy'else'legacy'if style=='legacy'else'natural'
                if media=='names'and p=='forward':
                    u=g['direct'];v=all_groups[media,'reverse',w,q,o,style]['direct']
                    assert u['prompt']==v['prompt']and u['input_sha']==v['input_sha']
                    a=identical[tag,q];a['n']+=1;a['equal_tokens']+=int(u['generated']==v['generated'])
                    a['equal_scores']+=int(u['values']==v['values']);a['equal_reply']+=int(u['reply']==v['reply'])
                if 'min'in g:
                    am=read_reply(g['min']);bm=read_reply(g['max'])
                    x=am[0]if am else None;y=bm[0]if bm else None
                    for f in (q,'all'):
                        a=prefix[tag,media,family,f]
                        a['n']+=1;a['both_valid']+=int(bool(x and y))
                        a['same_field']+=int(bool(x and x==y))
                        a['changed_field']+=int(bool(x and y and x!=y))
                        a['smaller_field_right']+=int(x==q);a['larger_field_right']+=int(y==q)
                        a['both_right']+=int(x==q and y==q)
                        a['either_invalid']+=int(not x or not y)
                for part,z in g.items():
                    value=read_reply(z,ids)
                    parsed=value is not None
                    key=(tag,media,family,part)
                    a=raw[key]
                    a['n']+=1;a['parsed']+=int(parsed);a['capped']+=int(z['stop']=='cap')
                    a['malformed']+=int(not parsed and z['stop']=='eos')
                    a['tokens_in']+=z['tokens'];a['tokens_out']+=len(z['generated'])
                    if family=='legacy':
                        b=compliance[part,q];b['n']+=1
                        b['legal_tie']+=int(z['scores'].count(max(z['scores']))>1)
                        b['free_valid']+=int(parsed)
                        v=next(gg['vocab']for gg in record['groups']if gg['key']==[media,p,'legacy'])
                        b['legal_first']+=int(z['generated'][0]in [v[t]for t in z['options']])
                        b['echoed_space']+=int(z['reply'].startswith(' '))
    counts('prefix.csv','reader media family field'.split(),prefix)
    counts('raw_format.csv','reader media family request'.split(),raw)
    counts('legacy_format.csv','request field'.split(),compliance)
    counts('name_repeats.csv','reader field'.split(),identical)
def run():
    by_question();call_types()
    print('Raw formats, component substitutions, question polarity and reversal checks complete.')
if __name__=='__main__':run()
