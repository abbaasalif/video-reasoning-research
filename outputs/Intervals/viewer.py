"""Private HTML viewer. References local JPEG files in cache/."""
from score import *
def pack():
    tasks=index('tasks');gap=index('gap_keys')
    jobs={(r['id'],r['arm']):r for r in data('requests')+data('extra')}
    times={r['group']:r for r in data('intervals')}
    extra=index('retrieval');sel=index('selection')
    real=read('decisions');g=read('gap_decisions');m=read('motion_decisions')
    result={}
    for x in real+g+m:
        tag=x['tag'];uid=x['id']
        row=result.setdefault(tag,{})
        row[uid]=x
    if Path('search_decisions.csv').exists():
        for x in read('search_decisions'):result[x['tag']][x['id']]['semantic']=x['semantic']
    d={}
    for k,t in tasks.items():
        a=times[t['group']]
        d[k]=dict(type='real',question=t['question'],options=t['options'],event=a['phrase'],a=a['a'],b=a['b'],point=[a['point']]*2,span=a['span'],search=extra.get(k,{}).get('span',[]),status=a['status'],review='review/'+t['key']+'.jpg' if t['group'].startswith('P') else None)
    for k,v in gap.items():
        d[k]=dict(type='gap',question='Which shot is immediately '+v['relation']+' the reference?',options='E means insufficient evidence. Two completely hidden shots can trade places.',event='Original and swapped hidden orders imply '+v['original']+' and '+v['alternative']+'.')
    for k,v in index('synthetic_keys').items():
        d[k]=dict(type='motion',question='Second crossing on each side of the middle flash' if k.startswith('moving') else 'Last crossing before and first after the flash',options='R red · G green · Y yellow · B blue',event=jobs[k,'verify']['prompt'].splitlines()[-2])
    obj=dict(models={t:names[t] for t in result},d=d,result=result,media={k+'_'+a:r['hashes'] for (k,a),r in jobs.items()})
    s=Path('template.html').read_text('utf-8-sig').replace('DATASET',json.dumps(obj).replace('</','<\\/'))
    Path('Study.html').write_text(s,'utf8')
if __name__=='__main__':pack()
