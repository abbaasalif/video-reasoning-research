"""Post-hoc audit of sampling density inside annotated action intervals."""
from score import *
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
        assert rec['object_tracking']==load('annotations/'+k+'.json')
        selected[k]=rec['action_localisation']
    Path('intervals.json').write_text(json.dumps(selected))
def coverage():
    ann=load('intervals.json');out=[];summary=[]
    for k,events in ann.items():
        for e in events:
            start,end=e['frame_ids'];assert start<=end
            duration=(e['timestamps'][1]-e['timestamps'][0])/1e6
            group='short' if duration<1 else 'medium' if duration<3 else 'long'
            hits={a:sum(start<=i<=end for i in bank[k]['picks'][a])for a in arms}
            out.append(dict(clip=k,camera=labels[k]['camera'],event=e['id'],label=e['label'],first=start,last=end,seconds=round(duration,6),bin=group,**hits))
    for cam in ('all','stationary','moving'):
        for group in ('all','short','medium','long'):
            sub=[x for x in out if (cam=='all' or x['camera']==cam)and (group=='all'or x['bin']==group)]
            for a in arms:
                count=[x[a] for x in sub]
                summary.append(dict(camera=cam,bin=group,method=a,clips=len(set(x['clip']for x in sub)),events=len(sub),zero=count.count(0),one=count.count(1),multiple=sum(v>1 for v in count),coverage=round(100*sum(v>0 for v in count)/max(1,len(sub)),2)))
    dump('actions',out);dump('coverage',summary)
    print(len(out),'intervals across',summary[0]['clips'],'videos.')
if __name__=='__main__':
    if '--extract'in sys.argv:extract()
    coverage()
