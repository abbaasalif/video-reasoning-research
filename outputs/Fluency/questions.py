"""Study E39. Public prompt schedule. No reference event ID is used to build a question."""
from itertools import product
import legacy
FIELDS=legacy.FIELDS
OPS=legacy.OPS
PLAYS=('forward','reverse')
WORDS={**legacy.WORDS,'new':{
    'start':('Looking only at the first time each action begins, which one gets under way first?',
             'Looking only at the first time each action begins, which one gets under way second?'),
    'end':('When each action is seen for the very last time, which one is over first?',
           'When each action is seen for the very last time, which one is over last?'),
    'length':('Ignoring any gaps between occurrences, which action occupies less of the playback?',
              'Ignoring any gaps between occurrences, which action occupies more of the playback?'),
    'count':('Counting each separate occurrence once, which action happens less often?',
             'Counting each separate occurrence once, which action happens more often?')}}
NAMES=dict(start='start time',end='finish time',length='duration',count='count')
BIGGER=dict(min='smaller',max='larger')
STYLES=('phrase','sentence')
CORE=('amount','order','joint','min','max')
FOLLOW=('ask_min','ask_max')
LEGACY=('word_q','word_o','o_first','given_min','given_max')
FULL=('matched','text','other')
RAW=('bare','names','wrong')
CAP=20
def material(r,context):
    if context in ('text','names'):return None
    return r['other'] if context in ('other','wrong')else r['sheet']
def facts(r,play):return legacy.facts(r,play)
def header(r,play,bare):
    a,b=r['pair']
    if bare:
        lines=['Each ID names one action type. Consider the playback in the order shown. Source names stay fixed even in reverse.',
               'Use the very first start, the very last finish, the total time active excluding gaps, or the number of separate occurrences, as appropriate.']
        for e in r['events']:lines.append(e['id']+' = '+e['title'])
    else:
        lines=['Use the verified playback log. Each ID names one action type. Source names stay fixed even in reverse.',
               'Start time is the first frame of the first occurrence. Finish time is the final frame of the last occurrence.',
               'Duration is the total number of active frames, excluding gaps. Count is the number of separate occurrences.',
               'Frame numbers begin at zero.',
               'ID | Start time | Finish time | Duration | Count | Source action']
        log=facts(r,play)
        for e in r['events']:
            lines.append(' | '.join([e['id']]+[str(log[e['id']][q])for q in FIELDS]+[e['title']]))
    return '\n'.join(lines)+f'\nCompare ID {a} with ID {b}. '
def build(r,args):
    media,play,w,q,o,style,part=args
    if style=='legacy':
        prompt,tokens=legacy.prompt(r,play,w,q,o,'words',part)
        return prompt,legacy.prefix(part),tokens
    query=(f'The requested operation is given. Use the {BIGGER[o]} {NAMES[q]}.'
           if w=='copy' else WORDS[w][q][OPS.index(o)])
    msg=header(r,play,media in RAW)+query+'\n'
    if part=='direct':
        assert style=='id'and w!='copy'
        x,y=sorted(r['pair'])
        return msg+f'Reply with the ID of the action that answers the question. Write just {x} or {y}.','',[]
    assert style in STYLES and media not in RAW
    if part.startswith('ask_'):
        msg+=f'The comparison chosen in the preceding step is "{BIGGER[part[4:]]}".\n'
    msg+='Describe the calculation, without giving the winning ID. '
    if part=='amount' or part in FOLLOW:
        msg+='Which quantity should be compared? Choose from start time, finish time, duration or count. '
        shape='[quantity]'
    elif part=='order':
        msg+='Does the answer have the smaller or larger value? '
        shape='[smaller or larger] value'
    else:
        assert part in ('joint',*OPS)
        msg+='Choose smaller or larger and the quantity to compare from start time, finish time, duration or count. '
        shape='[smaller or larger] [quantity]'
    if style=='phrase':
        msg+=dict(amount='Reply with just the name of the quantity.',
                  order='Reply with just the word smaller or larger.',
                  joint='Reply with just a short phrase, smaller or larger followed by the name of the quantity.')[
                      'order'if part=='order'else 'joint' if part in ('joint',*OPS) else 'amount']
    else:
        msg+=f'Give just one sentence in the form "Use the {shape}." Fill in the brackets and omit them.'
    pfx=(('Use the 'if style=='sentence'else '')+BIGGER[part])if part in OPS else ''
    return msg,pfx,[]
def plan(tag,split,style=None):
    """Unit of work = one complete free generation. Legacy scores reuse the first logit."""
    assert tag in ('qwen','smol')and split in ('dev','test')
    if split=='dev':
        for fmt,q,o,part in product(STYLES,FIELDS,OPS,CORE):
            yield 'matched','forward','copy',q,o,fmt,part
        return
    assert style in STYLES
    for media,play in product(FULL,PLAYS):
        for w,q,o in product(WORDS,FIELDS,OPS):
            for part in CORE+(FOLLOW if media=='matched' else ()):
                yield media,play,w,q,o,style,part
            yield media,play,w,q,o,'id','direct'
        if media=='matched':
            for q,o,part in product(FIELDS,OPS,CORE):
                yield media,play,'copy',q,o,style,part
            if tag=='qwen':
                for w,q,o,part in product(('short','alternate'),FIELDS,OPS,LEGACY):
                    yield media,play,w,q,o,'legacy',part
    for media,play,w,q,o in product(RAW,PLAYS,WORDS,FIELDS,OPS):
        yield media,play,w,q,o,'id','direct'
def batch_key(args):
    media,play,w,q,o,style,part=args
    return media,play,'legacy' if style=='legacy'else 'ordinary'
def expected(tag,split):
    return 80 if split=='dev'else 1184+(160 if tag=='qwen'else 0)
