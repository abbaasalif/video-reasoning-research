"""Freeze the extra copy-selected format. No scoring on test questions."""
import hashlib
from panel import load,read,write,sha,Path
from datetime import datetime,timezone
from questions import plan,build,material,OPTIONS
from receive import digest
def lock():
    dev=load('development.json')
    for k,h in dev['hashes'].items():assert sha(Path(k).read_bytes())==h
    choice=load('selection.json')
    for k,h in choice['proof'].items():assert sha(Path(k).read_bytes())==h
    calls=load('test.json');assert len(calls)==160
    hashes={};tot=0
    for tag,style in sorted(choice['chosen'].items()):
        assert style in OPTIONS
        schedule=list(plan(tag,'test',style))
        assert len(schedule)==len(set(schedule))==320
        proof=hashlib.sha256()
        for r in calls:
            seen=set()
            for slot,args in enumerate(schedule):
                body,pfx,opts=build(r,args)
                assert (body,pfx)not in seen and not opts
                seen.add((body,pfx))
                if args[-1]in('min','max'):assert (body,'')in seen and pfx
                assert ('operation is given'in body)==(args[2]=='copy')
                digest(proof,r['id'],slot,args,body,pfx,opts,r['sheet']);tot+=1
        hashes[tag]=proof.hexdigest()
    assert tot==102400
    files=set(dev['hashes'])|set(choice['proof'])|set('development.json selection.json lock.py receive.py launch.py ship.py transfer.py'.split())
    obj=dict(passed=True,test_generations=tot,chosen=choice['chosen'],prompt_sha256=hashes,hashes={k:sha(Path(k).read_bytes())for k in sorted(files)})
    if Path('preflight.json').exists():
        old=load('preflight.json');old.pop('locked_at_utc');assert obj==old
    else:write('preflight.json',dict(locked_at_utc=datetime.now(timezone.utc).isoformat(),**obj))
    print('Verified',tot,'planned generations',hashes)
if __name__=='__main__':lock()
