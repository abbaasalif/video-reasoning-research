from pathlib import Path
def adapt(name,changes):
    x=Path('../Identity',name+'.py').read_text(encoding='utf-8-sig').replace('identity-input','general-input').replace('work/identity','work/general')
    for a,b in changes:
        assert a in x,a
        x=x.replace(a,b)
    Path(name+'.py').write_text(x)
adapt('open_vl',[("cap=48 if group[0]['arm']=='locate' else 16","cap=64 if group[0]['arm']=='python' else 16"),("bs=2 if tag=='muse' else 4","bs=2 if tag=='muse' else 4")])
adapt('gguf',[("max_tokens=48 if r['arm']=='locate' else 16","max_tokens=64 if r['arm']=='python' else 16")])
adapt('sync',[('<=132','<=420'),("        for name in ['execute.log'", """        for name in z.namelist():
            if re.fullmatch(r'derived/[a-f0-9]{64}\\.jpg',name):
                b=z.read(name)
                assert hashlib.sha256(b).hexdigest()==Path(name).stem
                Path('derived').mkdir(exist_ok=True)
                Path(name).write_bytes(b)
        for name in ['execute.log'""")])
adapt('boot',[("        gpu=subprocess", """        for f in Path('derived').glob('*.jpg'):
            import hashlib
            b=f.read_bytes()
            if hashlib.sha256(b).hexdigest()==f.stem:z.writestr(f.as_posix(),b)
        gpu=subprocess"""),("zipfile.ZipFile('general-input.zip').extractall()", """if not Path('general-input.zip').exists():
    with open('general-input.zip','wb') as out:
        for f in sorted(Path('.').glob('part-*.bin')):out.write(f.read_bytes())
zipfile.ZipFile('general-input.zip').extractall()""")])
adapt('launch',[("assert zipfile.ZipFile('general-input.zip').testzip() is None", """import hashlib
m=json.loads(Path('parts.json').read_text())
for f,h in m.items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h""".replace("import hashlib","import json,hashlib"))])

