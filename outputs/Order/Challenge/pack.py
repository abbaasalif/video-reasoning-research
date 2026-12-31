from pathlib import Path
import zipfile
with zipfile.ZipFile('../../Challenge-input.zip','w',8) as z:
    for name in 'trial protocol guarded evaluate gguf open_vl prepare_gguf suite launch'.split():
        file=Path(name+'.py')
        compile(file.read_text('utf-8-sig'),str(file),'exec')
        z.write(file)
    for p in sorted(Path('clips').glob('*')):z.write(p)
