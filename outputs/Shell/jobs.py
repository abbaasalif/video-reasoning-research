from core import *
import shutil,zipfile
def jobs():
    requests=[x for x in records(src/'requests.jsonl') if x['id'] in panel and x['arm'] in ('direct','dense')]
    for j in requests:
        for h in j['hashes']:shutil.copyfile(src/'cache'/(h+'.jpg'),Path('cache',h+'.jpg'))
    for j in list(requests):
        if j['arm']!='dense':continue
        dest=Path('paths',j['id']+'.json')
        if not dest.exists():continue
        r=json.loads(dest.read_text())
        name=['Left','Center','Right'][r['start']]
        line=j['prompt'].split('\n')
        events=' '.join('LC' if a==0 else 'CR' for _,a in r['swaps'])
        q='Use these automatic visual measurements as given. The target starts at '+name+'. Detected changes in screen order follow. LC exchanges the current left and center cups and CR exchanges center and right. Apply every exchange in order, including camera-induced changes. '+events
        requests.append(dict(j,arm='tracked',prompt='\n'.join([q]+line[1:])))
        # Each row only describes movement inside one quarter. Identity labels reset each quarter.
        o=[0,1,2];moves=[];prev=o.copy();edges=np.linspace(0,len(r['track']),5).astype(int)[1:]
        for boundary in edges:
            o=[0,1,2]
            for i,a in r['swaps']:
                if i<boundary:o[a],o[a+1]=o[a+1],o[a]
            moves.append(' '.join('LCR'[l]+'->'+'LCR'[o.index(prev[l])] for l in range(3)))
            prev=o.copy()
        assert prev==r['end']
        prompt='Use automatic cup tracking. The target starts at '+name+'. L=left, C=center, R=right. Each row maps positions at the START of that segment to positions at its END. Follow the target through all four segments in chronological order. Apply one mapping per row.\n'+'\n'.join(moves)
        requests.append(dict(j,arm='segments',prompt='\n'.join([prompt]+line[1:])))
    for r in requests:r['allowed']='ABC'
    Path('requests.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in requests))
    print(len(requests))
    if len(requests)==48:
        with zipfile.ZipFile('../Shell-input.zip','w',8) as z:
            for f in ['requests.jsonl','trial.py','gguf.py','prepare_gguf.py','open_vl.py','run8.py','pro.py',*Path('cache').glob('*.jpg')]:z.write(f)
if __name__=='__main__':jobs()

