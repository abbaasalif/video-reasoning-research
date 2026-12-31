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

OPTIONS=('last','plain','request','list')
def describe(kind,part):
    if kind=='last':
        shape={'amount':'[quantity]','order':'[smaller or larger] value','joint':'[smaller or larger] [quantity]'}[part]
        ask={'amount':'Which quantity should be compared? Choose from start time, finish time, duration or count.',
             'order':'Does the answer have the smaller or larger value?',
             'joint':'Choose smaller or larger and the quantity to compare from start time, finish time, duration or count.'}
        return 'Describe the calculation, without giving the winning ID. '+ask[part]+f' Give just one sentence in the form "Use the {shape}." Fill in the brackets and omit them.'
    if kind=='plain':
        return {'amount':'Name only the relevant column. Reply with start time, finish time, duration or count.',
                'order':'Which value do we want? Reply with only the word smaller or larger.',
                'joint':'Give just the rule. Write smaller or larger, then the column name (start time, finish time, duration or count).'}[part]
    if kind=='request':
        return {'amount':'I want to answer a question using one column. Tell me which column to use. Just write "Use the" followed by its name (start time, finish time, duration or count).',
                'order':'I want to answer a question by comparing two numbers. Just tell me "Use the smaller value." or "Use the larger value."',
                'joint':'I want to answer a question by comparing the two rows. Give the rule in a short sentence beginning with "Use the smaller" or "Use the larger" followed by the column name. The columns are start time, finish time, duration and count.'}[part]
    if kind=='list':
        return {'amount':'Give only the name of the column to use. Your answer must be one of these four names.\nstart time\nfinish time\nduration\ncount',
                'order':'Say which number to take. Reply with just one of these words.\nsmaller\nlarger',
                'joint':'Give only the calculation. Your answer must be one of these phrases.\n'+'\n'.join(o+' '+q for q in NAMES.values()for o in BIGGER.values())}[part]
    raise KeyError(kind)
def build(r,args):
    media,play,w,q,o,fmt,part=args
    assert media=='matched'and fmt in OPTIONS and part in CORE
    a,b=r['pair']
    intro=header(r,play,False)
    request=f'Compare ID {a} with ID {b}. '
    assert intro.endswith(request)
    instr=describe(fmt,'joint'if part in OPS else part)
    question=(f'The requested operation is given. Use the {BIGGER[o]} {NAMES[q]}.'if w=='copy'else WORDS[w][q][OPS.index(o)])
    prompt=intro[:-len(request)]+instr+'\n'+request+question
    prefix=(('Use the 'if fmt in ('last','request')else '')+BIGGER[part])if part in OPS else ''
    return prompt,prefix,[]
def plan(tag,split,style=None):
    if split=='dev':
        for fmt,q,o,part in product(OPTIONS,FIELDS,OPS,CORE):
            yield 'matched','forward','copy',q,o,fmt,part
        return
    assert style in OPTIONS and split=='test'
    for play,w,q,o,part in product(PLAYS,(*WORDS,'copy'),FIELDS,OPS,CORE):
        yield 'matched',play,w,q,o,style,part
def expected(tag,split):return 160 if split=='dev'else 320
def batch_key(args):return args[0],args[1],args[-2]
