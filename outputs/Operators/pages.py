"""Render the report from the measurements. All views run offline."""
from pathlib import Path
import json,csv,re
from html import escape
from markdown_it import MarkdownIt
from panel import load,read
SCOPES=['main','short','alternate','forward','reverse']
ARMS=['separate','joint','plain','q_first','o_first']
def chart():
    data={}
    for name,suffix in [('first',''),('last','_last')]:
        measures={}
        for r in read('results'+suffix+'.csv'):
            if r['scope']not in SCOPES or r['method']not in ARMS:continue
            key='/'.join([r['scope'],r['field'],r['method']])
            assert key not in measures
            measures[key]={k:int(r[k])for k in ('n','exact','right','q','op','accidental')}
        assert len(measures)==125
        data[name]=measures
    effects={}
    for r in read('tie_check.csv'):
        key='/'.join([r['analysis'],r['alternative'],r['scope'],r['endpoint']])
        assert key not in effects
        effects[key]={k:(float(r[k])if k in ('lo','hi','delta_pp','holm')else int(r[k]))for k in
            ('lo','hi','delta_pp','holm','material','before','after','fixed','lost','pairs')}
    assert len(effects)==24
    return dict(data=data,effects=effects)
def render(markup,values,preview=False):
    md=MarkdownIt('commonmark',{'html':False,'typographer':False}).enable('table')
    main,*parts=markup.strip().split('\n## ')
    title,lead=main.split('\n',1)
    assert title.startswith('# ')
    body=[];nav=[]
    for j,s in enumerate(parts,1):
        heading,paragraphs=s.split('\n',1)
        slug='sec-'+str(j)
        nav.append(f'<a href="#{slug}">{escape(heading)}</a>')
        html=md.render(paragraphs.strip())
        body.append('<section class="essay" id="'+slug+'"><h2>'+escape(heading)+'</h2>'+html+'</section>')
    article=''.join(body).replace('<table>','<div class="wide" tabindex="0"><table>').replace('</table>','</table></div>')
    page=Path('report.html.in').read_text(encoding='utf8')
    chunks=dict(HEAD=escape(title[2:]),INTRO=md.render(lead.strip()),ARTICLE=article,TOC=''.join(nav),
         MODE='Preview of study layout' if preview else 'E38 · 30 December 2026 · Perception Test',
         SCORE=json.dumps(values,separators=(',',':')).replace('<',r'\u003c'))
    for key,v in chunks.items():
        tag='<!--'+key+'-->'
        assert tag in page
        page=page.replace(tag,v)
    assert '<!--' not in page
    return page
def verify_chart(page):
    payload=json.loads(page.split('<script type="application/json" id="chartdata">',1)[1].split('</script>',1)[0])
    for rule in ['first','last']:
        for what in ['all','start']:
            for b in ['joint','q_first','o_first']:
                a='separate'if b=='joint'else'plain'
                before,after=[payload['data'][rule]['main/'+what+'/'+m]for m in (a,b)]
                for measure,endpoint in [('exact','exact'),('right','answer_ok')]:
                    x=payload['effects']['/'.join([rule,b,what,endpoint])]
                    assert x['before']==before[measure]and x['after']==after[measure]and x['pairs']==after['n']==before['n']
                    assert x['fixed']-x['lost']==after[measure]-before[measure]
    assert payload==chart()
if __name__=='__main__':
    assert load('verification.json')['verified']
    rendered=render(Path('Findings.md').read_text(encoding='utf8'),chart())
    verify_chart(rendered)
    Path('Findings.html').write_bytes(rendered.encode('utf8'))
    print('Report rendered and checked all 24 contrast views.')
