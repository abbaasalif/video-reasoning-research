from pathlib import Path
def src(f):return Path('../Compare/'+f+'.py').read_text(encoding='utf-8-sig')
p=src('policy')
parser=p[p.index('def parse'):p.index('def branch')].replace('def parse','def initial')
parser+=src('repair').split('initial=policy.parse\n')[1].split('def same')[0]
parser+=src('robust').split('import shutil\n')[1].split('def run')[0].replace('def explicit','def parse').replace('if len(singles)==1','if len(singles)==1 and singles<=set(r["allowed"])')
p=p[:p.index('guide=')]+parser+Path('rules.txt').read_text(encoding='utf-8-sig')+'\n'+p[p.index('def rounds'):]
p=p.replace("choices=[read(i,r['key'],a,t) or ('D' if t==1 else 'F') for t in range(1,phase)] if a!='direct' else []","choices=resolve(i,r,a,phase)")
p=p.replace("a,b=[read(i,r['key'],arm,t) for t in [1,2]]","a,b=resolve(i,r,arm,3)\n            penalty=.4*sum(not read(i,r['key'],arm,t) for t in [1,2])").replace("value=score(r,a,b)","value=round(score(r,a,b)-penalty,4)")
p=p.replace("extended=True","extended='retry' if tag=='neon' else True")
Path('policy.py').write_text(p)
