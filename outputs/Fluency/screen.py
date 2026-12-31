"""E39 source summary. Run before examining any model output."""
from panel import load,read,Path,Counter,write,table
from statistics import median
subjects=load('selected.json');samples=load('samples.json')
rows=read('overlap.csv');brief=[]
for split,pfx in [('development','D'),('test','F')]:
    parts={k:x for k,x in subjects.items()if k.startswith(pfx)}
    sub=[x for x in rows if x['id'].startswith(pfx)]
    specs=[(k,z)for k,d in parts.items()for z in d['events'] if z['label']in(d['a'],d['b'])]
    counts=Counter((k,z['label'])for k,z in specs)
    times=[samples[k]['n']/samples[k]['fps']for k in parts]
    names={v['label']for k,v in specs}
    multiple=sum(counts[k,x['b']]>1 for k,x in parts.items())
    near=lambda z:min(sub,key=lambda v:float(v[z+'_distance']))
    v=near('previous');w=near('panel')
    stats=dict(split=split,n=len(parts),events=len(specs),types=len(names),both_repeat=multiple,moving=sum(x['metadata']['is_camera_moving']for x in parts.values()),
        min_sec=min(times),median_sec=median(times),max_sec=max(times),near_old=v['id'],old_match=v['previous_nearest'],old_distance=v['previous_distance'],
        near_new=w['id'],new_match=w['panel_nearest'],new_distance=w['panel_distance'])
    brief.append(stats);print(stats)
table('composition.csv',brief)
flag=[r for r in rows if min(float(r['previous_distance']),float(r['panel_distance']))<=.3];print('Within 0.30',flag)
historical=read('historical.csv')
test=brief[1];dev=brief[0]
flags=[d['id']for d in flag if d['id'][0]=='F']
timing=[x['id']for x in load('timing.json')]
result=f"""# Which videos were new in E39?

We returned to [Google DeepMind's Perception Test](https://github.com/google-deepmind/perception_test) validation archive. The videos and action intervals carry the [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/). We selected action pairs, sampled and resized frames, changed playback order, assigned ID letters and wrote new questions. These are custom experiments.

Of 5,900 entries, 788 were used earlier, 362 additional entries were marked as cut and 2,763 others lacked an eligible pair. We chose 160 test recordings by seeded rank and 16 separate development recordings from the 1,987 eligible sources. The latter support only the choice of response format. Neither sample appears in the other, including the reassigned images. [Search and quotas](census.json) · [Earlier recordings](prior.csv) · [All candidates](eligible.csv) · [Chosen sources](sources.csv)

| Set | Recordings | Occurrences | Action types | Both types repeat | Camera moves | Median length |
|---|---:|---:|---:|---:|---:|---:|
"""
for x in brief:result+=f"| {x['split'].title()} | {x['n']} | {x['events']} | {x['types']} | {x['both_repeat']} | {x['moving']} | {x['median_sec']:.1f} s |\n"
result+=f"""
### Time and identity checks

Every sampled frame comes from a verified MP4. The 15 images include all selected interval midpoints and both playback endpoints. The table uses all selected action intervals even where the sample misses the edges. We used published frame indices, checked both endpoints against their microsecond times and decoded frame timestamps, and independently counted active frames. This checks the arithmetic and file alignment. The annotations are published labels, without new independent human review. [Intervals and IDs](events.csv) · [Source records](selected.json) · [Display indices](samples.json)

The reported and decoded lengths differ on {', '.join(timing)}. Each difference is one or two frames. Decoding every timestamp confirmed monotonicity and agreement with the source rate within half a frame. All 16 winners on each recording were unchanged using either length. The scored data use decoded length. [Full timing check](timing.json) · [Source audit](source_check.json)

### Overlap

The initial F112 candidate, video_10156, had a different ID and MP4 digest from E28 v23 (video_5752). Its five-frame screen gave a distance of zero. Comparing all 676 decoded frames pixel by pixel confirmed the duplicate. Before any generation we excluded it and used video_1684, the first unused recording in the same cell by the existing rank. F112 now denotes that replacement. The sample size and cell counts are unchanged. [Original candidate](screened_out.json) · [Pixel comparison](duplicate_check.json) · [Audit code](duplicate_check.py) · [Replacement](reserve.py)

We inspected three additional similar settings after the initial screen. [F068](sheets/F068.jpg) shows a heart and different props from [E38 O246](../Operators/sheets/O246.jpg). [F070](sheets/F070.jpg) shows a different order of shapes on paper and objects on the board. In [F088](sheets/F088.jpg) cards and a red cup are already arranged differently at the opening compared with [E38 O152](../Operators/sheets/O152.jpg). These are separate takes in similar surroundings. Report the sensitivity excluding them.

All 176 new IDs and original file digests are distinct. The exact-file check covered 1,365 available earlier MP4 digests. We screened five-frame visual fingerprints against 2,237 earlier entries and within the 176 videos in both directions. The closest prior match for a test recording is {test['near_old']} / {test['old_match']} ({test['old_distance']}). Its closest within-study comparison by this screen is the pair {test['near_new']} / {test['new_match']} ({test['new_distance']}). Lower values indicate more similar frames. Distances are a rough screen. The 0.18 review threshold flags {sum(min(float(d['previous_distance']),float(d['panel_distance']))<=.18 for d in flag)} entries. Removing test IDs at or below 0.30 ({', '.join(flags) or 'none'}) and the timing cases are separate sensitivity checks. Rooms and actors may recur. Foundation-model exposure is unknown. [Distances and nearest matches](overlap.csv) · [Fingerprints](fingerprints.json)

### Change in the mix of action pairs

The 160 recordings retain 80 conflicts and 80 agreements between each two measurements in both playbacks. For example a reader who always takes the latest finish for the later start can be right on half the comparisons with the wrong calculation. Eligible sources for the rarest three-way combination had dropped to six, so the eight cells have either 4 or 36 recordings, compared with 32 each in E38. The [protocol](protocol.md) specifies the mix and the equal-cell sensitivity.

Before the new inference we applied the new weights to the old E38 cells. With first-listed tie priority, the old independent and conditional answer scores for starts were 48.83% and 61.33%. Reweighting gives 50.08% and 62.73%. Their strict pass rates under these weights were 26.95% and 21.56%. This reuses E38 predictions. It creates no new performance evidence. [Weights applied to old results](historical.csv) · [Original cells](historical_cells.csv) · [Code](historical.py)
"""
Path('screen.md').write_bytes(result.encode())
