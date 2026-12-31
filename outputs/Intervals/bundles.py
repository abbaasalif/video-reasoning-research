"""Repackage from archived inputs without labels or credentials."""
from trial import *
import zipfile,shutil
from reentry import patch,inputs,tile,encode
def bundles():
    import pack_input
    with zipfile.ZipFile('../Search-answer.zip','w') as z:
        z.write('extra.jsonl','requests.jsonl')
        for h in sorted({r['hashes'][1] for r in records(Path('extra.jsonl'))}):z.write('cache/'+h+'.jpg')
    with zipfile.ZipFile('../Semantic-input.zip','w') as z:
        jobs=records(Path('blind.jsonl'))
        z.writestr('search.json',json.dumps([dict(group=r['id'],key=r['key'],phrase=r['phrase'],hashes=r['hashes']) for r in jobs]))
        for h in sorted({h for r in jobs for h in r['hashes']}):z.write('annotation_media/'+h+'.jpg','media/'+h+'.jpg')
        pairs=[v['id'] for v in records(Path('reentries.jsonl'))]
        for h in pairs:
            for suffix in ['seed','cand']:
                f=h+'_'+suffix+'.jpg';z.write('crop_pairs/'+f,f)
        z.writestr('checks.json',json.dumps(pairs))
if __name__=='__main__':bundles()
