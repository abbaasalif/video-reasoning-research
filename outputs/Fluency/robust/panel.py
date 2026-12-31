"""Freeze a disjoint panel from the Perception Test validation annotations. No predictions."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations
import sys,csv,json,hashlib,re,zipfile
base=Path(__file__).resolve().parent
work=base.parents[2]/'work'/'fluency_b'
prev=work.parent/'chronicle'
SEED=390630
DEV=16
TEST=160
N=TEST+DEV
VURL='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip'
AURL='https://storage.googleapis.com/dm-perception-test/zip_data/valid_annotations.zip'
CURL='https://storage.googleapis.com/dm-perception-test/misc/cut_frame_mapping_valid.json'
OLD='Chronicle Pulse Inquiry Resolve-complete/Resolve Branch Tempo Reader Vision'.split()
def sha(b):return hashlib.sha256(b).hexdigest()
def key(*items):return sha('|'.join(map(str,(SEED,*items))).encode())
def load(p):return json.loads(Path(p).read_bytes())
def write(p,d):Path(p).write_bytes((json.dumps(d,ensure_ascii=False,indent=1)+'\n').encode())
def table(p,rows):
    with Path(p).open('w',encoding='utf8',newline='')as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');out.writeheader();out.writerows(rows)
def read(p):
    with Path(p).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
