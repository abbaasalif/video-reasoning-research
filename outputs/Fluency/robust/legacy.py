"""Frozen E38 tasks. No references, winners or scores are generated here."""
from itertools import product
FIELDS=('start','end','length','count')
OPS=('min','max')
PROGRAMS=tuple(' '.join(q)for q in product(FIELDS,OPS))
CODE=('quantity','comparison','program')
PLAIN=('word_q','word_o')
SEQUENCE=('q_first','o_first')+tuple('given_'+x for x in FIELDS+OPS)
WORDS={
    'short':{
        'start':('Which event type starts earlier?','Which event type starts later?'),
        'end':('Which event type finishes earlier?','Which event type finishes later?'),
        'length':('Which event type lasts for fewer frames in total?','Which event type lasts for more frames in total?'),
        'count':('Which event type occurs fewer times?','Which event type occurs more times?')},
    'alternate':{
        'start':('Whose first occurrence begins before the other type first appears?','Whose first occurrence begins after the other type first appears?'),
        'end':('Whose final occurrence ends before the other type disappears for the last time?','Whose final occurrence ends after the other type disappears for the last time?'),
        'length':('If you add up all its occurrences, which type is active for less time in frames?','If you add up all its occurrences, which type is active for more time in frames?'),
        'count':('Which type has the smaller number of separate occurrences?','Which type has the larger number of separate occurrences?')}}
def schedule():
    # key = playback, wording, target field, target operator, interface, probe
    for play in ('forward','reverse'):
        for wording in ('short','alternate'):
            for q,o in product(FIELDS,OPS):
                for book in ('A','B'):
                    for part in CODE:yield play,wording,q,o,book,part
                for part in PLAIN+SEQUENCE+('direct',):yield play,wording,q,o,'words',part
        for q,o in product(FIELDS,OPS):
            for book in ('A','B'):
                for part in CODE:yield play,'copy',q,o,book,part
    for play,q,o in product(('forward','reverse'),FIELDS,OPS):
        for part in CODE+PLAIN:yield play,'text',q,o,('A'if part in CODE else 'words'),part
def reverse(play):return play=='reverse'
def given_frames(wording):return wording!='text'
def facts(r,play):
    out={}
    for e in r['events']:
        spans=e['spans'];n=r['frames']
        if reverse(play):spans=[(n-b-1,n-a-1)for a,b in spans[::-1]]
        out[e['id']]=dict(start=spans[0][0],end=spans[-1][1],length=sum(b-a+1 for a,b in spans),count=len(spans))
    return out
def context(r,play,wording):
    lines=[]
    if given_frames(wording):lines.append('These 15 sampled frames are in playback order.')
    lines+=['Use the verified playback log. Each ID denotes one action type. Source names stay fixed even in reversed playback.',
            'start = first frame of the first occurrence, end = final frame of the last occurrence, length = total active frames across all occurrences, count = number of occurrences.',
            'Frames start at 0. min selects the smaller value and max selects the larger value.',
            'ID | start | end | length | count | Source action']
    data=facts(r,play)
    for e in r['events']:
        key=e['id']
        lines.append(' | '.join([key]+[str(data[key][m])for m in FIELDS]+[e['title']]))
    return '\n'.join(lines)+'\n'
def prefix(part):return part[6:] if part.startswith('given_')else ''
def prompt(r,play,wording,q,o,book,part):
    s=context(r,play,wording)
    a,b=r['pair']
    s+=f'Compare ID {a} with ID {b}. '
    if wording=='copy':s+=f'The required operation is given. Use quantity {q} and comparison {o}.'
    else:s+=WORDS['short' if wording=='text'else wording][q][OPS.index(o)]
    if part in CODE:
        choices=r['menus'][book][part]
        goal={'quantity':'the quantity','comparison':'the comparison','program':'both the quantity and the comparison'}[part]
        s+='\nSelect '+goal+' for this operation. Return only the matching letter from this list.'
        for name,tag in choices.items():s+='\n'+tag+' = '+name
        opts=list(choices.values())
    elif part=='word_q':
        s+='\nSelect the quantity for this operation. Return only one word from start, end, length, count.'
        opts=list(FIELDS)
    elif part=='word_o':
        s+='\nSelect the comparison for this operation. Return only one word from min, max.'
        opts=list(OPS)
    elif part=='direct':
        opts=sorted((a,b))
        s+='\nReturn only the winning event ID, '+opts[0]+' or '+opts[1]+'.'
    else:
        p=prefix(part)
        qfirst=part=='q_first'or p in FIELDS
        assert part in SEQUENCE
        s+='\nSelect both the quantity and the comparison for this operation. Return only two words separated by a space, '
        s+=('quantity (start, end, length, count) then comparison (min, max).'if qfirst else 'comparison (min, max) then quantity (start, end, length, count).')
        opts=[' '+t for t in (OPS if qfirst else FIELDS)]if p else list(FIELDS if qfirst else OPS)
    return s,opts
