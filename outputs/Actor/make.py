"""Create image and video experiments. No answer labels are loaded."""
from tracking import *
import itertools
def save(root,b):
    h=sha(b)
    dest=root/(h+'.jpg')
    if not dest.exists():dest.write_bytes(b)
    return h
def prompt(t,video=False):
    valid='ABCDEF' if t['options'].splitlines()[-1].startswith('F.') else 'ABCDE'
    content=('The silent video shows 32 chronological samples.' if video else
        'The first sheet covers the whole video. The second sheet replays all or part of it. Read each sheet separately in time order from left to right, top to bottom. Some views may be magnified.')
    content+='\n'+t['question'].rstrip('?')+'?\n'+t['options']+'\nChoose '+valid[-1]+' if evidence is insufficient. Reply only with one letter from '+valid+'.'
    return content,valid
def build(cache,old,globaldir):
    files=cache/'images';files.mkdir(exist_ok=True)
    frames=cache/'video';frames.mkdir(exist_ok=True)
    original=records(Path('original_refs.jsonl'));new=records(Path('paired_refs.jsonl'))
    keymap={x['key']:x for name in ['source_clips','new_clips'] for x in records(Path(name+'.jsonl'))}
    look={phase:{x['id']:x for x in records(Path('locator',phase+'.jsonl'))} for phase in ['find','verify','seed']}
    positions={x['id']:x['center'] for x in records(Path('phrase_positions.jsonl'))}
    inputs={};tracks=[];videos={};sources={};keys={};times={}
    for t in original+new:
        k=t['key'];g=t['group']
        folder=(old if g in positions else cache)/k
        f=np.load(folder/'frames.npy',mmap_mode='r')
        if k not in keys:
            tr=json.loads((folder/'trace.json').read_text())
            assert tr['sha']==keymap[k]['sha'] and sha(f.tobytes())==tr['frames_hash']
            sources[k]=tr;times[k]=[x['seconds'] for x in tr['slots']]
            b=(globaldir/k/'local.jpg').read_bytes()
            assert sha(b)==keymap[k]['local']
            keys[k]=[save(files,b),save(files,board(f,list(range(2,128,8))))]
            vix=list(range(2,128,4))
            videos[k]=[save(frames,encode(tile(f[j],224,126))) for j in vix]
        track,b,z=enrich(t,f,*[look[p][g] for p in ['find','verify','seed']])
        track.update(seconds=[times[k][j] for j in track['indices']],length=sources[k]['length']/sources[k]['fps'])
        h=keys[k][0]
        inputs[g]=dict(global32=keys[k],actor=[h,save(files,b)],tracked=[h,save(files,z)])
        if g in positions:
            ix=window(max(0,min(127,positions[g])),'visible')
            inputs[g]['phrase']=[h,save(files,board(f,ix))]
            track['phrase_indices']=ix
        tracks.append(track)
    jobs=[];vid=[]
    for t in records(Path('tasks.jsonl')):
        g=t['group'];k=t['key']
        for video,arm,hs in [(False,a,b) for a,b in inputs[g].items()]+[(True,'native',videos[k])]:
            msg,valid=prompt(t,video)
            r=dict(id=t['id'],key=k,arm=arm,hashes=hs,prompt=msg,valid=valid)
            (vid if video else jobs).append(r)
    assert len(jobs)==352 and len(vid)==104 and len(sources)==68
    random.Random(240).shuffle(jobs)
    put('requests.jsonl',jobs);put('native.jsonl',vid);put('tracks.jsonl',tracks);put('trace.jsonl',list(sources.values()))
    print('Jobs',len(jobs),len(vid),'zooms',sum(t['zoomed'] for t in tracks))
def bundle(cache,name,video=False):
    with zipfile.ZipFile(name,'w',8) as z:
        for f in (['native.jsonl','qwen4.py','trial.py'] if video else ['open_vl.py','requests.jsonl','trial.py']):z.write(f)
        for h in sorted({h for r in records(Path('native.jsonl' if video else 'requests.jsonl')) for h in r['hashes']}):
            z.write(cache/('video' if video else 'images')/(h+'.jpg'),('video/' if video else 'cache/')+h+'.jpg')
    print(name,Path(name).stat().st_size)
if __name__=='__main__':
    cache=Path(sys.argv[1]);build(cache,Path(sys.argv[2]),Path(sys.argv[3]))
    bundle(cache,'../Actor-inputs.zip')
    if Path('qwen4.py').exists():bundle(cache,'../Actor-video.zip',True)

