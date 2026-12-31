"""Offline research report. Images are thumbnails of the exact inputs, never fetched remotely."""
import sys,base64,cv2 as cv,html,csv,json
from pathlib import Path
from trial import records
from ordering import indices
def read(s):
    with open(s+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def table(head,rows):
    tr=lambda r,t:'<tr>'+''.join(f'<{t}>{html.escape(str(x))}</{t}>' for x in r)+'</tr>'
    return '<div class="scroll"><table><thead>'+tr(head,'th')+'</thead><tbody>'+''.join(tr(r,'td') for r in rows)+'</tbody></table></div>'
cache=Path(sys.argv[1])
names={'gpt':'GPT-5.4 mini','claude':'Claude Sonnet 4.6','gemini':'Gemini 3.5 Flash-Lite','qwen25':'Qwen2.5-VL 3B','qwen3':'Qwen3-VL 2B','smol':'SmolVLM2 2.2B','muse':'Muse Glimmer 1.5 30B · NF4'}
S={(x['model'],x['variant'],x['arm'],x['subset']):x for x in read('summary')}
M={m:n for m,n in names.items() if (m,'s256','raw','all') in S}
P={(x['model'],x['variant'],x['base'],x['target'],x['subset']):x for x in read('paired')}
Q=read('predictions')
O=read('order/predictions')
U=read('usage')+read('order/usage')
T={x['id']:x for x in records(Path('labels.jsonl'))}
labels={'s256':'256 strips · 24 visible · 4×','s64':'64 strips · 24 visible · 4×','r12':'128 strips · 12 visible · 4×','r48':'128 strips · 48 visible · 4×','horizontal':'128 horizontal · 24 visible · 4×','fps2':'128 strips · 24 visible · 2×','fps8':'128 strips · 24 visible · 8×'}
def val(m,a,k='hits',g='all',v='s256'):return S.get((m,v,a,g),{}).get(k,'—')
def diff(m,v='s256'):
    x=P[m,v,'raw','local','all']
    return ['%+d'%int(float(x['delta_pp'])),'[%g, %g]'%(float(x['lo_pp']),float(x['hi_pp'])),x['gain'],x['loss']]
def js(obj):return json.dumps(obj,separators=(',',':')).replace('<',r'\u003c')
def img(f):
    a=cv.imread(str(f));k=min(320/a.shape[1],210/a.shape[0])
    b=cv.imencode('.jpg',cv.resize(a,None,fx=k,fy=k,interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,85])[1]
    return 'data:image/jpeg;base64,'+base64.b64encode(b).decode()
data=[]
for q in records(Path('tasks.jsonl')):
    i=q['id'];t=T[i]
    path=cache/'s256'/i
    trace=json.loads((path/'trace.json').read_text())
    seq={a:[img(path/(a+str(j)+'.jpg')) for j in range(8)] for a in ['raw','local','maxima']}
    ids=indices(i)
    refs=[img(cache/'fps8'/i/f'local{j}.jpg') for j in ids]
    out={m:{r['arm']:r['pred'] for r in Q if r['model']==m and r['id']==i and r['variant']=='s256'} for m in M}
    o={r['model']+r['arm']+r['rev']:r['pred'] for r in O if r['id']==i}
    data.append(dict(**q,**seq,refs=refs,indices=[x+1 for x in ids],correct=t['answer'],kind=t['kind'],out=out,order=o,
        seconds=[round(a['frame']/trace['fps'],2) for a in trace['anchors']]))
pairs=table(['Model','Raw','Local','Δ points','95% interval','Gained','Lost','Reverse'],[[n,val(m,'raw'),val(m,'local')]+diff(m)+[val(m,'reverse')] for m,n in M.items()])
def draw(m,g):return val(m,'raw',g=g)+' → '+val(m,'local',g=g)
sub=table(['Model','Temporal /25','After /11','How /14','Spatial file /25','F · raw → local','Invalid · raw → local'],[[n]+[draw(m,x) for x in ['temporal','TN','CH','spatial']]+[val(m,'raw',k)+' → '+val(m,'local',k) for k in ['abstain','invalid']] for m,n in M.items()])
other=table(['Model','No images','Raw','Local','Local max','Uniform 16','Focused 16'],[[M[m]]+[val(m,a) for a in ['blind','raw','local','maxima','uniform','focus']] for m in ['gpt','claude','gemini']])
vis={x['variant']:x for x in read('visibility')}
var=table(['Variant','Raw','Local','Δ points','95% interval','Gained','Lost','Strip support'],[[label,val('gemini','raw',v=k),val('gemini','local',v=k)]+diff('gemini',k)+['%.1f%% → %.1f%%'%(float(vis[k]['center_pct']),float(vis[k]['local_pct']))] for k,label in labels.items()])
ordtable=table(['Pipeline','Correct /100','Both ways /50','Invalid or tied'],[[{'OpenCV':'OpenCV','gpt':'GPT-5.4 mini'}[o['model']]+' · '+{'raw':'raw views','local':'restored views','positions':'measured positions'}[o['arm']],o['hits'],o['both'],o['invalid']] for o in read('order/summary')])
bill=sum(float(x['estimated_usd'] or 0) for x in U)
ops={'pairs':pairs,'sub':sub,'other':other,'variants':var,'ordertable':ordtable,'cost':f'{bill:.2f}','n':len(M),'count':f'{len(Q):,}','names':js(M),'data':js(data)}
s=Path('study.html.in').read_text('utf8')
for k,b in ops.items():s=s.replace('@@'+k+'@@',str(b))
assert '@@' not in s
Path('Study.html').write_text(s,encoding='utf8')
print('Report',len(data),len(Q),len(O),round(bill,4),len(s))
