"""E39 addendum. Keep the original response grammar and change only instructions and placement."""
import base_questions as old
from base_questions import FIELDS,OPS,WORDS,NAMES,BIGGER,CORE,CAP,material,PLAYS,header,facts
from itertools import product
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
