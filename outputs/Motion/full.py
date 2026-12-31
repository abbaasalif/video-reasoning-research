"""Colab cell. Start from zero with native, uncached Qwen and one four-presentation case per batch."""
import sys,hashlib,os,json,subprocess
from pathlib import Path
os.chdir('/content')
assert not list(Path('records').glob('*.json')) and not Path('runtime.json').exists()
old=int(Path('run.pid').read_text());cmd=Path(f'/proc/{old}/cmdline')
assert not cmd.exists()or b'reader.py'not in cmd.read_bytes()
assert 'Cache changed logits' in Path('run.log').read_text()
manifest=json.loads(Path('upload.json').read_bytes())
for name,h in manifest['entries'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==h
Path('options.json').write_text(json.dumps(dict(E35_BATCH='4',E35_FULL='1')))
p=subprocess.Popen([sys.executable,'-u','reader.py'],stdout=open('run.log','a'),stderr=subprocess.STDOUT,
   env=dict(os.environ,E35_BATCH='4',E35_FULL='1'),start_new_session=True)
Path('run.pid').write_text(str(p.pid))
print('Started uncached four-presentation batches from zero',p.pid)
