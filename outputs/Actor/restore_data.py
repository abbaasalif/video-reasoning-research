"""Rebuild masked video banks and global views using the original source archives."""
from dense import *
def restore_member(x,src,root):
    names=list(json.loads(Path('sources.json').read_text()))
    file=src/names[3 if x['key'].startswith('M') else 2]
    folder=root/x['key'];folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(file) as z,tempfile.TemporaryDirectory(dir=folder) as work:
        mp=Path(work)/'clip.mp4'
        data=z.read(x['member'])
        assert sha(data)==x['sha']
        mp.write_bytes(data)
        tr=decode(mp,folder)
        tr.update(key=x['key'],sha=x['sha'],member=x['member'])
        pack,_=read_video(mp,16)
        b=board(pack['local'],list(range(16)))
        assert sha(b)==x['local'],('global sheet changed',x['key'])
        (folder/'local.jpg').write_bytes(b)
        (folder/'trace.json').write_text(json.dumps(tr),'utf8')
    return tr
if __name__=='__main__':
    src=Path(sys.argv[1]);dest=Path(sys.argv[2])
    original=records(Path('trace.jsonl'))
    checks={x['key']:x['frames_hash'] for x in original}
    for x in records(Path('source_clips.jsonl'))+records(Path('new_clips.jsonl')):
        r=restore_member(x,src,dest)
        if r['key'] in checks:assert r['frames_hash']==checks[r['key']]
        print(x['key'],'verified',flush=True)
