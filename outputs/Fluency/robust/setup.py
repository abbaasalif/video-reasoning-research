"""Create the companion runner from the main study's frozen code. Execute from this folder."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json
def put(name,s):
    if isinstance(s,str):s=s.encode()
    p=Path(name)
    if p.is_file():assert p.read_bytes()==s,name
    else:p.write_bytes(s)
def original(name):return (Path('..')/name).read_text(encoding='utf8')
for name in ['engine.py','reader.py','legacy.py','dev.json','test.json','policies.py','responses.py']:
    put(name,(Path('..')/name).read_bytes())
query=original('questions.py')
prefix=query[:query.index('def build(')]
ext=Path('extra.py').read_text(encoding='utf8')
put('questions.py',prefix+'\n'+ext[ext.index('OPTIONS='):])
put('panel.py',original('panel.py').split('def prior():')[0].replace("base.parents[1]/'work'/'fluency'","base.parents[2]/'work'/'fluency_b'"))
put('launch.py',original('launch.py').replace("folder='flow39'+","folder='flow39b'+"))
put('receive.py',original('receive.py').replace("'flow39'+","'flow39b'+"))
put('ship.py',original('ship.py').replace("'flow39'+","'flow39b'+").replace("'sheets/'","'../sheets/'").replace('404480','102400'))
put('transfer.py',original('transfer.py').replace('../../work/fluency','../../../work/fluency_b').replace("folder='flow39'+","folder='flow39b'+").replace("80 if split=='dev'else 1344 if tag=='qwen'else 1184","160 if split=='dev'else 320"))
put('calibrate.py',original('calibrate.py').replace('import STYLES','import OPTIONS as STYLES').replace("int(style=='phrase')","-STYLES.index(style)").replace('==2560','==5120').replace('==1536','==3072').replace('if Path(\'selection.json\')','if Path(\'selection.json\')'))
from panel import work,load,write,sha
from questions import plan,build
for p in Path('.').glob('*.py'):ast.parse(p.read_text(encoding='utf8'))
work.mkdir(exist_ok=True,parents=True)
assert len(list(plan('qwen','dev')))==160
data={k:sha(Path(k).read_bytes())for k in ['questions.py','extra.py','protocol.md','calibrate.py','policies.py','responses.py','reader.py','engine.py','legacy.py','dev.json','test.json']}
if not Path('development.json').exists():write('development.json',dict(utc=datetime.now(timezone.utc).isoformat(),hashes=data))
else:assert load('development.json')['hashes']==data
print('Frozen development files',len(data))
