from pathlib import Path
p=Path('reader.py')
s=p.read_text()
s=s[:s.index("if Path('requests.json').exists():")]+"""if Path('requests.json').exists():
    rows=load('requests.json')
    main=[r for r in rows if r['arm']=='adapter' and r['id'][-1] in 'xy']
    assert len(main)==128
    others=[r for r in rows if r not in main]
    paired(main+others,'predictions.jsonl')
    paired(load('controls.json'),'timelines.jsonl')
    paired(load('rotations.json'),'rotations.jsonl')
    pack('test.zip',['predictions.jsonl','timelines.jsonl','rotations.jsonl'])
    # Same batching as the first 128 rows, changing just one of the learned maps.
    with torch.no_grad(),open('components.jsonl','w')as f:
        for j in range(0,len(main),4):
            group=main[j:j+4];b=process(group)
            partial=[dict(r,ntokens=int(b.attention_mask[i].sum()),visual=int((b.input_ids[i]==model.config.image_token_id).sum())) for i,r in enumerate(group)]
            for component,tag in [('vision','.blocks.'),('projection','.merger.')]:
                swap({k:learned[k] if tag in k else original[k]for k in params})
                x=scores(b);assert x.isfinite().all()
                for r,l in zip(partial,x.tolist()):
                    r[component+'_logits']=l;r[component]='ABC'[l.index(max(l))]
            for r in partial:print(json.dumps(r),file=f)
            if j%32==0:print('components',j)
    # Negative control: a fixed one-to-one reassignment to an unrelated recording.
    byclip={r['id'][:3]:r['hashes']for r in main}
    mismatched=[]
    for r in main:
        foil='v%02d'%((int(r['id'][1:3])+31)%64)
        mismatched.append(dict(r,hashes=byclip[foil],foil=foil))
    paired(mismatched,'other_video.jsonl')
    pack('test.zip',['predictions.jsonl','timelines.jsonl','rotations.jsonl','components.jsonl','other_video.jsonl'])
print('FINISHED evaluation',time.time()-start)
"""
p.write_text(s)
p=Path('transfer.py')
p.write_text(p.read_text().replace("'rotations.jsonl']","'rotations.jsonl','components.jsonl','other_video.jsonl']"))
p=Path('score.py')
s=p.read_text().replace("    save('comparisons',stats)","""    wrong=lines('other_video.jsonl');assert len(wrong)==128
    for row in wrong:
        k=row['id'];assert row['foil']!=k[:-1] and row['hashes']==routes[row['foil']]['adapter']['hashes']
        assert row['prompt']==results[k,'adapter']['prompt'] and row['visual']==results[k,'adapter']['visual']
        results[k,'foil']=row
    for m in models:stats.append(compare(list(keys),('foil',m),('adapter',m),m+' unrelated to correct video','published'))
    save('comparisons',stats)""")
p.write_text(s)
with open('design.md','a',encoding='utf8')as fp:fp.write("""

## Diagnostic comparisons fixed before video evaluation

On the latest harness inputs, restore each learned layer separately to its original state. Also replace each video with the one 31 positions later in the seeded list, wrapping at 64, leaving the questions and choices unchanged. Score against the original answer key to measure sensitivity to replacing the visual evidence. The mismatched inputs are a control for guessing and language cues. Differences can include misleading evidence in the replacement video. These extra runs do not influence training or the primary comparison.
""")
