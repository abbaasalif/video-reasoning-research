"""Report evidence coverage and position effects separately from correctness."""
from score import *
events=load('events.json');labels=load('labels.json');keys=load('keys.json')
res={(r['id'],r['arm']):r for r in lines('predictions.jsonl')}
timelines={r['id']:r for r in lines('timelines.jsonl')}
rows=[];sources=[]
for k,r in labels.items():
    rec=load('records/'+k+'.json')
    sources.append(dict(clip=k,source=r['source'],frames=rec['n'],seconds=round(rec['seconds'][-1],2),sha256=rec['sha'],credit='Google DeepMind / Perception Test',license='https://creativecommons.org/licenses/by/4.0/',url='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip',changes='Extracted and resized frames, added timestamps, grouped into sheets, generated additional paired probes from action annotations.'))
save('sources',sources)
for k,r in events.items():
    rec=load('records/'+r['clip']+'.json')
    for a in arms:
        selection=rec['routes'][a]['frames']
        hit={label:sum(lo<=x<=hi for x in selection)for label,(lo,hi)in r['frames'].items()}
        correct=r['options']['ABC'.index(r['answer'])]
        p=res[k,a];t=timelines[k]
        rows.append(dict(id=k,selector=a,direction=r['direction'],reference=r['reference'],target=correct,reference_frames=hit[r['reference']],target_frames=hit[correct],actions_seen=sum(x>0 for x in hit.values()),original_ok=int(p['original']==r['answer']),tuned_ok=int(p['tuned']==r['answer']),original_time_ok=int(t['original']==r['answer']),tuned_time_ok=int(t['tuned']==r['answer']),answer=r['answer'],original=p['original'],tuned=p['tuned'],original_time=t['original'],tuned_time=t['tuned']))
save('event_audit',rows)
for a in arms:
    d=[r for r in rows if r['selector']==a]
    print(a,'time correct',sum(r['tuned_time_ok']for r in d),'4 hit',sum(r['actions_seen']==4 for r in d),'errors with 4 hit',sum(r['actions_seen']==4 and not r['tuned_ok']for r in d),'time recovers',sum(r['tuned_time_ok']and not r['tuned_ok']for r in d))
val=lines('validation.jsonl')
direction=[x for x in val if x['kind']=='direction']
checks=[]
for x,y in zip(direction[::2],direction[1::2]):
    assert x['frames'][:3]==y['frames'][:3][::-1]
    def pick(r,key):return r['frames'][3+'ABC'.index(r[key])]
    assert pick(x,'answer')!=pick(y,'answer')
    for m in models:
        checks.append(dict(clip=x['source'],reader=m,both=int(x[m]==x['answer'] and y[m]==y['answer']),same_frame=int(pick(x,m)==pick(y,m)),same_letter=int(x[m]==y[m])))
save('direction',checks)
for m in models:print(m,'reverse pairs',len(checks)//2,sum(r['both']for r in checks if r['reader']==m),'same frame',sum(r['same_frame']for r in checks if r['reader']==m))
for k in ['train','validation']:
    print(k,collections.Counter((x['kind'],x['answer'])for x in load('ssl.json') if x['split']==k))
print('control images',len({x['hashes'][0]for x in load('ssl.json')}))
