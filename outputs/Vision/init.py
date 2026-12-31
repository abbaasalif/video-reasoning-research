from pathlib import Path
s=Path('../Reader/sample.py').read_text().replace('813722','2179043').replace("'Tempo']","'Tempo','Reader']").replace("history={p.as_posix():digest(p)for p in Path('..').glob('*/**/*.mp4')if p.parts[1]!='Reader' }".replace("' }","'}"),"history=load('../Reader/boundary.json')['earlier'];history.update({p.as_posix():digest(p)for p in Path('../Reader/videos').glob('*.mp4')})")
s=s[:s.index('    import re')]+'''    counts={'random':64}
    chosen=list(pool)[:64]
'''+s[s.index('    for j,k in enumerate(chosen)'):]
s=s.replace("'before' if j<16 else 'after' if j<32 else 'random'","'random'")
Path('sample.py').write_text(s)
for f in ['ship.py','stage.py','transfer.py','../../work/visual/attach.py']:
 p=Path(f);p.write_text(p.read_text().replace('work/reader','work/visual').replace('readerft','visionfit'))
