from score import *
import zipfile
bundle=Path('../Shell-study.zip')
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for f in sorted(Path('.').rglob('*')):
        if f.is_file() and f.suffix in ['.py','.js','.html','.md','.jpg','.csv','.jsonl','.json'] and not f.parts[0] in ['tracks','__pycache__'] and f.name!='sweep.py':
            z.write(f,'Shell/'+f.as_posix())
    for k in keys:
        f=src/'videos'/(k+'.mp4');z.write(f,'VSTAT/videos/'+f.name,compress_type=0)
        if real(k):
            g=src/'measure'/(k+'.json');z.write(g,'VSTAT/measure/'+g.name)
    for f in Path('cache').glob('*.jpg'):z.write(f,'VSTAT/cache/'+f.name)
    for name in ['requests.jsonl','solver.jsonl']:
        z.writestr('VSTAT/'+name,''.join(json.dumps(r)+'\n' for r in records(src/name) if r['id'] in keys))
    z.writestr('VSTAT/questions.json',json.dumps(rows,indent=2))
    z.writestr('VSTAT/sources.csv','\n'.join(s for s in (src/'sources.csv').read_text().splitlines() if s.startswith(('id,','shell_game'))))
    z.writestr('START.md','Extract all folders, then open [the interactive study](Shell/Study.html) or read [the findings](Shell/Findings.md). The adjacent VSTAT folder supplies the videos. Data by Sihyun Yu et al., CC BY 4.0. See Shell/README.md for credit and changes.')
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None
    assert len([k for k in z.namelist() if k.endswith('.mp4')])==60
    print('Verified',len(z.namelist()),'members and',bundle.stat().st_size,'bytes')
