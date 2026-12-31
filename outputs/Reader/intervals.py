"""Post-hoc audit of sampling density inside annotated action intervals."""
from sample import *
labels=load('labels.json')
from source_check import work
import zipfile
def extract():
    a=zipfile.ZipFile(work/'valid_annotations.zip').read('all_valid.json')
    assert hashlib.sha256(a).hexdigest()=='05445b4a14a0d893017ffa2bf8ba530eb8874f27c6031ea45642818878a861e9'
    selected={}
    for k,v in labels.items():
        start=a.index(('"'+v['source']+'": {').encode())+len(v['source'])+4
        rec=json.JSONDecoder().raw_decode(a[start:start+4000000].decode('utf8',errors='ignore'))[0]
        assert rec['metadata']['video_id']==v['source']
        if k=='v00':print(list(rec),list(rec['mc_question'][0]) if rec.get('mc_question') else '')
        selected[k]=rec['action_localisation']
    Path('intervals.json').write_text(json.dumps(selected))

if __name__=='__main__':extract()
