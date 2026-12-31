from score import *
import html,statistics,zipfile
V=[k for k in keys if not dev(k)]
def updated(k):
    folder='fullrate' if real(k) else 'zoom'
    p=Path(folder,k+'.json')
    return json.loads(p.read_text()) if p.is_file() else logs[k]
def ans(r):return N[r['end'].index(r['start'])]
def tbl(headers,rows):
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers)]+rows)
def table(h,rows):
    fmt=lambda x:html.escape(str(x))
    return '<table><thead><tr>'+''.join('<th>'+fmt(x)+'</th>' for x in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+fmt(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
def game(k):
    r=logs[k];x=base[k].copy();u=updated(k)
    x.update(followup=ans(u),changed=int(u!=r),audit=bool(Path('audit',k+'.jpg').exists()))
    return x
def build():
    track=[game(k) for k in keys];save('tracking.csv',track)
    mh=['Detector and tracking method','Rotating / 48','Real / 8','All / 56']
    scores=[]
    for a,label in zip(methods+['followup'],['Previous tracker','New detector, one path','Eight paths, forward','Eight paths, reverse','Bidirectional selection','Exploratory follow-up']):
        scores.append([label]+[sum(x['gold']==x[a] for x in track if not x['dev'] and (not c or x['source']==c)) for c in ['rotating','real','']])
    print(scores)
    out=[];totals=[];failure=[];included=[];details=[]
    head=['System','Frames','Old swaps','New swaps','4 maps','New log agreement','Map agreement']
    for t,label in zip(tags,names):
        v=get(t)
        if len(v)!=48:print('pending',t,len(v));continue
        assert {(x['id'],x['arm']) for x in v}=={(k,a) for a in arms for k in panel}
        out+=v;included.append(t)
        vv=[sum(x['correct'] for x in v if x['arm']==a) for a in arms]
        agree=[sum(x['follows'] for x in v if x['arm']==a) for a in arms[2:]]
        totals.append([label,*vv,*agree])
        for a in arms:
            w=[x for x in v if x['arm']==a]
            misses=[x for x in w if x['correct']==0]
            def typ(x):
                if x['pred']=='?':return 'invalid output'
                if a=='direct':return 'visual QA miss'
                if x['follows']:return 'followed wrong log'
                if x['implied']==x['gold']:return 'missed correct log'
                return 'disagreed with wrong log and still missed'
            for x in misses:failure.append(dict(**x,failure=typ(x)))
            details.append(dict(tag=t,arm=a,correct=12-len(misses),rotating=sum(x['correct'] for x in w if x['source']=='rotating'),real=sum(x['correct'] for x in w if x['source']=='real'),log_agreement=sum(x['follows'] for x in w) if a!='direct' else '',followed_wrong=sum(typ(x)=='followed wrong log' for x in misses),missed_correct=sum(typ(x)=='missed correct log' for x in misses),invalid=sum(x['pred']=='?' for x in w)))
    save('predictions.csv',out);save('failures.csv',failure);save('model_summary.csv',details)
    scorehead=['Systems','Trials per input','Frames','Old swaps','New swaps','4 maps']
    groups=[]
    for label,group in [('Hosted',host),('Open weights',gpu),('All',tags)]:
        g=[x for x in out if x['tag'] in group]
        groups.append([label,len(g)//4]+[sum(x['correct'] for x in g if x['arm']==a) for a in arms])
    for source in ['rotating','real']:
        g=[x for x in out if x['source']==source]
        groups.append([source.title()+' only',len(g)//4]+[sum(x['correct'] for x in g if x['arm']==a) for a in arms])
    print(groups,totals)
    print('invalid',[(x['tag'],x['arm'],x['id']) for x in out if x['pred']=='?'][:10])
    print('misses',[(a,collections.Counter(x['failure'] for x in failure if x['arm']==a)) for a in arms])
    print('transitions',collections.Counter((x['correct'],y['correct']) for x in out for y in out if x['arm']=='direct' and y['arm']=='segments' and x['id']==y['id'] and x['tag']==y['tag']))
    details_by_clip={}
    for k in V:
        r=logs[k];u=updated(k)
        d=game(k)
        d['title']=('Real ' if real(k) else 'Rotating ')+k[-4:]
        d['modelRows']=[[names[tags.index(t)]]+[next(x['pred'] for x in out if x['tag']==t and x['arm']==a and x['id']==k) for a in arms] for t in included] if k in panel else []
        def expand(log):
            scale=[384,216] if real(k) else [160,160]
            ar=np.array(log['track'])/scale
            if 'crop' in log:ar=(ar*log['crop'][2]+np.array(log['crop'][:2]))/512
            return dict(offset=log['offset'],stride=log['stride'],points=np.rint(ar*1000).astype(int).tolist(),conflicts=[v[:2] for v in log['segments'] if v[2]],swaps=log['swaps'])
        d.update(frozen=expand(r),audit=expand(u) if u!=r else None)
        d['fps']=cv.VideoCapture(str(src/'videos'/(k+'.mp4'))).get(5)
        details_by_clip[k]=d
    def subst(name,target,vals):
        p=Path(name)
        if not p.exists():return
        text=p.read_text('utf-8-sig')
        for k,v in vals.items():text=text.replace('@@'+k+'@@',v)
        assert '@@' not in text
        Path(target).write_text(text,'utf8')
    tables=dict(TRACK=(mh,scores),SYSTEM=(head,totals),GROUP=(scorehead,groups))
    def count(a,b):
        return sum(x['correct']==a and y['correct']==b for x in out for y in out if x['arm']=='direct' and y['arm']=='segments' and x['id']==y['id'] and x['tag']==y['tag'])
    miss=lambda a,why:sum(x['arm']==a and x['failure']==why for x in failure)
    summary=f"""Across the same {groups[2][1]} model and clip pairs, switching from frames to four maps fixed {count(0,1)} mistakes and lost {count(1,0)} previously correct answers. Hosted systems rose from {groups[0][2]} to {groups[0][5]} correct out of {groups[0][1]}. The open checkpoints went from {groups[1][2]} to {groups[1][5]} out of {groups[1][1]}. These pooled counts share the same visual inputs and tracker errors.

On the nine correct tracks, models missed {miss('tracked','missed correct log')}/{9*len(included)} with the exchange list and {miss('segments','missed correct log')}/{9*len(included)} with four maps. On the three wrong tracks, models reproduced the wrong answer in {miss('tracked','followed wrong log')}/{3*len(included)} and {miss('segments','followed wrong log')}/{3*len(included)} cases respectively. An improvement in executing the log can propagate a tracking error more reliably."""
    subst('template.md','Findings.md',dict({k:tbl(*v) for k,v in tables.items()},SUMMARY=summary))
    vals={k:table(*v) for k,v in tables.items()}
    vals['DATA']=json.dumps(details_by_clip,separators=(',',':'))
    subst('template.html','Study.html',vals)
if __name__=='__main__':build()
