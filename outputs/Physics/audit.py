"""Sensitivity only. Never changes live routing or primary scores. No ground truth is used here."""
from policy import *
def extra(row,question):
    val=parse(row)
    if val:return val
    s=re.sub(r'[\x60*#]','',row['output']).strip()
    # Explicit tagged choice on the last line, including the option text.
    line=s.splitlines()[-1].strip() if s else ''
    opts={m[1]:m[2].strip() for m in re.finditer(r'^\(([A-D])\)\s*([^\n]+)',question,re.M)}
    marks=re.findall(r'\(([A-D])\)',line)
    if len(marks)==1:
        v=marks[0]
        if re.fullmatch(r'\('+v+r'\)\s*'+re.escape(opts.get(v,''))+r'[.!]?',line,re.I):return v
        if re.search(r'(?i:answer|choice|pick|guess|option)(?:\s+(?:is|would be))?[\s:=]*\('+v+r'\)\s*'+re.escape(opts.get(v,''))+r'[.!]?$',line,re.I):return v
    m=re.search(r'(?i:answer|choice|pick|guess|option)(?:\s+(?i:is|would be))?[\s:=]*\(?([A-D])\)?[.!]?$' ,line)
    if m:return m[1]
    for letter,option in opts.items():
        if len(option)>1 and line.rstrip('.!').casefold()==option.casefold():return letter
    return None
if __name__=='__main__':
    from collections import Counter
    cases=json.loads(Path('cases.json').read_text())
    for t in tags:
        rs=[v for v in records(Path('runs',t+'.jsonl')) if v['phase']==4 and not parse(v)]
        if rs:print(t,len(rs),Counter(v['arm']for v in rs if not extra(v,cases[v['id']]['question'])))

