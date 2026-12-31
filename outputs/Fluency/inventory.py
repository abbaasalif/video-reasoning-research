"""Verify original source records separately from the selection script. Optional source archive check."""
from pathlib import Path
import zipfile,hashlib,json,csv,re
from collections import Counter
from statistics import median
import zlib
from panel import load,read as table,sha
from panel import work,prev,write
def audit():
    q=load('selected.json')
    samples=load('samples.json');raw=(work.parent/'relations'/'all_valid.json').read_bytes()
    assert sha(raw)==load('census.json')['hashes']['all_valid.json']
    changes=Counter();bytes_full=0;labels=set();seconds=[];responses=[]
    clips=table('sources.csv')
    positions={m.group(1).decode():m.end()-1 for m in re.finditer(rb'"(video_[0-9]+)": \{',raw)}
    assert len(positions)==5900
    prior_bank=set(load('../Joint/previous.json'))|{r['sha']for r in load('../Joint/test.json')}
    prior_bank.update(v['sha256']for v in table('../Relations/sources.csv'))
    prior_bank.update(v['sha256']for v in table('../Operators/sources.csv'))
    assert len(prior_bank)==1365
    p=load('../Vision/boundary.json')['earlier']
    assert set(p.values()).issubset(prior_bank)
    for rec in clips:
        name=rec['id'];item=q[name];k=rec['source']
        i=positions[k]
        data=json.JSONDecoder().raw_decode(raw[i:i+7000000].decode('utf8',errors='ignore'))[0]
        assert data['metadata']==item['metadata'] and data['action_localisation']==item['events']
        assert data['metadata']['video_id']==k
        mp4=(work/'videos'/(name+'.mp4')).read_bytes()
        assert sha(mp4)==rec['sha256']and rec['sha256']not in prior_bank
        assert len(mp4)==item['bytes']and zlib.crc32(mp4)==item['member'][-1]
        bytes_full+=len(mp4)
        ratios=samples[name]
        seconds.append(ratios['n']/ratios['fps'])
        changes[ratios['n']-ratios['nominal']]+=1
        labels.update(item[v]for v in 'ab')
        responses.append(dict(id=name,source=k,verified=len(mp4)))
    report=dict(recordings=len(responses),prior_mp4=len(prior_bank),overlaps=0,total_bytes=bytes_full,
                selected_labels=len(labels),duration_seconds=dict(minimum=min(seconds),median=median(seconds),maximum=max(seconds)),
                decoded_minus_reported=dict(sorted(changes.items())),all_verified=True)
    write('source_check.json',report);print(report)
if __name__=='__main__':audit()
