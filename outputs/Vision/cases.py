from score import *
items=list(csv.DictReader(open('items.csv',encoding='utf8')))
p=lambda r,x:r[r[x]] if x in r else None
def display(r):
    print(r['id'],r['question'],'| key',p(r,'answer'),'| original',p(r,'adapter_original'),'| tuned',p(r,'adapter_tuned'))
for r in items:
    if r['group']=='published' and (r['adapter_original']!=r['adapter_tuned'] or r['same_wrong']=='1' and any(t in r['tags'] for t in ['sequencing','action counting','object counting'])):display(r)
for r in csv.DictReader(open('event_audit.csv',encoding='utf8')):
    if r['selector']=='adapter':print(r['id'],r['reference'][:15],r['actions_seen'],r['answer'],r['original'],r['tuned'],r['original_time'])
