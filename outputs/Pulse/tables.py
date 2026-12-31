from score import *
import statistics
def build():
    scores=rows('scores');trials=rows('trials');p=rows('paired')
    assert len(trials)==3456
    data={(v['model'],v['family'],v['method']):v for v in scores}
    comp={(v['model'],v['family'],v['baseline']):v for v in p}
    o=[]
    def put(s):o.append(s+'\n')
    def tab(header,values):
        put('| '+' | '.join(header)+' |\n|'+'---|'*len(header)+'\n'+'\n'.join('| '+' | '.join(map(str,v))+' |'for v in values))
    methods=['Uniform','Raw','Chronicle','Motion','DINO','Burst']
    label={'all':'All models','hosted':'Hosted','open':'Open weights',**models}
    title=dict(zip(arms,methods))
    fmt=lambda x:f'{float(x):+.1f}'if float(x)else '0.0'
    def contrast(c):return [c.get('gained',c.get('gains')),c.get('lost',c.get('losses')),fmt(c['delta']),fmt(c['low'])+' to '+fmt(c['high'])]
    def row(m='all',f='all'):
        return [label[m] if f=='all'else f.title(),data[m,f,arms[0]]['n'],*[data[m,f,a]['correct']for a in arms],*contrast(comp[m,f,'previous'])]
    head=['Trials per arm',*methods,'Gained','Lost','Δ pp','95% interval']
    put('# Pulse results on 48 real recordings')
    put('[Findings](Findings.md) · [Evidence viewer](Study.html) · [Methods](Methods.md) · [Every answer](trials.csv)')
    put('Method columns show counts of correct answers unless marked otherwise. The paired comparison is Burst minus Chronicle. Each model sees the same 48 questions under all six conditions. Intervals resample clips and are in percentage points.')
    tab(['Model',*head],[row(k)for k in label])
    put('## Accuracy')
    tab(['Policy','Overall','Hosted','Open weights'],[[title[a],*[str(data[m,'all',a]['accuracy'])+'%'for m in ('all','hosted','open')]]for a in arms])
    put('## What did each change contribute?')
    put('DINO versus Motion measures the contribution of the DINOv3 distances and a refitted metric. Burst versus DINO changes temporal selection. Motion versus Chronicle changes both the detector and the tracker. These effects need not transfer to other models or tasks.')
    tab(['Group','Policy','Comparator','Gains','Losses','Δ pp','95% interval'],[[label[r['group']],title[r['method']],title[r['baseline']],*contrast(r)]for r in rows('contrasts')if r['family']=='all'and r['group'] in ('all','hosted','open')])
    put('## Matched evidence')
    put('A repeated sheet has an identical JPEG hash and prompt. A changed prediction in such a pair reflects variation across calls. Overlap counts shared source frames out of twelve.')
    tab(['Policy','Comparator','Identical','Videos','Trials','Changed answers','Gained','Lost','Mean overlap'],[[title[r['method']],title[r['baseline']],'Yes'if int(r['identical_sheet'])else 'No',*[r[k]for k in ('videos','n','changed','gained','lost','overlap')]]for r in rows('repeatability')if r['group']=='all'])
    put('## Transfer by tag')
    for m in ['all','hosted','open']:
        put('### '+label[m])
        tab(['Tag',*head],[row(m,f)for f in families])
    put('## Camera subgroups')
    tab(['Group','Camera',*head],[[label[r['group']],r['camera'],r['n'],*[r[a]for a in arms],*contrast(r)]for r in rows('subgroups')if r['group']in ('all','hosted','open')and r['baseline']=='previous'])
    put('## Errors by checkpoint')
    put('Each tag column counts Burst errors out of six. The last column counts clips missed under every policy. The [failure ledger](mistakes.csv) gives each incorrect option and the conditions which answered correctly.')
    tab(['Model',*[f.title()for f in families],'Invalid','Always wrong'],[[models[t],*[6-int(data[t,f,'burst']['correct'])for f in families],data[t,'all','burst']['invalid'],sum(not any(int(r['correct'])for r in trials if r['model']==t and r['clip']==k)for k in labels)]for t in tags])
    put('## Every video')
    put('Select a clip ID to replay the source and inspect the prompts, responses and bursts.')
    tab(['Clip','Tag','Camera',*methods,'Gained','Lost','Max gap (s)'],[['['+r['clip']+'](Study.html#'+r['clip']+')',r['family'],r['camera'],*[r[a]for a in arms],r['gains'],r['losses'],r['max_gap']]for r in sorted(rows('clips'),key=lambda r:(int(r['burst']),int(r['delta'])))])
    put('## Exclusion checks')
    tab(['Removed tag','Trials per arm',*methods,'Δ pp'],[[r['omitted'],r['n'],*[r[a]for a in arms],fmt(r['delta_pp'])]for r in rows('excluded')if r['group']=='all'])
    put('## Answer stability')
    tab(['Group','Cases','Same across six','Changed vs Chronicle','A','B','C'],[[label[r['group']],*[r[x]for x in ['n','same','changed_previous','A','B','C']]]for r in rows('stability')])
    put('Choice counts are for Burst. Each correct letter appears sixteen times per model. An unchanged prediction may be right or wrong.')
    put('## Action intervals')
    put('Short is under one second, medium one to under three, long at least three. Overlapping intervals can count the same frame. Actions need not be relevant to the question.')
    tab(['Duration','Policy','Intervals','Missed','One frame','Two or more','Hit rate'],[[r['bin'],title[r['method']],r['events'],r['zero'],r['one'],r['multiple'],r['coverage']+'%']for r in rows('coverage')if r['camera']=='all'])
    put('## Temporal spacing')
    tab(['Policy','Mean largest gap (s)','Mean gaps under 350 ms'],[[title[a],*[round(statistics.mean(float(x[k])for x in rows('timing')if x['arm']==a),2)for k in ('maxgap','close')]]for a in arms])
    put('## Region detection and identity continuity')
    put('Previous is Chronicle. DINO and Burst share the same tracker. Covered links have matched regions at both endpoints. Retained means those matches kept an ID. Conditional and overall divide retained links by covered links and all links, respectively. Rows prefixed with boxes use shuffled reference boxes separately from QA.')
    tab(['Camera','Tracker','Matches','Recall','Links','Covered','Retained','Conditional','Overall'],[[r['camera'],r['mode'],r['matches']+'/'+r['boxes'],r['recall']+'%',r['links'],r['covered'],r['same'],r['conditional']+'%',r['overall']+'%']for r in rows('tracking_summary')if not r['mode'].startswith('gap')])
    put('### One missing step with supplied boxes')
    tab(['Camera','Tracker','Bridges','Recovered','Rate'],[[r['camera'],r['mode'],r['gaps'],r['recovered'],r['gap_pct']+'%']for r in rows('tracking_summary')if r['mode'].startswith('gap')])
    put('### Where tracking still fails')
    put('Post-hoc size bins use fractions of the full frame. Small is under 1%, medium is 1% to under 10%, and large is 10% or more. Person uses the exact reference label. Other pools all remaining labels. These rows show separate groupings, so they should not be added together.')
    tab(['Policy','Size or label','Boxes','Matched','Recall'],[[title[r['mode']],r['group'],r['boxes'],r['matched'],r['pct']+'%']for r in rows('object_recall')])
    put('Apparent displacement is the center displacement between two annotations divided by the square root of the earlier box area in the index image. Low is below 0.1, moderate is from 0.1 to under 0.5, and high is 0.5 or more. It includes camera movement. This is displacement per observation, not a velocity estimate. Same sample counts reference links falling on a single indexed frame.')
    tab(['Policy','Group','Links','Same sample','Covered','Retained','Conditional','Overall'],[[title[r['mode']],r['group'],r['links'],r['same_sample'],r['covered'],r['retained'],r['conditional']+'%',r['overall']+'%']for r in rows('object_links')])
    put('## Recorded checkpoints')
    tab(['Label','Identifier','Quantization','Revision or API'],[[models[t],r['model'],r.get('quant','provider'),r.get('revision','API')]for t in tags for r in [records(Path('runs',t+'.jsonl'))[0]]])
    Path('Tables.md').write_text('\n'.join(o),encoding='utf8')
if __name__=='__main__':build()
