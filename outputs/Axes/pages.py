"""Render the local research report, with checks against the measured CSVs."""
from pathlib import Path
import re,json,html
import numpy as np
from markdown_it import MarkdownIt
from questions import PLAN
from score import load,read,sha
from view import contour
CSS="""
:root{--ink:#162e37;--sub:#475f68;--accent:#026157;--blue:#204f87;--muted:#ecf2f3;--rule:#c9d4d6;--paper:#f5f6f3}
*{box-sizing:border-box}html{scroll-padding-top:14px}body{margin:0;color:var(--ink);background:var(--paper);font:17px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1120px;margin:0 auto;padding:22px clamp(18px,5vw,66px) 60px}nav{display:flex;gap:9px 18px;flex-wrap:wrap;align-items:center;border-bottom:1px solid var(--rule);padding-bottom:15px;font-size:14px}
nav .eyebrow{margin-right:auto}.eyebrow{text-transform:uppercase;font-weight:750;letter-spacing:.09em;font-size:12px;color:var(--accent)}
a{color:#005e56;text-underline-offset:3px;text-decoration-thickness:1px}a:hover{color:#143b64}a:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #1e6cac;outline-offset:2px}
h1,h2,h3{line-height:1.17;text-wrap:balance}h1{font-size:clamp(34px,5.3vw,57px);letter-spacing:-.045em;max-width:990px;margin:32px 0 14px}h2{font-size:clamp(23px,3.4vw,32px);letter-spacing:-.03em;margin:42px 0 15px}h3{font-size:21px;margin:28px 0 8px}
p,ul,ol{max-width:880px;margin:13px 0}p strong{font-weight:690}h1+p{color:var(--accent);font-size:15px}h1+p+p{font-size:20px;line-height:1.5;max-width:915px}
li{padding:3px 0}blockquote{border-left:4px solid var(--accent);padding:8px 20px;margin:20px 0;background:#e5f2ed}blockquote p{margin:4px 0}
code{font-size:.9em;background:#e6ebeb;border-radius:3px;padding:1px 4px}hr{border:0;border-top:1px solid var(--rule);margin:30px 0}
.table{overflow-x:auto;border:1px solid var(--rule);border-radius:9px;background:white;margin:19px 0;max-width:100%}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.45}
th,td{text-align:left;padding:11px 13px;vertical-align:top}td{border-top:1px solid #dbe3e5}th{font-weight:650;background:#e8eeef}tr:nth-child(even) td{background:#f8faf9}
td[style*="right"],th[style*="right"]{text-align:right}td[style*="right"]{white-space:nowrap}td:first-child{font-weight:530}
figure,.chart,.paired{margin:26px 0;padding:clamp(13px,2.3vw,24px);background:white;border:1px solid var(--rule);border-radius:12px;break-inside:avoid}
figure{position:relative}.film{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:13px 0}
.crop{display:block;aspect-ratio:3/2;position:relative;overflow:hidden;background:#1d3241;border-radius:6px}
.crop img{position:absolute;max-width:none;width:500%;height:300%}.crop svg{position:absolute;inset:0;width:100%;height:100%}
.film strong{display:block;font-size:14px;margin:6px 0 0}figcaption{font-size:15px;color:var(--sub)}
#outlines{accent-color:var(--accent)}#outlines:not(:checked)~.film svg{display:none}figure label{font-size:14px}
.chart h2,.paired h2{margin:7px 0 9px;font-size:26px}.chart p,.paired p{font-size:15px;max-width:none}.controls{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:11px;margin:16px 0 8px}
.controls label{font-weight:650;font-size:13px;color:var(--sub);min-width:0}
select{padding:10px;font:inherit;font-size:14px;background:#fff;color:var(--ink);max-width:100%;width:100%;border:1px solid #a7b9bb;border-radius:6px;display:block;margin-top:4px;text-overflow:ellipsis}
.chart p.chartNote{font-size:14px;color:var(--sub);margin:9px 0 16px}.legend,.line{display:grid;grid-template-columns:minmax(170px,1.08fr) minmax(170px,1.45fr) minmax(170px,1.45fr);gap:16px;align-items:center;font-size:14px;padding:9px 0}
.legend{font-size:13px;color:var(--sub);font-weight:650}.legend strong{color:var(--blue)}.legend strong:last-child:not(:nth-child(2)){color:var(--accent)}
.line{border-top:1px solid #e0e5e6}.line.together,.legend.together{grid-template-columns:1.08fr 2.9fr}
.name{font-weight:540;line-height:1.3}.bar{display:grid;align-items:center;grid-template-columns:1fr 79px;gap:6px;text-decoration:none;color:var(--ink);font-size:14px}
.bar:hover .track{outline:1px solid var(--accent)}.bar small{font-size:12px;font-weight:450;color:var(--sub)}.bar strong{text-align:right}
.track{height:13px;background:#e6edec;border-radius:3px;overflow:hidden}.track i{height:100%;background:var(--blue);display:block}.y .track i{background:#007a67}
.pairRow{display:grid;align-items:center;gap:15px;grid-template-columns:minmax(135px,1fr) minmax(140px,2fr) 178px;font-size:14px;padding:10px 0;border-top:1px solid var(--rule)}
.pairRow small{font-size:12px;color:var(--sub);display:block}.pairRow>span:last-child{text-align:right}
.interval{position:relative;display:block;height:22px;background:linear-gradient(to right,transparent calc(50% - 1px),#667a81 calc(50% - 1px),#667a81 calc(50% + 1px),transparent calc(50% + 1px))}
.interval i,.interval b{position:absolute;display:block;background:#00735f;top:8px;height:5px;border-radius:4px}.interval b{width:13px;height:13px;top:4px;border-radius:50%;transform:translateX(-50%);border:1px solid white}
.interval.negative i,.interval.negative b{background:#a13c2d}.interval.neutral i,.interval.neutral b{background:#456073}.ticks{display:flex;font-size:12px;color:var(--sub);justify-content:space-between}.axis{padding:0 0 4px;color:var(--sub);border:none;font-size:12px}.foot{font-size:13px;margin-top:36px;color:var(--sub)}
@media(max-width:785px){body{font-size:16px}main{padding:16px 16px 40px}.controls{grid-template-columns:1fr 1fr}.controls label:last-child{grid-column:1/-1}.line,.legend{grid-template-columns:1fr 1fr;gap:6px 15px}.line .name,.legend>span{grid-column:1/-1}.legend>span{display:none}.bar{grid-template-columns:1fr 67px;gap:3px;font-size:13px}.bar small{font-size:11px}.line.together,.legend.together{grid-template-columns:1fr}.pairRow{grid-template-columns:1fr 1fr;gap:3px 10px;font-size:13px}.pairRow .interval,.pairRow .ticks{grid-column:1/-1;grid-row:2}.film{gap:5px}.film strong{font-size:12px}.crop{border-radius:3px}.table table{min-width:550px;font-size:14px}th,td{padding:9px}h1+p+p{font-size:18px}nav .eyebrow{flex-basis:100%}.chart h2,.paired h2{font-size:23px}}
@media(max-width:440px){.controls{grid-template-columns:1fr}.film strong{font-size:11px}figcaption{font-size:14px}.track{height:10px}.line,.legend{gap:6px 12px}.bar{grid-template-columns:1fr 52px;font-size:12px}.bar small{font-size:9px}h1{font-size:31px}}
@media print{body{background:white;color:#152433;font-size:11pt}nav,.controls,figure input,figure label{display:none}main{padding:0}h1{font-size:29pt}h2,h3{break-after:avoid}h2{font-size:18pt}.table{overflow:visible}.table table{min-width:0;font-size:9pt}td,th{padding:5px}figure,.paired,.chart,tr{break-inside:avoid}.chart,.paired{print-color-adjust:exact}a{color:inherit}figure,.paired,.chart{margin:15px 0}}
"""

