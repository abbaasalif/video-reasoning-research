"""Reexecute every proposed inspection in a temporary workspace, preserving the logs."""
from score import *
import shutil
def run():
    check_frozen()
    rows=[]
    root=Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree('bank',Path(tmp,'bank'))
        try:
            for t in tags:
                ix={(r['id'],r['phase']):r for r in records(Path('runs',t+'.jsonl'))if r['arm']=='python'}
                if len(ix)!=48:continue
                for k in labels:
                    expected=ix[k,4]['execution']
                    os.chdir(tmp)
                    actual=program.run(case[k],ix[k,1]['output'])
                    os.chdir(root)
                    assert {u:v for u,v in actual.items() if u!='h'}=={u:v for u,v in expected.items() if u!='h'},(t,k)
                    rows.append(dict(model=t,clip=k,result='success' if expected['ok'] else expected['error'],same_operation=True,same_bytes=actual==expected if expected['ok'] else ''))
        finally:os.chdir(root)
    dump('program_replay',rows)
    print(Counter(r['same_bytes'] for r in rows))
if __name__=='__main__':run()
