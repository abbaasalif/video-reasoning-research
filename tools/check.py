"""Check the portable research export, file fingerprints, paper sources and offline links.

No study implementation is imported. Supplying --data-only skips the guide and
typesetting links. The full numerical recount lives in research/audit.py.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import csv
import hashlib
import json
import os
import posixpath
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
E = ROOT/'evidence'
P = ROOT/'paper'


def rows(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def digest(p):
    sha = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):
            sha.update(block)
    return sha.hexdigest()


def require(good,msg):
    if not good: raise ValueError(msg)


def safe(s):
    name=PurePosixPath(s)
    require(not name.is_absolute() and '..' not in name.parts and ':' not in s and '\\' not in s and name.as_posix()==s,s)
    return ROOT/name


def data():
    proof=json.loads((E/'studies.verified.json').read_bytes())
    require(digest(E/'studies.csv')==proof['index_sha256'],'Original archive inventory')
    old=rows(E/'studies.csv')
    inventory={r['path']:r for r in old}
    require(len(old)==len(inventory)==proof['members']==35939,'Source count')
    require(sum(int(r['bytes'])for r in old)==proof['bytes'],'Source size')
    copies=rows(E/'export.csv')
    exclusions=rows(E/'withheld.csv')
    keys={r['source']for r in copies}
    blocked={r['path']for r in exclusions}
    require(keys.isdisjoint(blocked) and keys|blocked==set(inventory),'Source coverage')
    require(len(copies)==len(keys)==len({r['copy']for r in copies}),'Duplicate in export')
    require(len(blocked)==len(exclusions),'Duplicate in retained material')
    def check(r):
        source=r['source']
        p=safe(r['copy'])
        require(r['source_sha256']==inventory[source]['sha256'],'Original digest '+source)
        if r['type']=='original':
            require(source==r['copy'] and r['sha256']==r['source_sha256'],'Original mismatch '+source)
        require(p.stat().st_size==int(r['bytes']) and digest(p)==r['sha256'],'Copy changed '+r['copy'])
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(check,copies))
    figures=rows(E/'paper-figures.csv')
    for r in figures:
        require(digest(safe(r['file']))==r['sha256']==inventory[r['original']]['sha256'],r['file'])
    print(f"OK. {len(copies):,} portable study files and {len(figures)} project illustrations verified.")
    print(f"All {len(inventory):,} original paths accounted for. {len(blocked):,} are inventoried only.")
    print("This check does not read the local media archives.",flush=True)


def links():
    require((ROOT/'research/VALIDATION.md').read_text(encoding='utf8').count('## Checking this edition')==1,
            'Unexpected portable validation section count')
    # Match Git's spelling even on Windows and never follow links out of the tree.
    files,folders=set(),set()
    for parent,dirs,names in os.walk(ROOT,followlinks=False):
        dirs[:]=[d for d in dirs if d not in ('.git','.venv','__pycache__','work','private','local')]
        part=Path(parent).relative_to(ROOT)
        folders.add(part.as_posix())
        for name in names:
            files.add((part/name).as_posix())
    md=[ROOT/name for name in sorted(files) if name.endswith('.md')]
    for f in ('README.md','REVIEW.md','paper/README.md','evidence/LOCAL.md','evidence/QUESTIONS.md','evidence/Questions.html','records/slides.md'):
        require(f in files,'Missing guide '+f)
    broken=[]
    count=0
    for p in md:
        content=p.read_text(encoding='utf-8-sig')
        for link in re.findall(r'\[[^\]\n]*\]\(([^()\n]+)\)',content):
            if link.startswith(('https:','http:','mailto:','#','...')):continue
            dest=unquote(re.split(r'[#?]',link)[0])
            if not dest or dest.startswith(('{','<')):continue
            linkpath=posixpath.normpath(posixpath.join(p.parent.relative_to(ROOT).as_posix(),dest))
            if linkpath not in files and linkpath not in folders:
                broken.append(f'{p.relative_to(ROOT)} -> {dest}')
            count+=1
    paper='\n'.join(p.read_text(encoding='utf-8') for p in P.glob('*.tex') if not p.name.startswith('proof.'))
    paths=set()
    for which,path in re.findall(r'\\(src|repo)\{([^{}]+)\}\{',paper):
        if '#' not in path:paths.add(('outputs/' if which=='src'else '')+path)
    paths.update(unquote(p) for p in re.findall(r'https://github.com/abbaasalif/video-reasoning-research/blob/main/([^}#]+)\}',paper))
    for path in sorted(paths):
        if path not in files:broken.append('paper -> '+path)
    for name in re.findall(r'\\input\{([^}]+)\}',paper):
        if 'paper/'+name+'.tex' not in files:broken.append('TeX include '+name)
    for s in ['questions.csv','comparisons.csv','reader-files.csv','reader-changes.csv']:
        for f in {v for r in rows(E/s) for k,v in r.items() if k in ('task_file','key_file','evidence_file','source')}:
            if f not in files:broken.append(s+' -> '+f)
    if broken:
        raise ValueError(f"{len(broken)} unresolved paths:\n"+'\n'.join(sorted(set(broken))[:50]))
    print(f"OK. {count:,} local Markdown links, {len(paths)} distinct paper file links and four CSV indexes.")


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    action=args.add_mutually_exclusive_group()
    action.add_argument('--data-only',action='store_true')
    action.add_argument('--links-only',action='store_true')
    opt=args.parse_args()
    try:
        if not opt.links_only:data()
        if not opt.data_only:links()
    except (OSError,ValueError,KeyError) as e:
        sys.exit(str(e))
