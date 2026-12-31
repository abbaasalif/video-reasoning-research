"""Verify the compact, offline viewer data against every underlying decision and path."""
import csv,json,re,hashlib,sys
from urllib.parse import urlsplit,unquote
from pathlib import Path
from html.parser import HTMLParser
from panel import read,load,sha,write
from questions import schedule,prefix
from casebook import group_rows
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.ids=set();self.files=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id'in a:
            assert a['id']not in self.ids,a['id']
            self.ids.add(a['id'])
        if tag=='a':self.links.append(a['href'])
        if tag in ('img','link','script','iframe'):
            ref=a.get('src',a.get('href'))
            if ref:self.files.append(ref)
def extract(name,id):
    text=Path(name).read_text(encoding='utf8')
    m=re.search(r'<script type="application/json" id="'+id+'">(.+?)</script>',text,re.S)
    assert m
    return json.loads(m[1])
def verify_pages(db):
    hits=0
    for name in ['Explore.html','Findings.html']:
        html=Path(name).read_text(encoding='utf8')
        parser=Links();parser.feed(html)
        assert '<!--'not in html
        assert all(not urlsplit(h).scheme for h in parser.files)
        for href in parser.links+parser.files:
            link=urlsplit(href)
            if link.scheme:
                assert link.scheme=='https'
                continue
            path=Path(unquote(link.path or name))
            assert path.is_file()and path.resolve().is_relative_to(Path.cwd().resolve()),href
            if link.fragment:
                if path.name=='Explore.html':
                    code,request=link.fragment.split('/',1)
                    assert code in db['data']and request in db['order'],href
                else:assert path.name==name and link.fragment in parser.ids,href
            hits+=1
    for p in ['README.md','Findings.md','screen.md','protocol.md','interpretation.md','word_diagnostic.md']:
        for ref in re.findall(r'\]\(([^()\s]+)\)',Path(p).read_text(encoding='utf8')):
            h=urlsplit(ref)
            if h.scheme:
                assert h.scheme=='https'
                continue
            if h.path=='../../RESEARCH_LOG.md':continue
            if h.path=='manifest.json':continue
            assert Path(h.path).is_file(),(p,ref)
            hits+=1
    return hits
def check(preview=False):
    d=extract('Explore.html','dataset')
    x=load('inputs.json');samples=load('samples.json');flags={z['case']:z for z in read('case_flags.csv')}
    assert len(d['data'])==len(x) and (preview or len(x)==256)
    assert d['filters']==read('case_notes.csv')
    assert d['plan']==[list(z)for z in schedule()]and len(d['order'])==64
    assert set(d['order'])==set(d['qs'])==set(d['slots'])
    questions=0;calls=0;paths=0
    with Path('predictions.jsonl').open(encoding='utf8')as f:
        for r,(k,first),(other,last)in zip(x,group_rows('routes.csv'),group_rows('routes_last.csv'),strict=True):
            row=d['data'][k]
            assert k==other==r['id']and row['indices']==samples[k]['indices']
            assert r['sheet']==sha(Path(f'sheets/{k}.jpg').read_bytes())
            assert all(row[q]==r[q]for q in ('frames','events','pair'))
            assert len(row['answers'])==64 and len(row['raw'])==720
            for idx,key in enumerate(d['order']):
                target,tags,results=row['answers'][idx];item=k+'/'+key
                assert flags[item]['reference']==target and flags[item]['flags'].split()==tags
                questions+=1
                assert len(first[item])==len(last[item])==len(results)
                assert len(set(t[0]for t in results))==len(results)
                for result in results:
                    route=d['routes'][result[0]];paths+=1
                    for ev,pointer in [(first,1),(last,4 if len(result)>4 else 1)]:
                        route_data=ev[item][route]
                        q,returned,slots=result[pointer:pointer+3]
                        assert returned==route_data['answer']and route_data['reference']==target
                        assert slots==[int(t)for t in route_data['slots'].split()]
                        assert all(u in d['slots'][key]for u in slots)
                        calc=' '.join([route_data['quantity'],route_data['comparison']]).strip()
                        assert calc==(''if q<0 else d['programs'][q])
            for slot,m in enumerate(row['raw']):
                raw=json.loads(next(f));pos,opts,top,toplog,n,*logits=m
                assert (k,slot,d['plan'][slot])==(raw['id'],raw['slot'],raw['key'])
                assert raw['logits']==logits and raw['options']==d['options'][opts]
                assert raw['choice']==d['options'][opts][logits.index(max(logits))]
                assert raw['tokens']==n and d['tops'][top]==[raw['top_id'],raw['top_text']]and raw['top_logit']==toplog
                text='\n'.join(d['lines'][u]for u in d['prompts'][pos])
                play,style,field,op,menu,probe=raw['key'];q='/'.join(raw['key'][:4])
                prefix_text,suffix=d['wrappers']['0'if style=='text'else '15']
                assert raw['prompt']==prefix_text+text+suffix+prefix(probe)
                assert d['qs'][q]in text and slot in d['slots'][q]
                calls+=1
        assert not f.readline()
    assert (calls,questions,paths)==(720*len(x),64*len(x),592*len(x))
    batch=dict(verified=True,calls=calls,questions=questions,paths=paths,recordings=len(x),
         templates=len(d['prompts']),answer_lists=len(d['options']),pattern_categories=len(d['filters']))
    if not preview:
        batch.update(local_links=verify_pages(d),hashes={name:sha(Path(name).read_bytes())for name in
            ['Findings.html','Findings.md','Explore.html','README.md','case_notes.csv','case_flags.csv','explorer.html.in','report.html.in','check_view.py','explore.py','pages.py']})
        write('view_check.json',batch)
    print({k:v for k,v in batch.items()if k!='hashes'})
if __name__=='__main__':check('--preview'in sys.argv)
