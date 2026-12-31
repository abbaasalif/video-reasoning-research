"""Generate manuscript tables and the study-by-study LaTeX from human-edited records.
Run from any directory. Needs Python >=3.10. No model, TeX or network dependency.
"""
from __future__ import annotations
import argparse
import csv
import io
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
BASEURL = "https://github.com/abbaasalif/video-reasoning-research/blob/main/"
GROUPS = {
    1: "Recovering missing parts of a picture",
    5: "Finding and remembering an event",
    9: "Writing code and calculating the answer",
    14: "Following an object through a change",
    20: "Learning from simulations",
    25: "Choosing pictures from real footage",
    31: "Changing the reader",
    35: "Interpreting measurements and reporting answers"
}
FOLDERS = dict(enumerate("""
Replication API-rerun Hard Integration EventMemory Adaptive Actor Pro Order
Execute Intervals Timeline Depth VSTAT Shell Workbench Compare Identity General
SimPilot Physics SelfSupervised Transfer Continuity Chronicle Pulse Inquiry
Resolve-complete/Resolve Branch Tempo Reader Vision Joint Tracks Motion Axes Relations Operators Fluency
""".split(), 1))
TR = {'\\':r'\textbackslash{}','{':r'\{','}':r'\}','$':r'\$','&':r'\&','#':r'\#','%':r'\%',
      '_':r'\_','~':r'\textasciitilde{}','^':r'\textasciicircum{}','–':'--','—':'---','−':'-','‘':chr(96),'’':"'",
      '“':2*chr(96),'”':"''",'×':r'\(\times\)','→':r'\(\rightarrow\)','≥':r'\(\geq\)','≤':r'\(\leq\)',
      '²':r'\textsuperscript{2}','·':r'\textperiodcentered{}','±':r'\(\pm\)','≈':r'\(\approx\)'}


def tex(s):
    return ''.join(TR.get(c,c) for c in s)


def span(macro,*args):
    return '\\'+macro+''.join('{'+str(a)+'}' for a in args)


def uri(rel):
    return BASEURL+quote(rel,safe="/._-").replace('%',r'\%')


def parse_studies():
    studies=[]
    for p in sorted((ROOT/'records').glob('[0-9][0-9]-*.md')):
        for block in re.split(r'(?m)(?=^# E\d\d \| )',p.read_text(encoding="utf8")):
            if not block.strip():continue
            head,intro,*body,refs=block.strip().split("\n\n")
            code,title=head.removeprefix('# ').split(" | ")
            i=int(code[1:])
            assert code==f"E{len(studies)+1:02d}", (p,code)
            assert refs.startswith("Evidence | "), (p,refs)
            refs=refs.split(" | ")[1:]
            paths=[posixpath.normpath('outputs/'+FOLDERS[i]+'/'+v) for v in refs]
            sections=[]
            assert len(body)%2==0
            for sub,para in zip(body[0::2],body[1::2],strict=True):
                assert sub.startswith("## "),sub
                sections.append((sub[3:],para))
            studies.append(dict(code=code,id=i,folder=FOLDERS[i],title=title,
                                intro=intro,sections=sections,refs=paths,source=p.relative_to(ROOT).as_posix()))
    assert len(studies)==39
    return studies


def comparisons():
    data=(ROOT/'research'/'VALIDATION.md').read_text(encoding="utf8")
    rows=[]
    for row in data.splitlines():
        if not re.match(r'^\| E\d\d \|',row):continue
        sid,unit,methods,n,k,links=[t.strip() for t in row.split('|')[1:-1]]
        n=int(n.replace(',',''))
        methods=methods.split(' / ')
        counts=[int(h.replace(',','')) for h in k.split(' / ')]
        assert len(methods)==len(counts) and all(0<=v<=n for v in counts),row
        src=re.search(r'\]\(\.\./([^)]+)\)',links)[1]
        rows.append((sid,unit,n,list(zip(methods,counts,strict=True)),src))
    assert len(rows)==146 and len({z[0]for z in rows})==38
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--draft',action='store_true',help='Do not require the full repository while preparing it')
    a=ap.parse_args()
    problems=[]
    def put(file,t):
        path=ROOT/file;b=(t.rstrip()+'\n').encode('utf8')
        if path.exists() and path.read_bytes()==b:return
        if a.check:problems.append(file+' is out of date')
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(b)
    def evidence(rel):
        if (ROOT/rel).exists() or a.draft:return uri(rel)
        if (ROOT/(rel+'.gz')).exists():return uri(rel+'.gz')
        problems.append('Missing evidence '+rel)
        return uri(rel)

    studies=parse_studies()
    out=[]
    index=[]
    contents=[]
    tag=None
    for s in studies:
        i=s['id'];code=s['code'];folder=s['folder'];title=s['title']
        if i in GROUPS:
            tag=GROUPS[i]
            index.append(span('indexgroup',tex(tag)))
            contents += ['\n## '+tag+'\n','| Study | Question | Evidence |','|---|---|---|']
        index.append(span('indexstudy',code,tex(title)))
        out.append(span('study',code,tex(folder.split('/')[-1]),tex(title),tex(s['intro'])))
        contents.append('| ['+code+'](../'+s['source']+') | '+title+' | [Files](../outputs/'+folder+'/ ) |'.replace('/ )','/)'))
        for sub,para in s['sections']:
            out.extend([span('sub',tex(sub)),tex(para),r'\par'])
        refs=[]
        for e in s['refs']:
            label=posixpath.basename(e)
            if label in ('summary.csv','scores.csv','comparisons.csv','trials.csv') and '/robust/' in e:label='extra '+label
            refs.append(span('href',evidence(e),tex(label)))
        out.append(span('studysources',code,r'\enspace\textperiodcentered\enspace '.join(refs)))
    put('paper/studies.tex','\n'.join(out))
    put('paper/study-index.tex','\n'.join(index))
    put('records/README.md','# Guide to the studies\n\nThe eight source files follow the order of the work. Each entry ends with file names relative to its evidence folder. [Open the typeset report](../paper/main.pdf) or [read the lab log](../RESEARCH_LOG.md).\n'+'\n'.join(contents))
    rows=comparisons()
    out=[]
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['comparison','study','scope','order','measure','count','denominator','percent','source'])
    for j,(sid,panel,n,arms,src) in enumerate(rows,1):
        result=[]
        for pos,(method,num) in enumerate(arms,1):
            w.writerow([f'C{j:03}',sid,panel,pos,method,num,n,f'{100*num/n:.4f}',src])
            label=method.replace('_',' ')
            if j in (1,4,5)and method=='video': label='ordered stills'
            if j in (4,5)and method=='api_equal': label='registered tools'
            if j==49 and method=='even': label='even in request'
            if j==24 and method=='live': label='first pass'
            result.append(tex(label)+r'~\textbf{'+format(num,',d')+'}')
        units=tex(panel.replace('_',' '))
        if sid=='E39' and (j==1 or rows[j-2][0]!=sid):
            out.append(r'\pagebreak[4]')
        out.append(span('tally',sid,units,f'{n:,}',r'\,\textcolor{Slate}{\textperiodcentered}\allowbreak\hspace{.32em}'.join(result),evidence(src),f'C{j:03}'))
    put('evidence/comparisons.csv',stream.getvalue())
    put('paper/counts.tex','\n'.join(out))
    if problems:sys.exit('\n'.join(sorted(set(problems))))
    print(f"{len(studies)} study notes, {sum(len(s['sections'])for s in studies)} sections, "
          f"{len(rows)} comparisons, {sum(len(r[3])for r in rows)} reported counts.")
if __name__=='__main__':main()
