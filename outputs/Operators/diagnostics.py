"""Behavioral checks for E38. No fitted rules. All comparisons use the scored paths."""
from collections import Counter,defaultdict
from itertools import groupby,product
from pathlib import Path
import json,csv
from panel import load,table
from questions import FIELDS,OPS
from inference import MAIN
def groups(path):
    with Path(path).open(encoding='utf8',newline='')as f:
        for name,rows in groupby(csv.DictReader(f),key=lambda x:x['id']):
            yield name,list(rows)
def add_pair(c,first,second):
    c.update(n=1,before=int(first),after=int(second),fix=int(not first and second),loss=int(first and not second),both=int(first and second),neither=int(not(first or second)))
def collate(group,names,path):
    if not group:return
    keys=sorted(set().union(*(set(c)for c in group.values())))
    compact=[]
    for k,c in sorted(group.items()):
        d=dict(zip(names,k,strict=True))
        d.update({u:c[u]for u in keys})
        compact.append(d)
    table(path,compact)
def token_diagnostics():
    pref=defaultdict(Counter);retag=defaultdict(Counter);use=defaultdict(Counter)
    position=defaultdict(Counter);breakdown=defaultdict(Counter);given=defaultdict(Counter)
    for name,rows in groups('tokens.csv'):
        index={(r['play'],r['wording'],r['field'],r['operator'],r['book'],r['part']):r for r in rows}
        assert len(index)==len(rows)==720
        for key,r in index.items():
            play,w,q,o,book,part=key;main=w in MAIN
            for scope in ([w,'main']if main else [w]):
                c=pref[scope,part]
                c.update(n=1,ties=int(r['tie']),right=int(r['correct']),last=int(r['late_correct']),legal=int(r['unrestricted_legal']),input_tokens=int(r['tokens']))
                if book=='words':continue
                y=position[scope,part,r['position']]
                y['selected']+=1;y['correct']+=int(r['correct'])
                position[scope,part,r['target_position']]['target']+=1
                use[scope,part,r['token']]['selected']+=1
                use[scope,part,r['token_target']]['target']+=1
                use[scope,part,r['token']]['correct']+=int(r['correct'])
                if book!='A'or w=='text':continue
                alt=index[play,w,q,o,'B',part]
                assert alt['token_target']!=r['token_target']
                for field in ('all',q):
                    c=retag[scope,field,part]
                    stable=r['meaning']==alt['meaning'];same=r['token']==alt['token']
                    assert stable==(r['position']==alt['position'])and not(same and stable)
                    c.update(same_letter=int(same),same_meaning=int(stable),neither_stable=int(not(same or stable)))
                    add_pair(c,int(r['correct']),int(alt['correct']))
                    c['same_letter_after_correct']+=int(same)*int(r['correct'])
            if main and part in ('word_q','word_o'):
                need=part=='word_q'
                compare_to='given_'+(o if need else q)
                alt=index[play,w,q,o,book,compare_to]
                assert r['expected']==alt['expected']
                for scope in [w,'main']:
                    for field,sign in [('all','both'),(q,'both'),(q,o)]:
                        c=given[scope,field,sign,'quantity'if need else'comparison']
                        add_pair(c,int(r['correct']),int(alt['correct']))
                        c['changed_meaning']+=int(r['meaning']!=alt['meaning'])
        for play,w,q,method in product(['forward','reverse'],MAIN,FIELDS,['quantity','comparison']):
            rows=[index[play,w,q,o,'words',('word_q'if method=='quantity'else'word_o')]for o in OPS]
            forced=[index[play,w,q,o,'words','given_'+(o if method=='quantity'else q)]for o in OPS]
            for scope in [w,'main']:
                for f in ['all',q]:
                    c=breakdown[scope,f,method]
                    add_pair(c,all(int(x['correct'])for x in rows),all(int(x['correct'])for x in forced))
    collate(pref,['scope','probe'],'tokens_summary.csv')
    collate(retag,['scope','field','probe'],'recoding.csv')
    collate(use,['scope','probe','letter'],'letter_use.csv')
    collate(position,['scope','probe','position'],'position_use.csv')
    collate(given,['scope','field','polarity','requested'],'conditional.csv')
    collate(breakdown,['scope','field','requested'],'conditional_pairs.csv')
def transformations():
    changes=defaultdict(Counter);pairs=defaultdict(Counter);gaps=defaultdict(Counter)
    for name,items in groups('routes.csv'):
        ix={(x['play'],x['wording'],x['field'],x['operator'],x['book'],x['method']):x for x in items}
        assert len(ix)==592
        for key,r in ix.items():
            play,w,q,o,book,m=key
            if w not in MAIN:continue
            alt=[]
            if play=='forward':alt.append(('reverse',('reverse',w,q,o,book,m)))
            if w=='short':
                alt.append(('wording',(play,'alternate',q,o,book,m)))
                if book=='A' or m=='plain':alt.append(('remove_images',(play,'text',q,o,book,m)))
                if book!='words':alt.append(('specify_operation',(play,'copy',q,o,book,m)))
            if book=='A':alt.append(('recode',(play,w,q,o,'B',m)))
            for operation,newkey in alt:
                v=ix[newkey]
                target_change=r['reference']!=v['reference']
                same=r['answer']==v['answer']
                eqprog=(r['quantity'],r['comparison'])==(v['quantity'],v['comparison'])
                assert not target_change or (operation=='reverse'and q in ('start','end'))
                for field in ['all',q]:
                    c=changes[operation,m,field]
                    c.update(n=1,truth_changed=int(target_change),answer_changed=int(not same),
                        changed_when_needed=int(target_change and not same),stable_when_needed=int(not target_change and same),
                        correct_both=int(r['answer_ok']=='1'and v['answer_ok']=='1'),
                        correct_program_both=int(r['exact']=='1'and v['exact']=='1'))
                    if m!='direct':
                        c.update(same_program=int(eqprog),same_quantity=int(r['quantity']==v['quantity']),same_comparison=int(r['comparison']==v['comparison']))
                    for metric in ('exact','answer_ok'):
                        if r[metric]=='':continue
                        add_pair(gaps[operation,m,field,metric],int(r[metric]),int(v[metric]))
    for name,items in groups('pairs.csv'):
        ix={(x['play'],x['wording'],x['field'],x['book'],x['method']):x for x in items}
        assert len(ix)==296
        for (play,w,q,book,m),r in ix.items():
            if w not in MAIN:continue
            alt=[]
            if play=='forward':alt.append(('reverse',('reverse',w,q,book,m)))
            if w=='short':
                alt.append(('wording',(play,'alternate',q,book,m)))
                if book=='A'or m=='plain':alt.append(('remove_images',(play,'text',q,book,m)))
                if book!='words':alt.append(('specify_operation',(play,'copy',q,book,m)))
            if book=='A':alt.append(('recode',(play,w,q,'B',m)))
            for operation,newkey in alt:
                v=ix[newkey]
                for field,metric in product(['all',q],['exact','answer_ok']):
                    if r[metric]=='':continue
                    add_pair(pairs[operation,m,field,metric],int(r[metric]),int(v[metric]))
    collate(changes,['transform','method','field'],'changes.csv')
    for data,path in [(gaps,'single_changes.csv'),(pairs,'pair_changes.csv')]:
        collate(data,['transform','method','field','endpoint'],path)
if __name__=='__main__':
    token_diagnostics()
    transformations()
    print('Checked recoding, conditional prefixes, wording, reversal, controls and score ties.')