def figure(i):
    g=load('labels.json')[i]
    masks=np.load('masks/'+i+'.npz')['ids']
    s='<figure><input type="checkbox" id="outlines" checked> <label for="outlines">Show the reference outline and center</label><div class="film">'
    for j,caption in [(0,'First · 1'),(7,'Marker · 8'),(14,'Last · 15')]:
        x,y=g['centers'][j];outline=contour(masks[j]==g['target'])
        s+=f'<div><span class="crop"><img alt="{i} · view {j+1} of 15" src="sheets/{i}.jpg" style="left:{-100*(j%5)}%;top:{-100*(j//5)}%">'
        s+=f'<svg viewBox="0 0 192 128" aria-hidden="true"><path d="{outline}" fill="none" stroke="#08212a" stroke-width="1.9"/><path d="{outline}" fill="none" stroke="#4dffcb" stroke-width="1"/><circle cx="{x}" cy="{y}" r="2.8" fill="#fff" stroke="#1a3737" stroke-width="1"/></svg>'
        s+='</span><strong>'+caption+'</strong></div>'
    x,y=g['delta'];h='right'if x>0 else'left';v='down'if y>0 else'up'
    s+=f'</div><figcaption><strong>{i}.</strong> The center moved {abs(x):.2f} pixels {h} and {abs(y):.2f} pixels {v}. Qwen received all 15 views with a magenta dot on the middle one. The green outline and white center are shown only for review. '
    s+=f'<a href="Explore.html#{i}-y-direction.xy-endpoint.xy-0-8-1">Inspect this recording</a>.</figcaption></figure>'
    return s
