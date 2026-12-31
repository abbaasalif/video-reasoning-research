"""Private model inputs for Colab. Only prompts, boards, runner and common functions."""
from trial import *
import zipfile
def build(cache,dest):
    req=records(Path('complete.jsonl'))
    hashes={r['key']:r['hashes'] for r in req}
    assert len(hashes)==124 and len(req)==750
    assert all(r['hashes']==hashes[r['key']] and set(r)=={'id','key','hashes','valid','prompt','arm'} for r in req)
    with zipfile.ZipFile(dest,'w',8) as z:
        for f in ['open_vl.py','trial.py']:z.write(f)
        z.write('complete.jsonl','requests.jsonl')
        for key in sorted(hashes):
            p=cache/key/'local.jpg'
            assert hashes[key]==[hashlib.sha256(p.read_bytes()).hexdigest()]
            z.write(p,'cache/'+key+'/local.jpg')
if __name__=='__main__':build(Path(sys.argv[1]),sys.argv[2])
