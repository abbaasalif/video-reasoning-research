"""Rebuild the motion decisions from prompt text, independently of the prompt and scoring modules."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,re,itertools,json,hashlib,math,ast
import numpy as np
def read(name):
    with open(name,encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def js(name):return json.loads(Path(name).read_bytes())
def lines(name):
    with open(name,encoding='utf8')as f:
        for line in f:yield json.loads(line)
def digest(name):return hashlib.sha256(Path(name).read_bytes()).hexdigest()
arms='image estimate guided exact wrong text_estimate text_exact explicit_estimate explicit_exact'.split()
def check():
    assets=js('preflight.json');run=js('runtime.json');movies=js('movies.json');labels=js('labels.json')
    clips=js('clips.json');bank={r['id']:r for r in movies}
    assert run['objects']==len(bank)==assets['objects']and run['complete']and run['frozen']
    assert run['paired_pixels_checked']==64
    assert not run['cache']or (run['verification']and all(z['processor_equal']and z['logit_gap']==0 for z in run['verification']))
    assert run['revision']=='89644892e4d85e24eaac8bacfd4f463576704203'
    assert run['hashes']['tracks.safetensors']=='17d679e9b940b6bba12a23f7ee783fb7f4ad0155d11e247ac5beaf987fbfa6bd'
    hashes={**assets['hashes'],**{('../Tracks/'if n in ['hardware.json','tracks.py','tracks.safetensors']else '')+n:h for n,h in run['hashes'].items()}}
    for name,sha in hashes.items():assert digest(name)==sha,name
    assert len({x['source']for x in clips.values()})==len(clips)==assets['main']+assets['stress']
    old=np.load('historical.npz');now=np.load('selected.npz');past=set(old['davis'])
    assert len(now['keys'])==len(clips)
    codes=np.concatenate([old['fp'],now['fp']])
    all_min=1.0
    for i,c in enumerate(now['fp'],len(old['fp'])):
        for fingerprint in (c,c[::-1]):
            val=float((codes[:i]!=fingerprint).mean(axis=(1,2)).min())
            all_min=min(val,all_min);assert val>.18
    for v,clip in clips.items():
        assert not past.intersection(clip['files'])
        past.update(clip['files'])
        assert len(clip['frames'])==15
    features={r['id']:r for r in lines('features.jsonl')}
    assert set(bank)==set(features)==set(labels)
    tracking={(r['id'],r['method']):r for r in read('tracking.csv')}
    for r in read('point_controls.csv'):
        for k in ['stationary','centroid','centroid_shift']:
            s=tracking[r['id'],k]
            assert r[k+'_hits']==s['hit']and r[k+'_both']==s['both'] and r[k+'_all']==s['all_frames']
    paths=js('paths.json')
    motion={(r['id'],r['axis']):r for r in read('motion.csv')}
    independent={(r['id'],r['axis']):r for r in read('controls.csv')}
    assert set(motion)==set(independent)
    for index,r in motion.items():
        b=independent[index]
        assert np.isclose(float(r['grid']),float(b['grid']),atol=1e-7)
        assert r['grid_ok']==b['grid_sign']and r['scene_ok']==b['scene_sign']
        assert b['stationary_both']==tracking[index[0],'stationary']['both']
    maxerr=0
    for key,m in bank.items():
        assert digest('images/'+key+'.jpg')==m['h']==features[key]['h']
        g=labels[key];x,y=m['anchor']
        ms=np.load('masks/'+g['video']+'.npz')['m']
        assert ms[7,y,x]==g['object']
        feat=features[key]
        assert feat['replay_equal']and feat['vision_reversal_equal']
        for field in ['estimate','guided']:
            f,b=feat[field]['forward'],feat[field]['reverse']
            maxerr=max(maxerr,max(abs(i+j)for i,j in zip(f['vector'],b['vector'])))
            pts=np.rint(np.array(f['path'])+[x,y]).astype(int)
            inside=[0<=i<192 and 0<=j<128 and ms[t,j,i]==g['object']for t,(i,j)in enumerate(pts)]
            tr=tracking[key,field]
            assert sum(inside)==int(tr['hit'])and int(inside[0]and inside[-1])==int(tr['both'])
            assert paths[key][field]['mask_id'][7]==g['object']
        for u in m['axes']:
            delta=g['centers'][-1][u]-g['centers'][0][u]
            row=motion[key,'xy'[u]]
            assert abs(delta)>=9.6 and math.isclose(delta,float(row['reference']))
            for field in ['estimate','guided','trajectory','guided_path','grid','lk','stationary','scene']:
                v=float(row[field]or 0)
                assert int(v*delta>0)==int(row[field+'_ok'])
    assert maxerr<.01
    rawviews=Counter();first={};strict=defaultdict(list);numerical=Counter();ref=Counter()
    trials={(r['id'],r['axis'],r['form'],int(r['order']),int(r['rev'])):r for r in read('trials.csv')}
    assert len(trials)==assets['axis_cases']*8
    seen=set()
    for p in lines('predictions.jsonl'):
        key=p['id'];u=p['axis'];a=p['arm'];order=p['order'];direction=p['rev'];form=p['form']
        assert p['h']==bank[key]['h']
        ident=(key,'xy'[u],form,order,direction)
        assert a in arms and (a,ident)not in seen
        seen.add((a,ident));r=trials[ident]
        panel=r['panel']
        prompt=p['prompt']
        assert prompt.count('<|image_pad|>')==(0 if a.startswith('text_')else 15)
        answer_options=re.findall(r'\n[AB]\. (.+?)\n',prompt.replace('\nB. ','\n\nB. '))
        assert answer_options==[r['A'],r['B']]
        if form=='direction':
            options=(['left','right'],['up','down'])[u]
            assert ('horizontal','vertical')[u]+' image axis?'in prompt
        else:
            options=['first frame','last frame']
            assert ('rightmost','lowest')[u]+' in the image?'in prompt
        assert answer_options==options[::-1 if order else 1]
        centers=labels[key]['centers'][::-1 if direction else 1]
        pos=centers[-1][u]>centers[0][u]
        truth=options[int(pos)]
        assert r[r['truth']]==truth
        answer='B' if p['scores'][1]>p['scores'][0]else 'A'
        assert p['answer']==answer==r[a]
        assert [float(r[a+'_A']),float(r[a+'_B'])]==p['scores']
        correct=int(r[answer]==truth)
        assert int(r[a+'_ok'])==correct
        strict[panel,key,u,form,a].append(correct)
        ref[panel,a]+=correct;rawviews[panel,a]+=1
        values=re.findall(r'Horizontal ([+-][0-9]+\.[0-9]{3}), vertical ([+-][0-9]+\.[0-9]{3})\.',prompt)
        assert len(values)==int(a!='image')
        if values:
            vec=list(map(float,values[0]))
            if a in ['exact','text_exact','explicit_exact','wrong']:
                checkvec=np.subtract(centers[-1],centers[0])*(-1 if a=='wrong'else 1)
            else:
                field='guided' if a=='guided'else 'estimate'
                checkvec=np.array(features[key][field]['forward']['vector'])*(-1 if direction else 1)
            assert np.max(np.abs(checkvec-vec))<=.00050001
            good=bool(vec[u] and options[int(vec[u]>0)]==truth)
            if a=='exact':assert good
            if a=='wrong':assert not good
            if a in ['estimate','guided']:assert good==bool(int(r[a+'_sign_ok']))
            numerical[panel,a]+=int(good)
            if a in ('exact','estimate','wrong','guided'):
                masked=re.sub(r'Horizontal [+-][0-9]+\.[0-9]{3}, vertical [+-][0-9]+\.[0-9]{3}\.','V',prompt)
                assert first.setdefault(ident,masked)==masked
    assert len(seen)==len(trials)*9==assets['expected_predictions']
    assert all(len(x)==4 for x in strict.values())
    successes=Counter()
    for (panel,key,u,form,a),block in strict.items():successes[panel,a]+=int(all(block))
    for r in read('results.csv'):
        if r['scope']not in ('main','opposite'):continue
        ix=(r['scope'],r['arm'])
        assert successes[ix]==int(r['strict'])and ref[ix]==int(r['correct'])and rawviews[ix]==int(r['responses'])
    c=Counter()
    for case in read('cases.csv'):
        s=case['panel'];ukey=case['id'];u='xy'.index(case['axis']);f=case['form']
        solve={a:int(all(strict[s,ukey,u,f,a]))for a in arms}
        assert all(int(case[a])==solve[a]for a in arms)
        if s=='main':c[solve['estimate'],solve['exact']]+=1
    result=js('primary.json')
    assert result['lost']==c[1,0]and result['fixed']==c[0,1]and result['after']==c[0,1]+c[1,1]
    assert result['before']==c[1,0]+c[1,1]and sum(c.values())==result['n']==assets['main']*4
    checks=dict(passed=True,recordings=len(clips),targets=len(movies),case_count=len(strict)//len(arms),
                questions=len(trials),predictions=len(seen),max_tracker_reversal_gap_px=maxerr,
                min_duplicate_distance=all_min,all_four_main=dict(both=c[1,1],fixed=c[0,1],lost=c[1,0],neither=c[0,0]),
                prompt_sign_matches={' '.join(k):v for k,v in numerical.items()},
                raw_sha256={k:digest(k)for k in ['predictions.jsonl','features.jsonl','trials.csv','cases.csv','motion.csv','tracking.csv','results.csv','runtime.json']})
    Path('verification.json').write_text(json.dumps(checks,indent=1))
    print('PASS', {k:v for k,v in checks.items()if k not in ['raw_sha256','prompt_sign_matches']})
if __name__=='__main__':check()