def chart():
    table={}
    axes={(r['task'],r['arm']):int(r['both'])for r in read('both_axes.csv')}
    pref={(r['task'],r['arm'],r['axis']):int(r['all_positive'])for r in read('preferences.csv')}
    for r in read('results.csv'):
        task=r['task'];arm=r['arm'];a=r['axis']
        line=table.setdefault(task+'.'+arm,{'both':axes[task,arm]})
        line[a]={k:int(r[k])for k in ('strict','strict_B','correct','swap_changes')}
        line[a]['all_positive']=pref[(task,arm,'both'if task in ('axis','lookup')else a)]
    assert len(table)==74 and all(set(x)=={'x','y','both'}for x in table.values())
    packed=json.dumps(dict(plan=PLAN,scores=table),separators=(',',':'),allow_nan=False)
    return Path('chart.html.in').read_text(encoding='utf8').replace('@@PLOT_DATA@@',packed)
def signed(value):return ('+'if value>0 else'−' if value<0 else'')+f'{abs(value):.2f}'
def paired():
    labels=['Remove the other value','Spell out the sign','Read sign vs. direction','Copy direction vs. endpoint']
    rows=load('primary.json')
    s='<section class="paired" id="contrasts"><div class="eyebrow">Four prespecified comparisons · vertical axis</div><h2>How often does the change help?</h2>'
    s+='<p>Positive values mean more recordings passed in the second condition. Each dot shows a paired difference in percentage points. The line marks its 95% recording-level bootstrap interval.</p>'
    s+='<div class="pairRow axis"><span>Comparison</span><span class="ticks"><span>−100</span><span>0</span><span>+100</span></span><span>Change [95% interval]</span></div>'
    for r,label in zip(rows,labels,strict=True):
        x=r['delta_pp'];low=r['low_pp'];high=r['high_pp']
        cls=('positive' if x>0 else 'negative')if r['clear']else'neutral'
        tag=r['contrast'];link='Explore.html#A001-y-'+r['base']+'-'+r['alternative']+'-0-8-0'
        s+=f'<div class="pairRow"><span><a href="{link}">{tag} · {label}</a><small>{r["fixed"]} gained · {r["lost"]} lost</small></span>'
        s+=f'<span class="interval {cls}" aria-hidden="true"><i style="left:{(100+low)/2}%;width:{(high-low)/2}%"></i><b style="left:{(100+x)/2}%"></b></span>'
        label='Meets the preset rule'if r['clear']else'Below the preset rule'
        s+=f'<span><strong>{signed(x)}</strong> [{signed(low)}, {signed(high)}]<small>{label}</small></span></div>'
    s+='<p>Each change is measured on the same 160 recordings. These comparisons test different questions and cues. Adding them would double-count some of the same errors.</p></section>'
    return s
def build():
    info=load('verification.json')
    assert info['passed']and all(sha(f)==h for f,h in info['hashes'].items())
    md=MarkdownIt('commonmark',{'html':True}).enable('table')
    body=md.render(Path('Findings.md').read_text(encoding='utf8'))
    title=html.escape(re.sub(r'<[^>]+>','',re.search('<h1>(.*?)</h1>',body,re.S).group(1)))
    body=body.replace('<table>','<div class="table" tabindex="0"><table>').replace('</table>','</table></div>')
    assert body.count('<!--CHART-->')==body.count('<!--PAIRED-->')==1
    body=body.replace('<!--CHART-->',chart()).replace('<!--PAIRED-->',paired())
    body,n=re.subn(r'<!--CASE (A\d{3})-->',lambda m:figure(m.group(1)),body)
    assert n==1
    nav='<nav><span class="eyebrow">E36 &nbsp;·&nbsp; Motion interpretation</span><a href="#dashboard">All results</a><a href="#contrasts">Paired tests</a><a href="Explore.html">Inspect recordings</a><a href="README.md">Reproduce</a></nav>'
    foot='<div class="foot">Frozen Qwen3-VL-2B-Instruct · YouTube-VOS 2019 · E36 · 29 December 2026</div>'
    page='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+' · E36</title><style>'+CSS+'</style></head><body><main>'+nav+body+foot+'</main></body></html>\n'
    assert '@@PLOT'not in page and '<!--CASE'not in page
    Path('Findings.html').write_text(page,encoding='utf8',newline='\n')
    print('Rendered',len(page),'characters and',page.count('<table>'),'tables')
if __name__=='__main__':build()
