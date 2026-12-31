from vision import *
import shutil
cases=json.load(open('../Compare/cases.json'))
pos=['left','center','right']
for k,r in list(cases.items()):
    t=json.load(open('tracks/'+k+'.json'));s=t['seed'];st=t['scores']
    dst={x:r[x] for x in ['key','question','split','info','indices','uniform','adaptive','evolve']}
    for m in ['uniform','adaptive','evolve']:
        f=Path('cache',r[m]+'.jpg');shutil.copyfile('../Compare/'+str(f),f)
    start=pos[s['index']]
    orig=f"Start {start} by {s['cue']} in {s['support']}/{s['total']} frames. "+('' if s['verified'] else 'Low support. Recheck the start. ')
    actions=t['actions']
    for c in 'BC':actions[c]['summary']+=' '+orig
    for c,i in zip('DEF',t['peaks']):actions[c]['summary']+=f' Centered at F{i}.'
    conflict=st['forward']!=st['reverse']
    journal=orig+f"Forward ends {pos[st['forward']]}, reverse ends {pos[st['reverse']]}. "
    if s['verified']:
        journal+=f"After checking accelerations, separation and missing detections between anchors, the revised track ends {pos[st['stitched']]}. "
    journal+=f"{len(t['edits'])} disputed segments replaced. "+('Conflicting endpoints. Inspect the crossing evidence.' if conflict else 'Both directions agree but can share errors.')
    dst.update(actions=actions,memo=t['memo'],origin=orig,journal=journal,conflict=conflict,seed_ok=s['verified'],uncertain=max('DEF',key=lambda c:actions[c]['quality']))
    cases[k]=dst
Path('cases.json').write_text(json.dumps(cases,indent=1))
