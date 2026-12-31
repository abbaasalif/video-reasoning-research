"""Make the two GPU runners use the same media lookup as the hosted runner."""
from pathlib import Path
def fix():
    edits={'open_vl.py':"[(cache/(h+'.jpg')).read_bytes() for h in r['hashes']]",'gguf.py':"[(Path('video' if r['arm']=='native' else 'cache')/(h+'.jpg')).read_bytes() for h in r['hashes']]"}
    for file,expr in edits.items():
        f=Path(file)
        s=f.read_text(encoding='utf-8-sig')
        if expr in s:
            s=s.replace(expr,"__import__('policy').read_media(r)")
            compile(s,file,'exec')
            tmp=f.with_suffix('.tmp');tmp.write_text(s);tmp.replace(f)
        assert "__import__('policy').read_media(r)" in f.read_text()
if __name__=='__main__':fix()
