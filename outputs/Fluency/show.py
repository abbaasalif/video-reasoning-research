"""Print raw Colab replies by recording, reader, run and zero-based slot. Standard library."""
from pathlib import Path
import argparse,json,hashlib,zipfile,re
def record(base,clip,reader,additional=False):
    if not re.fullmatch(r'[DF]\d{3}',clip):raise ValueError('Use a recording such as F001 or D006')
    which='dev'if clip[0]=='D'else 'test'
    dest=(base/'robust' if additional else base)/'raw'/which/reader
    meta=json.loads((dest/'runtime.json').read_bytes())
    n=int(clip[1:])
    if not 1<=n<=meta['videos']:raise ValueError('Recording outside the archive')
    archive='block%02d.zip'%((n-1)//meta['block_size'])
    block=dest/archive
    if hashlib.sha256(block.read_bytes()).hexdigest()!=meta['blocks'][archive]['sha']:raise ValueError('Block changed')
    with zipfile.ZipFile(block)as z:data=json.loads(z.read(clip+'.json'))
    if data['id']!=clip or data['tag']!=reader or data['hashes']!=meta['hashes']:raise ValueError('Provenance mismatch')
    return data
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('clip',help='D001 to D016 for development or F001 to F160 for evaluation')
    ap.add_argument('reader',choices=['qwen','smol'])
    ap.add_argument('slots',type=int,nargs='*',help='Zero-based request numbers. Leave empty to list the requests.')
    ap.add_argument('--extra',action='store_true',help='Use the question-last addendum')
    ap.add_argument('--json',action='store_true',help='Show every field for each selected request')
    args=ap.parse_args()
    r=record(Path(__file__).resolve().parent,args.clip,args.reader,args.extra)
    if not args.slots:
        for t in r['rows']:print(t['slot'],'/'.join(t['key']))
        return
    for i in args.slots:
        if i<0 or i>=len(r['rows']):raise SystemExit('Slot outside this recording')
        t=r['rows'][i]
        if args.json:
            print(json.dumps(t,ensure_ascii=False));continue
        print('\n',r['id'],r['tag'],'· slot',i,'·','/'.join(t['key']))
        print('Images',t['media_sha']or 'none')
        print(t['prompt'])
        print('Supplied beginning',repr(t['prefix']))
        print('Generated continuation',repr(t['reply']))
        print('Stop',t['stop'],'·',len(t['generated']),'generated tokens')
        if t['options']:print('Legal first-token logits',dict(zip(t['options'],t['scores'])))
if __name__=='__main__':main()
