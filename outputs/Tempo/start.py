from policy import *
import subprocess
ps={}
for t in sys.argv[1:] or tags[:6]:
    assert t in tags[:6]
    p=Path('../../work/tempo',t+'.log')
    with p.open('a') as f:ps[t]=subprocess.Popen([sys.executable,'-u','policy.py',t],stdout=f,stderr=subprocess.STDOUT)
for t,p in ps.items():print(t,p.wait(),flush=True)










