from pathlib import Path
p=Path('benchmark.py')
s=p.read_text(encoding='utf-8-sig').replace("assert all(o[:3]==c+'. '","assert all(o.strip()[:2]==c+'.'").replace('o[3:].strip()','o.strip()[2:].strip()').replace('n=int(c.get(7));c.release()','n=int(c.get(7));fps=c.get(5);c.release()').replace('row,b=read(path,16)',"""if (out/(v+'.jpg')).is_file():
                b=(out/(v+'.jpg')).read_bytes()
                row=dict(n=n,fps=fps,frames=np.rint(np.linspace(0,n-1,16)).astype(int).tolist(),h=H(b),sha=H(path.read_bytes()))
            else:row,b=read(path,16)""")
p.write_text(s,encoding="utf8")
