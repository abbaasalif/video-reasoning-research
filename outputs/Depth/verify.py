"""Solve rendered prompts without labels. SQLite selectors and reverse-time key tracing."""
from trial import *
import sqlite3
def solve(text):
    sql=sqlite3.connect(':memory:')
    sql.execute('create table r(s integer primary key,e integer unique,j text,a text)')
    sw=[];notes={};init=dict(re.findall(r'(\w+)=(\w+)',text.split('Initial keys: ')[1].splitlines()[0]))
    assert len(init)==len(set(init.values()))==4
    for line in text.splitlines():
        if not re.match('^[0-9]',line):continue
        entry,_,note=line.partition(' | ')
        s,e,j,a=entry.split()
        if e=='swap':
            sw.append((int(s),j,a))
            if note:notes[int(s)]=dict(re.findall(r'(\w+)=(\w+)',note))
        else:sql.execute('insert into r values(?,?,?,?)',(int(s),int(e),j,a))
    def rows(q,*args):return list(sql.execute('select s,e,j,a from r '+q,args))
    starts=[r[0] for r in rows('')]+[t for t,x,y in sw]
    assert len(starts) in (32,96) and len(set(starts))==len(starts)
    def back(name,t):
        for at,u,v in reversed(sw):
            if at<=t:name={u:v,v:u}.get(name,name)
        return init[name]
    for t,slots in notes.items():assert slots=={h:back(h,t) for h in init}
    def holder(key,t=1000):
        result,=[h for h in init if back(h,t)==key]
        return result
    q=text.splitlines()[-4]
    nums=list(map(int,re.findall(r'\d+',q)));jobs=re.findall(r'\b(ping|scan|bell)\b',q)
    if q.startswith('Who sent'):
        sel=rows('where s=?',*nums)
    elif 'fourth latest' in q:sel=rows('where e<=? order by e desc limit 1 offset 3',*nums)
    elif 'fourth earliest' in q:sel=rows('where s>=(select e from r where s=?) order by s limit 1 offset 3',*nums)
    elif 'gap' in q:sel=rows('where s>=(select e from r where s=?) and e<=? order by s limit 1 offset 2',*nums)
    elif 'sharing' in q:
        v=rows('where s=?',*nums)[0]
        def intersect(r):return len(set(range(r[0],r[1]))&set(range(v[0],v[1])))
        sel=[max((r for r in rows('') if r!=v),key=lambda r:(intersect(r),-r[0]))]
        assert intersect(sel[0])>0
    elif q.startswith('Who holds'):
        ans=holder(q.split()[3]);sel=None
    elif q.startswith('Find'):
        p=rows('where j=? order by s limit 1 offset ?',jobs[0],nums[0]-1)[0]
        joint='called P' in q
        z=rows('where j=? and s>=? order by s limit 1 offset ?',jobs[1],p[1],nums[1]-1 if joint else 1)[0]
        if joint:
            ans=holder(back(p[3],p[0]),z[1]);sel=None
            if 'Verified event' in text:
                spec=text.split('Verified event times: ')[1].splitlines()[0]
                assert list(map(int,re.findall(r'\d+',spec)))==[*p[:2],*z[:2]]
        else:
            sel=rows('where j=? and not (s>=? or e<=?) order by e desc limit 1',jobs[3],z[1],z[0])
    elif q.startswith('A note'):
        match=rows('where j=? and s between ? and ?',jobs[0],*nums)
        assert len(match)==2
        possible={holder(back(a,s)) for s,e,j,a in match}
        ans=possible.pop() if len(possible)==1 else 'undetermined';sel=None
    else:raise ValueError(q)
    if sel is not None:
        assert len(sel)==1
        ans=sel[0][3]
    options={y:x for x,y in re.findall(r'([A-E])\. (\w+)',text.splitlines()[-2])}
    assert len(options)==5
    sql.close()
    return options[ans]
def check():
    jobs=records(Path('requests.jsonl'))
    out={j['id']:solve(j['prompt']) for j in jobs}
    refs=records(Path('labels.jsonl'))
    assert len(out)==len(refs)==len({x['prompt'] for x in jobs})==720
    assert out=={r['id']:r['target'] for r in refs}
    ref={r['id']:r for r in refs}
    for x in refs:
        a=x['id'];k=x['kind']
        if k=='edit':assert x['target']!=ref[x['key']+'-identity']['target']
        if k.startswith('suffix_'):assert x['target']==ref[a.replace('96-suffix_','32-')]['target']
        if k in ('states','times','both'):assert x['target']==ref[x['key']+'-joint']['target']
    print('720 independent solutions verified. Checked route hints, edits, labels and padding.')
if __name__=='__main__':check()

