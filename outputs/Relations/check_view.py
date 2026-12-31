"""Offline round trip of every viewer call and all relative links in the public-facing evidence."""
from html.parser import HTMLParser
from pathlib import Path
from collections import defaultdict,Counter
import re,json,hashlib,csv
class Links(HTMLParser):
    def __init__(self,text):
        super().__init__();self.anchors=set();self.hrefs=[]
        self.feed(text);self.close()
    def handle_starttag(self,tag,attrs):
        items=dict(attrs)
        if 'id'in items:
            assert items['id']not in self.anchors,items['id']
            self.anchors.add(items['id'])
        if tag in ('a','img','source'):
            self.hrefs.append(items.get('href')or items.get('src')or'')
        if tag in ('script','link'):assert 'src'not in items and 'href'not in items
def data(p):return json.loads(Path(p).read_bytes())
def rows(p):
    with Path(p).open(encoding='utf-8-sig',newline='')as f:yield from csv.DictReader(f)
def packed(page):
    x='<script type="application/json" id="records">'
    assert page.count(x)==1
    return json.loads(page.split(x,1)[1].split('</script>',1)[0])
def renderable(href,d,html):
    if not href or href.startswith(('https://','http://')):return
    path,_,frag=href.partition('#')
    assert not path or Path(path).is_file(),href
    if not frag:return
    if path=='Explore.html':
        code,*which,probe=frag.split('/')
        q='/'.join(which)
        assert q in d['data'][code]['queries']and probe in d['stage'][q],href
    elif not path or path=='Findings.html':
        assert frag in html.anchors,href
    else:raise AssertionError(href)
def validate(n=144,with_report=True):
    page=Path('Explore.html').read_text(encoding='utf-8')
    view=packed(page)
    scripts=Links(page)
    assert len(view['data'])==n and len(view['order'])==52
    assert view['preview']==(n!=144)
    codes=list(view['data'])
    assert codes==[f'R{i+1:03d}'for i in range(n)]
    shown=Counter();first={}
    raw='predictions.jsonl'if n==144 else'../stream.jsonl'
    choice=rows('choices.csv');programs=rows('programs.csv')
    inputs=data('inputs.json');samples=data('samples.json')
    count=0
    with Path(raw).open(encoding='utf8')as f:
        for k,clip in zip(codes,inputs[:n],strict=True):
            v=view['data'][k];s=samples[k]
            assert k==clip['id']and len(v['raw'])==656 and v['frames']==s['n']and v['indices']==s['indices']
            assert v['seconds']==[s['timestamps'][str(t)]for t in s['indices']]
            assert [e['name']for e in v['events']]==[e['title']for e in clip['events']]
            assert [e['spans']for e in v['events']]==[e['spans']for e in clip['events']]
            seen=set()
            for q in view['order']:
                mode,m,o=q.split('/');reference=next(programs)
                assert [reference[t]for t in ('id','mode','field','request')]==[k,mode,m,o]
                t=reference['truth']
                assert v['queries'][q][:6]==[reference[p]for p in ('truth','first','second','result','pattern','binding')]
                for flag in v['queries'][q][6]:
                    shown[flag]+=1;first.setdefault(flag,k+'/'+q)
                for i,id1,row,letter,start,length,episodes in v['book'][mode]:
                    a=v['events'][i]
                    spans=a['spans']
                    expected=min(x for x,y in spans)if 'reverse'not in mode else v['frames']-1-max(y for x,y in spans)
                    assert [expected,sum(y-x+1 for x,y in spans),len(spans)]==[start,length,episodes]
                    if t==id1:target=[id1,row,letter]
                if t=='X':target=['X']*3
                for stage,pos in view['stage'][q].items():
                    row=next(choice);r=json.loads(next(f))
                    assert r['id']==k and r['key']==[mode,m,o,stage]and pos==r['slot']and pos not in seen
                    seen.add(pos)
                    seq,opts,actual,goal,token,high,ntok,*scores=v['raw'][pos]
                    payload='\n'.join(view['text'][line]for line in view['prompts'][seq])
                    prefix,suffix=view['wrapper']['0'if stage.startswith('text_')else'15']
                    assert prefix+payload+suffix==r['prompt']
                    assert actual==row['chosen']==r['choice']and goal==row['target']
                    assert [r['top_id'],r['top_text']]==view['vocab'][token]and r['top_logit']==high and ntok==r['tokens']
                    assert scores==r['logits']and r['options']==view['options'][opts]
                    assert r['options'][scores.index(max(scores))]==actual
                    if stage not in ('input1','input2','field','operator'):
                        assert goal==target[2 if stage.endswith('letter')else 1 if stage.endswith('row')else 0]
                    count+=1
            assert len(seen)==656
        assert not f.readline()and next(choice,None)is None and next(programs,None)is None
    notes=list(rows('case_notes.csv'));assert len(notes)==len(view['cases'])==26
    checks=0
    for q in rows('binding_choices.csv'):
        if q['tie']!='first':continue
        path='/'.join(q[k]for k in ('mode','field','request'))
        assert view['data'][q['id']]['queries'][path][7]==[q[k]for k in ('chosen_a','chosen_b','result','ok_joint_exact','equal_best')]
        checks+=1
    assert checks==24*n
    for r,(key,desc,freq,total,probe)in zip(notes,view['cases'],strict=True):
        assert key==r['pattern']and freq==int(r['cases'])==shown[key]and desc==r['description']and freq<=total
        if freq:
            assert r['example']=='Explore.html#'+first[key]+'/'+probe
            renderable(r['example'],view,scripts)
        else:assert not r['example']
    links=0
    if with_report:
        report=Path('Findings.html').read_text(encoding='utf-8')
        summary=Links(report)
        for href in scripts.hrefs+summary.hrefs:renderable(href,view,summary);links+=1
        for path in ('Findings.md','README.md','screen.md','diagnostics.md','protocol.md'):
            prose=Path(path).read_text(encoding='utf-8')
            for href in re.findall(r'\]\(([^)\n]+)\)',prose):
                if path=='protocol.md'and href=='../../RESEARCH_LOG.md#e36-axes':continue
                renderable(href,view,summary);links+=1
        assert 'INCOMPLETE'not in report and '<!--OFFLINE_'not in report
    checked=dict(recordings=n,calls=count,questions=n*52,filters=len(notes),links=links,distinct_checks=checks,
                 nonempty=sum(bool(r['example'])for r in notes),matched=True)
    if with_report and n==144:
        checked['hashes']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (
           'Explore.html','Findings.md','Findings.html','README.md','pages.py','explore.py','check_view.py','explorer.html.in','report.html.in')}
        Path('view_check.json').write_bytes((json.dumps(checked,indent=1)+'\n').encode())
    print('Reconstructed all prompts and scores from offline view.',{k:v for k,v in checked.items()if k!='hashes'})
if __name__=='__main__':validate()
