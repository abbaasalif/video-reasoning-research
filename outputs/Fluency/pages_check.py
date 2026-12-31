"""Check offline reading paths and local references without navigating or calling a browser."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
import csv,json,re
ROOT=Path(__file__).resolve().parent
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.ids=set();self.lang=False;self.broken=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id'in a:
            assert a['id'] not in self.ids,a['id']
            self.ids.add(a['id'])
        if tag=='html':self.lang=a.get('lang')=='en'
        for key in ['href','src']:
            if key not in a:continue
            url=a[key]
            if tag!='a':assert not urlsplit(url).scheme and not url.startswith('//')
            self.links.append(url)
def check():
    pages={};totals=Counter();seen={}
    for name in ['Findings.html','Appendix.html','reading.html','Explore.html']:
        source=ROOT/name;p=Links();p.feed(source.read_text(encoding='utf8'));p.close()
        assert p.lang and p.links and len(p.ids)>0
        pages[source]=p
    def verify(source,href):
        u=urlsplit(href)
        if u.scheme:
            assert u.scheme=='https'
            totals['external_source_links']+=1;return
        assert not u.netloc
        path=(source.parent/unquote(u.path)).resolve()if u.path else source
        if not path.is_relative_to(ROOT):
            assert path.is_relative_to(ROOT.parent/'Operators')or path==ROOT.parents[1]/'research'/'fluency_check.py'
            totals['prior_project_links']+=1
            if not path.exists()and path.is_relative_to(ROOT.parent/'Operators'):return
        assert path.is_file(),(source.name,href,path)
        if u.fragment:
            if path.name=='Explore.html':
                k,tag,mode,media,p,w,q,o=u.fragment.split('/')
                assert re.fullmatch('F[0-9]{3}',k)
                if k not in seen:
                    data=json.loads((ROOT/'cases'/(k+'.js')).read_bytes()[len('loadEvidence('):-3])
                    seen[k]={name:set(rec['results'])for name,rec in data.items()if name.startswith(('extra_','main_'))}
                d=seen[k][('extra'if mode=='extra'else 'main')+'_'+tag]
                assert '/'.join([mode,media,p,w,q,o])in d
                totals['question_links']+=1
            elif path in pages:assert u.fragment in pages[path].ids,(href,path)
        totals['local_links']+=1
    for file,p in pages.items():
        for href in p.links:verify(file,href)
    for suffix,columns in [('stability_examples.csv',('first','second')),('examples.csv',('path',))]:
        f=ROOT/suffix
        with f.open(encoding='utf8',newline='')as stream:
            for row in csv.DictReader(stream):
                for col in columns:verify(f,row[col])
    for f in ROOT.rglob('*.md'):
        for href in re.findall(r'\[[^\n\]]*\]\(([^)\n]*)\)',f.read_text(encoding='utf8')):
            verify(f,href)
    for name,section in [('chart.js','Findings.html'),('casebook.js','Explore.html')]:
        js=(ROOT/name).read_text(encoding='utf8')
        for ident in set(re.findall(r'(?:get|el|set|text|getElementById)\("([\w-]+)"',js)):
            assert ident in pages[ROOT/section].ids,(name,ident)
    print('Offline references',dict(totals))
if __name__=='__main__':check()
