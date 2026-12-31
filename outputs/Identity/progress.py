import os
from pathlib import Path
os.chdir('/content')
for n in ('progress.jsonl','execute.log','boot.log'):
    p=Path(n)
    if p.is_file():print(n,p.read_text(errors='replace')[-(510 if n=='execute.log' else 250):])
print('Sync size',Path('sync.zip').stat().st_size if Path('sync.zip').exists() else 0)

