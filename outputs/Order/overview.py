"""Generate side-by-side verified tables for all completed checkpoints."""
import csv,json
from pathlib import Path
from score import names,conditions,export
def load(d,name):
    p=d/(name+'.csv')
    if not p.exists():return []
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def md(header,rows):
    return '\n'.join(['| '+' | '.join(map(str,row))+' |' for row in [header,['---']+['---:']*(len(header)-1)]+rows])
def count(items,k):return sum(int(x[k]) for x in items)
def result():
    parts=['# Scores and paired effects','All primary counts require both colors in order. The two model rosters differ. The second set was designed after observing ceiling scores in the first. See Findings.md and README.md before comparing tiers.']
    combined=[];allmodels=[];coverage=[];forced=[]
    for d,level in [(Path('.'),'Fixed'),(Path('Challenge'),'Moving')]:
        rows=load(d,'summary');av=load(d,'completion')
        tags=[x['model'] for x in av if x['done']=='1']
        idx={(x['model'],x['arm']):x for x in rows}
        parts+=['## '+level+' gate','Each cell is out of 24. A dash means the interface was tested with image inputs only. The two video columns are clean and masked, respectively.']
        rr=[]
        for t in tags:
            rr.append([names[t]]+[idx.get((t,a),{}).get('hit','–') for a in 'XYCDEFGAB'])
        parts.append(md(['Model','Clean','Masked','Frames','Python','Guided','Fill','Track','Video','Masked video'],rr))
        parts+=['### Both playback orders solved','Each cell counts motion schedules out of 12. All four answers on the same schedule must be correct.']
        parts.append(md(['Model','Clean','Masked','Frames','Python','Guided','Fill','Track','Video','Masked video'],[[names[t]]+[idx.get((t,a),{}).get('both_orders','–') for a in 'XYCDEFGAB'] for t in tags]))
        parts+=['### Paired changes','The base is masked sheets unless specified. Pooled results include only checkpoints with all requested arms complete. Video comparisons use the smaller native-video roster. Intervals resample schedules with both playback directions and every matched model together.']
        eff=load(d,'effects')
        parts.append(md(['Comparison','Trials','Gains','Losses','Change, pp','95% interval'],[[conditions[r['other']]+' vs '+conditions[r['base']],r['n'],r['gained'],r['lost'],r['delta_pp'],r['lo']+' to '+r['hi']] for r in eff if r['group']=='all']))
        parts+=['### Programs and answer failures','Each Python condition requests 24 programs per model. Printed includes programs that generated an unhelpful measurement. The code cap counts both conditions together. Invalid and withheld refer to direct masked sheets.']
        diag=[]
        for t in tags:
            y,z,w=idx[t,'Y'],idx[t,'D'],idx[t,'E']
            diag.append([names[t],y['invalid'],y['abstain'],z['printed'],z['right_if_printed'],w['printed'],w['right_if_printed'],int(z['code_limit'])+int(w['code_limit'])])
        parts.append(md(['Model','Invalid','Withheld','Python printed','Correct with print','Guided printed','Correct with print','Code cap /48'],diag))
        fr=load(d,'forced_scores')
        if fr:
            parts+=['### Forced-choice diagnostic','Three small Qwen checkpoints were selected after high nonresponse on the fixed gate. Each cell shows original → constrained correct pairs out of 24. The program and its feedback are reused for tool conditions.']
            fi={(x['tag'],x['arm']):x['primary']+' → '+x['forced'] for x in fr}
            parts.append(md(['Model','Masked','Python','Guided','Track'],[[names[k]]+[fi[k,a] for a in 'YDEG'] for k in ['qwen25','qwen3','qwen35']]))
            forced.extend([dict(tier=level,**x) for x in fr])
        for x in av:coverage.append(dict(tier=level,**x))
        for x in rows:allmodels.append(dict(tier=level,**x))
        partial=load(d,'partial')
        if partial:
            parts+=['### Incomplete runs','These observed counts are excluded from all group comparisons. Each denominator is the number of responses saved before interruption.']
            parts.append(md(['Model','Input','Observed correct','Received','Invalid'],[[names[x['model']],conditions[x['arm']],x['hit'],x['n'],x['invalid']] for x in partial]))
    for tier in ['Fixed','Moving']:
        eligible={x['model'] for x in coverage if x['tier']==tier and x['done']=='1'}
        common={x['model'] for x in coverage if x['done']=='1' and x['tier']=='Fixed'} & {x['model'] for x in coverage if x['done']=='1' and x['tier']=='Moving'}
        for group,members in [('complete',eligible),('same_models',common),('open',eligible&set(list(names)[6:])),('hosted',eligible&set(list(names)[:6]))]:
            for a in conditions:
                sub=[x for x in allmodels if x['tier']==tier and x['model'] in members and x['arm']==a]
                if sub:combined.append(dict(tier=tier,group=group,arm=a,models=len(sub),**{k:count(sub,k) for k in list(sub[0])[3:]}))
    export('coverage',coverage);export('comparisons',combined);export('all_models',allmodels)
    parts+=['## Same checkpoints in both tasks','This comparison uses '+str(len(common))+' complete checkpoints in both tiers. The items and instructions differ.']
    parts.append(md(['Tier','Models','Masked','Python','Guided','Fill','Track'],[[l,len(common)]+[next(r['hit'] for r in combined if r['tier']==l and r['group']=='same_models' and r['arm']==a) for a in 'YDEFG'] for l in ['Fixed','Moving']]))
    parts.append('Each score in the last table is out of '+str(24*len(common))+'. See comparisons.csv for before, after, misses, and paired counts for each group.')
    Path('Tables.md').write_text('\n\n'.join(parts)+'\n',encoding='utf8')
if __name__=='__main__':result()
