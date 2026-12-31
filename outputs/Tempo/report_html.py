"""Optional local rendering of the reports using markdown-it-py."""
from pathlib import Path
from markdown_it import MarkdownIt
import re
md=MarkdownIt('commonmark',{'html':False}).enable('table')
pages=dict(Findings='Findings',Tables='Results tables',Transfer='Training tests',README='Reproduce',design='Study design')
pages['Methods']='Methods'
pages['Examples']='Examples'
pages['Diagnostics']='Error analysis'
pages['Tuning']='Fine-tuning'
style="""body{background:#fbfbf7;color:#153739;margin:0;font:17px/1.63 system-ui,sans-serif}
main{max-width:1024px;margin:auto;padding:18px 5vw 72px}nav{display:flex;flex-wrap:wrap;gap:10px 24px;padding:20px 0;border-bottom:1px solid #bbc8bf;font-size:15px}
a{color:#036c60;text-underline-offset:4px}nav a{font-weight:600;text-decoration:none}nav b{color:#99462b}
h1,h2,h3{line-height:1.14;text-wrap:balance}h1{font-size:clamp(35px,5vw,56px);letter-spacing:-.045em;font-weight:680}
h2{margin-top:42px;font-size:29px;letter-spacing:-.025em}h3{margin-top:29px;font-size:21px}
p,li{max-width:79ch}strong{font-weight:680}blockquote{margin:24px 0;padding:1px 20px;border-left:4px solid #26826d;background:#e4f3eb}
.scroller{overflow:auto;margin:20px 0;border-radius:10px;border:1px solid #d6e0d8}
table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums;background:white}
th,td{padding:9px 12px;white-space:nowrap;border-bottom:1px solid #e4ebe6}td:first-child,th:first-child{position:sticky;left:0;text-align:left;background:#ecf2ed;font-weight:620}
th,th:first-child{background:#173c39;color:white}tr:hover td{background:#f3f7ed}pre{padding:15px;border:1px solid #cfdbd9;overflow:auto;background:white}
p code,li code{background:#e8f2eb;padding:1px 4px;font-size:.9em;overflow-wrap:anywhere}
img{max-width:100%}hr{border:0;border-bottom:1px solid #bdcec3}
@media print{main{padding:0}body{font-size:11pt}table{font-size:8pt}nav{display:none}td,th{white-space:normal;padding:3px}.scroller{overflow:visible}h2,h3{break-after:avoid}}"""
def convert(name):
    page=md.render(Path(name+'.md').read_text(encoding='utf-8-sig'))
    for key in pages:page=page.replace('href="'+key+'.md"','href="'+key+'.html"')
    page=page.replace('<table>','<div class="scroller"><table>').replace('</table>','</table></div>')
    nav='<a href="Study.html">Interactive study</a>'+''.join('<a href="'+k+'.html">'+s+'</a>' if k!=name else '<b>'+s+'</b>'for k,s in pages.items())
    Path(name+'.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+pages[name]+' · Visual reasoning</title><style>'+style+'</style></head><body><main><nav>'+nav+'</nav>'+page+'</main></body></html>',encoding='utf8')
if __name__=='__main__':
    for key in pages:convert(key)


