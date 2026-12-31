"""Stage an inference-only directory. No test answers, family metadata, calls or overwrites."""
import os,sys,shutil
from pathlib import Path
from score import check_frozen
from repair_io import fix
def stage(target):
    check_frozen()
    target=target.resolve()
    for protected in ('cache','bank','runs','decisions','derived'):
        if target.is_relative_to(Path(protected).resolve()):raise ValueError('Choose a separate directory.')
    target.mkdir(parents=True,exist_ok=False)
    for p in 'open_vl.py gguf.py prepare_gguf.py trial.py run8.py cases.json policy.py vision.py program.py hosted.py transport.py gpu_info.py'.split():
        shutil.copyfile(p,target/p)
    for d in ['cache','bank']:shutil.copytree(d,target/d)
    for d in ['runs','decisions','events','errors','derived']:(target/d).mkdir()
    before=Path.cwd()
    try:
        os.chdir(target)
        fix()
    finally:os.chdir(before)
    print('Staged inference files in',target)
if __name__=='__main__':stage(Path(sys.argv[1]))
