"""Build the offline report with an interactive view of the fixed score tables."""
from pathlib import Path
from html import escape
from markdown_it import MarkdownIt
import re,json,csv
from panel import load,read
ROOT=Path(__file__).resolve().parent
CHART=('id','row','letter','given_id','given_row','given_letter','recipe','program','field','operator','args','exact')
def chart(alt=True):
    scores={}
    for key,f in [('first','results.csv'),('last','results_alt.csv')]:
        if not alt and key=='last':continue
        scores[key]={}
        for r in read(f):
            if r['scope']!='core'or r['method']not in CHART:continue
            scores[key].setdefault(r['relation'],{})[r['method']]=[int(r[t])for t in ('both','pairs','correct','singles','strict','recording_fields')]
        assert len(scores[key])==4 and all(set(a)==set(CHART)for a in scores[key].values())
    secondary={}
    for key in scores:
        secondary[key]={}
        for r in read('binding_results.csv'):
            if r['tie']!=key or r['split']!='held_out':continue
            m=r['metric']
            z=next(x for x in read('binding_breakdown.csv')if x['split']=='held_out'and x['length_alignment']=='all'and x['metric']==m and x['tie']==key)
            secondary[key][m]={}
            for k in ('id','args','program','exact','joint_args','joint_program','joint_exact'):
                secondary[key][m][k]=[int(t)for t in (r['pair_'+k],r['pairs'],r['single_'+k],r['singles'],z['strict_'+k],z['strict_denominator'])]
    return dict(primary=scores,reserved=secondary)
def render(markup,scores,preview=False):
    md=MarkdownIt('commonmark',{'html':False,'typographer':False}).enable('table')
    main,*parts=markup.strip().split('\n## ')
    title,lead=main.split('\n',1);assert title.startswith('# ')
    article=[];toc=[]
    for i,section in enumerate(parts,1):
        header,text=section.split('\n',1)
        slug='sec-'+str(i)
        toc.append(f'<a href="#{slug}">{escape(header)}</a>')
        content=md.render(text.strip())
        article.append(f'<section id="{slug}" class="block"><h2>{escape(header)}</h2>'+content+'</section>')
    report=(ROOT/'report.html.in').read_text(encoding='utf-8')
    body=''.join(article).replace('<table>','<div class="tablewrap" tabindex="0"><table>').replace('</table>','</table></div>')
    entries=dict(HEAD=escape(title[2:]),LEAD=md.render(lead.strip()),NAV='\n'.join(toc),ARTICLE=body,
              SCORES=json.dumps(scores,separators=(',',':')),CHECKPOINT='INCOMPLETE · Code test on a checkpoint'if preview else'29 December 2026 · Perception Test · 144 recordings')
    for k,v in entries.items():
        token='<!--'+k+'-->'
        assert token in report
        report=report.replace(token,v)
    assert '<!--'not in report
    return report
def build(preview=False):
    if not preview:assert load('verification.json')['verified']
    html=render(Path('Findings.md').read_text(encoding='utf8'),chart(),preview)
    Path('Findings.html').write_bytes(html.encode('utf-8'))
    print('Rendered study findings',len(html),'characters')
if __name__=='__main__':build()
