from policy import *
import zipfile
def sync():
    file=Path('../../work/identity/sync.zip')
    with zipfile.ZipFile(file) as z:
        assert not z.testzip()
        for m in ['hardware.json','progress.jsonl']:Path(m).write_bytes(z.read(m))
        print(records(Path('progress.jsonl'))[-1])
        for t in tags[6:]:
            for path in [Path('runs',t+'.jsonl'),Path('decisions',t+'.json')]:
                if path.as_posix() not in z.namelist():continue
                b=z.read(path.as_posix())
                if path.suffix=='.jsonl':
                    if not b.endswith(b'\n'):b=b[:b.rfind(b'\n')+1]
                    assert len(b.splitlines())<=132
                    if path.exists():assert b.startswith(path.read_bytes())
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b)
        for name in ['execute.log','qwen3.log','smol.log','qwen25.log','qwen35.log','muse.log','server.log']:
            if name in z.namelist():Path('../../work/identity',name).write_bytes(z.read(name))
if __name__=='__main__':sync()

