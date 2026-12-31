"""Frozen E37 prompts. The result interpreter and scoring code are separate."""
from itertools import product
METRICS=('start','length','count')
OPERATORS=('min','max')
FORMS=('id','row','letter')
CORE=('forward','reverse','renamed','reverse_renamed')
TRANSFORMS=CORE+('rows','letters','paraphrase','mentions')
STAGES=('id','row','letter','given_id','given_row','given_letter','field','operator','input1','input2','recipe')
CONTROLS=('visual_id','visual_row','visual_letter','text_id','text_row','text_letter','wrong_id')
TIE='X'
REQUEST={
 'start':('Which event type starts earlier?','Which event type starts later?'),
 'length':('Which event type lasts for fewer frames in total?','Which event type lasts for more frames in total?'),
 'count':('Which event type occurs fewer times?','Which event type occurs more times?')}
OTHER={
 'start':('Whose first appearance comes before the other one?','Whose first appearance comes after the other one?'),
 'length':('Whose combined time on screen is shorter, measured in frames?','Whose combined time on screen is longer, measured in frames?'),
 'count':('Which one happens less often?','Which one happens more often?')}
def schedule():
    for mode in TRANSFORMS:
        for metric in METRICS:
            for op in OPERATORS:
                for stage in STAGES+(CONTROLS if mode in CORE[:2]else ()):
                    yield mode,metric,op,stage
    for mode in ('tie','tie_reverse'):
        for op in OPERATORS:
            for stage in STAGES:
                yield mode,'count',op,stage
def reverse(mode):return 'reverse' in mode
def given_frames(stage):return not stage.startswith('text_')
def alias(r,mode):
    # Both members of the requested pair change their ID, row or letter. Third row stays fixed.
    pair=r['tie']if mode.startswith('tie')else r['pair']
    n=r['frames'];out=[]
    for item in r['events']:
        times=item['spans']
        if reverse(mode):times=[[n-1-b,n-1-a]for a,b in times[::-1]]
        out.append(dict(title=item['title'],id=item['id'],row=item['row'],letter=item['letter'],
                        start=times[0][0],length=sum(b-a+1 for a,b in times),count=len(times)))
    i,j=pair
    k='id' if 'renamed'in mode else 'row' if mode=='rows' else 'letter'if mode=='letters' else None
    if k:out[i][k],out[j][k]=out[j][k],out[i][k]
    return out,(j,i)if mode=='mentions'else(i,j)
def fact_table(events,visual):
    text='Row | ID | Choice | '
    if not visual:text+='start | length | count | '
    text+='Source action'
    for e in sorted(events,key=lambda e:e['row']):
        text+='\n'+e['row']+' | '+e['id']+' | '+e['letter']+' | '
        if not visual:text+=' | '.join(str(e[m])for m in METRICS)+' | '
        text+=e['title']
    return text
def report(form,e):
    what=dict(id='event ID',row='table row number',letter='choice letter')[form]
    opts=sorted(x[form]for x in e)+[TIE]
    return 'Return the '+what+'. Use X for a tie. Reply with just one token from '+', '.join(opts)+'.',opts
def prompt(r,mode,metric,op,stage):
    e,(i,j)=alias(r,mode);a,b=e[i],e[j]
    view=stage.startswith('visual_')
    pid=a['id'];qid=b['id']
    lead=('These 15 sampled frames are in playback order. 'if given_frames(stage)else'')
    lead+='Each event ID denotes one action type. Source action names stay fixed even in reversed playback.\n'
    if not view:
        lead+=('Use the verified playback log. start = first frame (from 0), length = total frames across all occurrences, count = number of occurrences.\n')
    log=fact_table(e,view)
    query='\nCompare ID '+pid+' with ID '+qid+'. '+(OTHER if mode=='paraphrase'else REQUEST)[metric][OPERATORS.index(op)]
    form=stage.split('_')[-1]
    step=''
    if stage.startswith(('given_','wrong_')):
        # Controlled intervention only. The cue is a full action title, never its code.
        if a[metric]==b[metric]:tip='TIE'
        else:
            take_a=(a[metric]<b[metric])==(op=='min')
            if stage=='wrong_id':take_a=not take_a
            tip='"'+(a if take_a else b)['title']+'"'
        step='\nThe supplied selection is '+tip+'. Report that selection without recomputing it.'
    if stage=='recipe':
        step='\nThe required calculation is '+op+' of '+metric+' over IDs '+pid+' and '+qid+'.'
        form='id'
    if stage=='field':
        directive='Which value should be compared? Reply with just one token from start, length, count.'
        valid=list(METRICS)
    elif stage=='operator':
        directive='Does the question ask for the smaller (min) or larger (max) value of the relevant field? Reply with just min or max.'
        valid=list(OPERATORS)
    elif stage in ('input1','input2'):
        valid=sorted(x['id']for x in e)
        directive='Copy the '+('first'if stage=='input1'else'second')+' ID named in the comparison question. Reply with just one token from '+', '.join(valid)+'.'
    else:
        directive,valid=report(form,e)
    return lead+log+query+step+'\n'+directive,valid
