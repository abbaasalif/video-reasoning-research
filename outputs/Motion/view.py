"""Build a file:// case viewer. The data stay local and the only image sources are the locked sheets."""
import json,re
from pathlib import Path
from score import table,group
from corpus import np,cv,load
from prompts import ARMS
def contour(mask):
    polys,_=cv.findContours(mask.astype('uint8'),cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)
    return ' '.join('M'+' '.join('%d,%d'%(x,y)for x,y in cv.approxPolyDP(poly,.85,True).reshape(-1,2))+'Z'
                    for poly in polys if len(poly)>1)
def build():
    info=load('runtime.json')
    movies=load('movies.json');labels=load('labels.json');clips=load('clips.json');paths=load('paths.json')
    choices=table('trials.csv');numbers={(r['id'],r['axis']):r for r in table('motion.csv')}
    tracks={r['id']:r for r in table('tracking.csv')if r['method']=='estimate'}
    templates={};actual={}
    with open('predictions.jsonl',encoding='utf-8')as f:
        for line in f:
            p=json.loads(line)
            message=p['prompt'].split('<|im_start|>user\n',1)[1].split('<|im_end|>',1)[0]
            message=message.replace('<|vision_start|><|image_pad|><|vision_end|>','')
            literal=re.search(r'Horizontal [+-]\d+\.\d+, vertical [+-]\d+\.\d+\.',message)
            number=literal.group(0) if literal else ''
            template=message.replace(number,'~~VECTOR~~') if number else message
            number_id=templates.setdefault(template,len(templates))
            key=(p['id'],'xy'[p['axis']],p['form'],p['arm'],p['order'],p['rev'])
            assert template.replace('~~VECTOR~~',number)==message
            actual[key]=[number_id,number,*p['scores'],p['answer']]
    objects={}
    for m in movies:
        key=m['id'];g=labels[key];v=g['video'];clip=clips[v]
        masks=np.load('masks/'+v+'.npz')['m']
        t=tracks[key]
        p=paths[key]
        objects[key]=dict(frames=clip['frames'],source=clip['source'],target=g['object'],
           marker=m['anchor'],panel=clip['group'],visible=[contour(unit==g['object'])for unit in masks],
           xy=p['estimate']['xy'],reference=p['centroid']['xy'],inside=[v==g['object']for v in p['estimate']['mask_id']],
           other=[0<int(v)<255 and int(v)!=g['object']for v in p['estimate']['mask_id']],
           hits=int(t['hit_nonmiddle']),both=int(t['both']),anchors=t['other_any'])
    cases=[]
    for (key,u,form),rows in group(choices,'id','axis','form').items():
        motion=numbers[key,u]
        rows.sort(key=lambda r:(r['order'],r['rev']))
        o=objects[key]
        lookup={a:[r[r[a]]for r in rows]for a in ARMS}
        ties={a:[int(r[a+'_tie'])for r in rows]for a in ARMS}
        truth=[r[r['truth']]for r in rows]
        strict={a:int(lookup[a]==truth)for a in ARMS}
        flags=['main' if o['panel']=='main'else 'opposite']
        if not o['both']:flags.append('drift')
        if o['anchors']=='1':flags.append('other')
        if motion['estimate_ok']=='0':flags.append('miss')
        if motion['estimate_ok']=='0' and motion['guided_ok']=='1':flags.append('guided')
        if motion['guided_ok']=='0'and motion['grid_ok']=='1':flags.append('head')
        if strict['exact'] and not strict['estimate']:flags.append('fix')
        if not strict['exact'] and strict['estimate']:flags.append('loss')
        if not strict['exact']:flags.append('interpret')
        if not strict['text_exact']:flags.append('text')
        if any(a==b and c!=b for a,b,c in zip(lookup['image'],truth,lookup['wrong'])):flags.append('override')
        if strict['explicit_exact'] and not strict['exact']:flags.append('clarify')
        if not strict['explicit_exact'] and strict['exact']:flags.append('clarify_loss')
        vector={k:float(motion[k])if motion[k]else None for k in ['reference','estimate','guided','guided_path','grid','trajectory','scene','lk']}
        evidence={a:[actual[key,u,form,a,int(r['order']),int(r['rev'])]for r in rows]for a in ARMS}
        cases.append(dict(key=f'{key}-{u}-{form}',id=key,axis=u,form=form,flags=flags,vector=vector,evidence=evidence,
                          answers=lookup,truth=truth,tie=ties,orders=[rows[0]['A'],rows[0]['B']]))
    summary=[r for r in table('results.csv')if r['scope']=='main']
    report=dict(objects=objects,cases=cases,primary=load('primary.json'),summary=summary,arms=list(ARMS),templates=list(templates))
    template=Path('viewer.html.in').read_text(encoding='utf-8')
    text=template.replace('@@DATA@@',json.dumps(report,separators=(',',':')).replace('</','<\\/'))
    destination=Path('Explore.html');destination.write_text(text,encoding='utf-8')
    print('Bundled',len(cases),'cases in',destination.stat().st_size,'bytes')
if __name__=='__main__':build()
