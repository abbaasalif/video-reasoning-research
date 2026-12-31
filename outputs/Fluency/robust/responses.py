"""E39. Full-string readers only. This module never sees the wording, reference event or numbers."""
import re,unicodedata
from questions import NAMES,BIGGER,OPS,FIELDS,STYLES
def clean(text):
    t=unicodedata.normalize('NFKC',text).casefold()
    t=' '.join(t.split())
    t=t.replace('**','').strip(' "\'‘’“”\x60.')
    return t.strip()
def natural(text,part,style,strict=False):
    t=clean(text)
    if not strict:
        t=re.sub(r'^(?:use|choose|compare|take|select) (?:the )?|^the ','',t)
    elif style=='sentence':
        if not t.startswith('use the '):return None
        t=t[8:]
    if part=='order':
        for x,y in BIGGER.items():
            if t==y+(' value' if strict and style=='sentence'else '') or (not strict and t==y+' value'):return x
    elif part=='amount' or part.startswith('ask_'):
        for x,y in NAMES.items():
            if t==y:return x
    else:
        for q,label in NAMES.items():
            for o,op in BIGGER.items():
                if t==op+' '+label and (part=='joint' or part==o):return [q,o]
    return None
def legacy_parse(text,part):
    t=clean(text).strip('() ')
    t=' '.join(t.replace(',',' ').split())
    if part=='word_q':return t if t in FIELDS else None
    if part=='word_o':return t if t in OPS else None
    for q in FIELDS:
        for o in OPS:
            if t==o+' '+q and (part=='o_first' or part=='given_'+o):return [q,o]
def read_reply(row,ids=(),strict=False):
    _,_,_,_,_,style,part=row['key']
    if row['stop']!='eos':return None
    t=row['prefix']+row['reply']
    if style=='id':
        s=clean(t)
        if not strict:s=re.sub(r'^id\s*[:=]?\s*','',s).strip()
        return s.upper() if s.upper() in ids else None
    if style=='legacy':return legacy_parse(t,part)
    return natural(t,part,style,strict)
def checks():
    for style in STYLES:
        for q,v in NAMES.items():
            for o,s in BIGGER.items():
                assert natural('Use the '+s+' '+v+'.','joint',style)==[q,o]
                assert natural(s+' '+v,'joint',style)==[q,o]
                assert natural(' **'+s+'**\n'+v,o,style)==[q,o]
                assert natural('Use the '+s+' value.','order',style)==o
                assert natural('the '+v,'amount',style)==q
                assert natural(s+' '+v+' or another option','joint',style)==None
                assert natural('not '+s+' '+v,'joint',style)==None
                assert natural(s+' '+v,('min'if o=='max'else'max'),style)==None
                assert natural('smaller larger','order',style)==None
                assert natural('The '+v+' is longer','amount',style)==None
                assert legacy_parse('('+o+', '+q+')','o_first')==[q,o]
    assert read_reply(dict(key=[None]*5+['phrase','min'],prefix='smaller',reply=' count',stop='cap'))==None
    assert read_reply(dict(key=[None]*5+['id','direct'],prefix='',reply='ID: X',stop='eos'),['Y','X'])=='X'
    print('Response reader tests passed.')
if __name__=='__main__':checks()
