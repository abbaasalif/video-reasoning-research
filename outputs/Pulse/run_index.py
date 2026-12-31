"""Parallel launcher. No model requests."""
import subprocess,sys,os
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
n=int(sys.argv[1])if len(sys.argv)>1 else 3
if not Path('freeze.json').exists():subprocess.run([sys.executable,'prepare.py','--freeze'],check=True)
jobs=[subprocess.Popen([sys.executable,'-u','prepare.py',str(i),str(n)])for i in range(n)]
assert [x.wait()for x in jobs]==[0]*n
subprocess.run([sys.executable,'prepare.py','--combine'],check=True)
subprocess.run([sys.executable,'stage.py'],check=True)
subprocess.run([sys.executable,'sources.py'],check=True)
subprocess.run([sys.executable,'stage_check.py'],check=True)

