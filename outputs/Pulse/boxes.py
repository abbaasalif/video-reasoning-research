"""Extract only official annotations corresponding to selected videos. Never imported for the QA run."""
from source_check import *
import hashlib,re
def main():
    z=zipfile.ZipFile(work/'valid_annotations.zip')
    a=z.read('all_valid.json')
    selected=json.loads(Path('labels.json').read_text())
    out=Path('annotations');out.mkdir(exist_ok=True)
    for k,v in selected.items():
        start=a.index(('"'+v['source']+'": {').encode())+len(v['source'])+4
        rec=json.JSONDecoder().raw_decode(a[start:start+4000000].decode('utf8',errors='ignore'))[0]
        assert rec['metadata']['video_id']==v['source']
        (out/(k+'.json')).write_text(json.dumps(rec['object_tracking']))
    print(len(selected),'records',hashlib.sha256(a).hexdigest())
if __name__=='__main__':main()
