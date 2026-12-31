"""Render the study report, interactive score chart and appendix from checked local results."""
from pathlib import Path
from markdown_it import MarkdownIt
from html import escape
import hashlib,json,re
md=MarkdownIt('commonmark',{'html':False,'typographer':False}).enable('table')
def read(f):return Path(f).read_text(encoding='utf8')
def slim(s):
    return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
def chart():
    d=json.loads(read('chart.json'))
    assert len(d)==105
    j=json.dumps(d,separators=(',',':')).replace('<','\\u003c')
    return read('chart.html')+'<script type="application/json" id="figures">'+j+'</script>\n<script>'+read('chart.js')+'</script>'
def heading(match):
    n,v=match.groups();key=slim(re.sub(r'<[^>]+>','',v))
    return '<h'+n+' id="'+key+'">'+v+'</h'+n+'>'
def page(name,short):
    s=read(name+'.md')
    title=s.splitlines()[0].removeprefix('# ')
    html=md.render(s).replace('<table>','<div class="wrap" role="region" aria-label="Data table" tabindex="0"><table>').replace('</table>','</table></div>')
    html=re.sub(r'<h([123])>(.*?)</h\1>',heading,html)
    if name=='Findings':
        marker='<p><a href="chart.json">Explore the paired scores</a></p>'
        assert html.count(marker)==1
        html=html.replace(marker,chart())
    for f in ['Findings','Appendix','reading']:
        html=html.replace('href="'+f+'.md','href="'+f+'.html')
    html=re.sub(r'<a href="(https?://[^"]+)">',r'<a href="\1" rel="noopener noreferrer">',html)
    head='''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>'''+escape(title)+''' · E39</title>
<style>'''+read('report.css')+'''</style></head><body>
<main><header><span>Video reasoning &nbsp; / &nbsp; E39</span><nav>'''
    nav=[('Findings','Results'),('reading','How it works'),('Appendix','Tables'),('Explore','Evidence viewer ↗')]
    head+=''.join('<a href="'+p+'.html">'+v+'</a>'for p,v in nav if p!=name)
    head+='</nav></header><div class="kicker">'+escape(short)+'</div>'
    end='''<footer><a href="protocol.md">Main protocol</a><a href="robust/protocol.md">Format check</a><a href="verification.json">Verification</a><a href="README.md">Reproduce</a><a href="'''+name+'''.md">Markdown</a>
<p>Perception Test validation recordings and action intervals by Google DeepMind. Selected, resized and reordered frames are used under <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener noreferrer">CC BY 4.0</a>. See the <a href="sources.csv">source credits</a>. The evidence includes images of people. Keep it local.</p>
</footer></main></body></html>
'''
    Path(name+'.html').write_bytes((head+html+end).encode())
    print(name,Path(name+'.html').stat().st_size,'bytes')
if __name__=='__main__':
    page('Findings','Validation on 160 new recordings · Perception Test')
    page('Appendix','Methods, measurements and controls')
    page('reading','A worked example · first starts and last finishes')
