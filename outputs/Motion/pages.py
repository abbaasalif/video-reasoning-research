"""Offline reading copies of the study documents and a comparison chart."""
from pathlib import Path
from markdown_it import MarkdownIt
from html import escape
import csv,json,re
md=MarkdownIt('commonmark',{'html':False}).enable('table')
pages={'Findings':'Findings','protocol':'Study design','README':'Reproduce'}
style="""
*{box-sizing:border-box}
body{background:#f2f6f6;color:#172e3f;margin:0;font:17px/1.6 "Segoe UI",system-ui,sans-serif}
main{max-width:1030px;margin:auto;padding:20px 4vw 70px}
nav{display:flex;gap:14px 24px;flex-wrap:wrap;border-bottom:1px solid #c8d6db;margin-bottom:28px;padding:12px 0;font-size:14px}
nav b{color:#153344}nav a{text-decoration:none}a{color:#00685f;text-underline-offset:3px}
h1,h2,h3{line-height:1.18;text-wrap:balance}
h1{max-width:24ch;font-size:clamp(34px,4.4vw,49px);margin:14px 0 23px;letter-spacing:-.043em}
h2{font-size:27px;letter-spacing:-.025em;margin:42px 0 16px}
h3{font-size:21px;margin:28px 0 13px}p,li{max-width:82ch}li+li{margin-top:10px}
code{overflow-wrap:anywhere;font-size:.91em;background:#e1eeef;padding:1px 5px}pre{padding:16px;overflow-x:auto;background:#e1eeef;border-radius:7px}
pre code{padding:0}strong{font-weight:660}blockquote{margin:24px 0;border-left:4px solid #477f84;padding:4px 18px;background:#e5eeed;border-radius:0 10px 10px 0}
.table{overflow:auto;margin:18px 0 25px;border-radius:9px;border:1px solid #cfdce0}table{width:100%;border-collapse:collapse;background:white;font-size:14px;line-height:1.45;font-variant-numeric:tabular-nums}
th,td{padding:10px 12px;border-bottom:1px solid #d5e2e3;min-width:86px;text-align:left}th{background:#173847;color:white}
td:first-child,th:first-child{position:sticky;left:0;font-weight:600}
td:first-child{background:#e5efef}tr:hover td{background:#e5efeb}tr:last-child td{border-bottom:0}
.eyebrow{font-size:12px;font-weight:650;text-transform:uppercase;letter-spacing:1.35px;color:#00685f}
.resultChart{padding:24px 25px;background:white;border:1px solid #d0dcdf;border-radius:12px;margin:27px 0}
.resultChart h2{margin:0 0 8px;font-size:23px}.resultChart p{font-size:14px;color:#435d69;margin:6px 0 16px}
.resultChart .buttons{display:flex;flex-wrap:wrap;gap:8px 16px}.resultChart label{font-size:13px;font-weight:600;color:#485e66;display:flex;flex-direction:column;gap:4px}
select{background:white;color:#173847;font-size:14px;padding:8px 10px;font-family:inherit;cursor:pointer;border:1px solid #9cb2bb;border-radius:6px;max-width:100%}
.bar{display:grid;grid-template-columns:150px 1fr 90px 65px;align-items:center;gap:14px;margin:8px 0;font-size:14px;line-height:1.2;font-variant-numeric:tabular-nums}
.bar em{font-style:normal;text-align:right}.bar b{text-align:right;font-weight:600}
.bar div{position:relative;height:14px;background:#edf2f4;border-radius:0 3px 3px 0}
.bar div:after{content:"";position:absolute;top:0;bottom:0;width:1px;left:50%;background:#243e4d35}
.bar i{display:block;height:100%;background:#7894a3;border-radius:0 3px 3px 0}
.bar.exact i{background:#007568}.bar.estimate i{background:#ad5f32}.bar.estimate span,.bar.exact span{font-weight:700}
.bar.labels{font-size:12px;color:#647b88;border-bottom:1px solid #e2e9eb;margin-top:17px;padding-bottom:8px}
.bar.labels strong{font-weight:500;display:flex;justify-content:space-between}
#chartTail{margin:15px 0 0;padding-top:10px;border-top:1px solid #e2e9eb}
@media(max-width:640px){main{padding:10px 15px}body{font-size:16px}.bar{grid-template-columns:100px 1fr 70px 45px;font-size:12px;gap:6px;margin:10px 0}.bar div{height:11px}.resultChart{padding:15px 10px}.bar.labels{font-size:11px}.table table{font-size:13px;min-width:480px}th,td{padding:9px}.table tr td:first-child{max-width:145px;white-space:normal}h2{font-size:24px}nav{gap:7px 12px}}
@media print{body{background:white;font-size:11pt}nav,.buttons{display:none}main{padding:0}h2,h3{break-after:avoid}.table{overflow:visible}table{font-size:8pt}th,td{position:static;white-space:normal;min-width:0;padding:5px}tr,.resultChart{break-inside:avoid}.resultChart{print-color-adjust:exact}a{color:inherit}}
"""
def chart():
    with open('results.csv',encoding='utf8',newline='')as f:
        data=[{k:r[k]for k in ['scope','arm','cases','strict','responses','correct','videos']}for r in csv.DictReader(f)]
    return """<section class="resultChart"><h2>Which answers survive all four versions?</h2>
<p>Compare evidence on the same targets. Switch the scoring rule to see how a single correct choice can hide a failure under reversal or an option swap.</p>
<div class="buttons">
<label>Recordings<select id="panel"><option value="main">Main · 160 videos</option><option value="opposite">Opposing targets · 64 videos</option></select></label>
<label>Question<select id="subset"><option value="">All questions</option><option value=" x direction">Left or right</option><option value=" y direction">Up or down</option><option value=" x endpoint">First or last · rightmost</option><option value=" y endpoint">First or last · lowest</option></select></label>
<label>Scoring rule<select id="metric"><option value="strict">All four correct</option><option value="single">Individual answers</option></select></label></div>
<div class="bar labels"><span>Evidence</span><strong><span>0</span><span>50%</span><span>100%</span></strong><em>Solved</em><b>Rate</b></div>
<div id="bars"></div><p id="chartTail" aria-live="polite"></p></section>
<script>
const results=@@CHARTDATA@@;
const label={image:'Images only',estimate:'Estimated',guided:'Mask-guided',exact:'Exact',wrong:'Wrong',text_estimate:'Text · estimated',text_exact:'Text · exact',explicit_estimate:'Explicit · estimated',explicit_exact:'Explicit · exact'};
function chart(){
  const byID=id=>document.getElementById(id),scope=byID('panel').value+byID('subset').value;
  const items=results.filter(r=>r.scope===scope),strict=byID('metric').value==='strict';
  const score=r=>Number(r[strict?'strict':'correct']),n=Number(items[0][strict?'cases':'responses']);
  byID('bars').innerHTML=items.map(r=>{
    const value=score(r),percent=100*value/n;
    return '<div class="bar '+r.arm+'"><span>'+label[r.arm]+'</span><div><i style="width:'+percent+'%"></i></div><em>'+value+' / '+n+'</em><b>'+percent.toFixed(1)+'%</b></div>'
  }).join('');
  const gain=(score(items.find(r=>r.arm==='exact'))-score(items.find(r=>r.arm==='estimate')))*100/n;
  byID('chartTail').textContent='Exact minus estimated is '+(gain>0?'+':'')+gain.toFixed(1)+' percentage points across '+items[0].videos+' videos. '+(strict?'One case covers two playback directions and two answer orders.':'Repeated responses are correlated within a video.');
}
document.querySelectorAll('.resultChart select').forEach(e=>e.onchange=chart);chart();
</script>""".replace('@@CHARTDATA@@',json.dumps(data,separators=(',',':')))
def write():
    nav_items={**pages,'Explore':'Inspect answers'}
    for name,title in pages.items():
        body=md.render(Path(name+'.md').read_text(encoding='utf-8-sig'))
        for key in pages:body=body.replace('href="'+key+'.md"','href="'+key+'.html"')
        body=body.replace('<table>','<div class="table"><table>').replace('</table>','</table></div>')
        if name=='Findings':body=body.replace('<h2>',chart()+'<h2>',1)
        nav=''.join('<b>'+t+'</b>'if k==name else '<a href="'+k+'.html">'+t+'</a>'for k,t in nav_items.items())
        page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E35 · '+title+'</title><style>'+style+'</style></head><body><main><nav>'+nav+'</nav><div class="eyebrow">E35 &nbsp; / &nbsp; Qwen3-VL 2B &nbsp; / &nbsp; Motion</div>'+body+'</main></body></html>'
        Path(name+'.html').write_text(page,encoding='utf8')
if __name__=='__main__':write()
