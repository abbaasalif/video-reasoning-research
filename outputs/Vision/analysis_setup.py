from pathlib import Path
def old(k):return Path('../Reader/'+k).read_text(encoding='utf8')
def save(k,s):Path(k).write_text(s,encoding='utf8')
s=old('score.py').replace("H('lora.safetensors')","H('visual.safetensors')").replace("meta['train']==sum(x['n']for x in lines('steps.jsonl'))==sum(r['split']=='train' for r in train)","meta['train']*meta['epochs']==sum(x['n']for x in lines('steps.jsonl'))==2*sum(r['split']=='train' for r in train)")
s=s[:s.index('    proxy=[]')]+'''    proxy=[]
    assert all(set(x)=={'frames','source','hash','split','task'} for x in train)
    for r in validation:
        f=r['frames']
        when={'near':f[2],'gap':(f[1]+f[2])/2,'direction':2*f[2]-f[1]}[r['task']]
        assert f[3+r['target']]==min(f[3:],key=lambda t:abs(t-when))
        for j,m in enumerate(models):assert r[m]==int(np.argmax(r['scores'+str(j)]))
    for kind in ['all','gap','near','direction']:
        v=[r for r in validation if r['task']==kind or kind=='all']
        a=np.array([r['target']==r['original'] for r in v]);b=np.array([r['target']==r['tuned'] for r in v])
        groups=np.array([r['source']for r in v]);u=np.unique(groups)
        delta=np.array([b[groups==g].sum()-a[groups==g].sum()for g in u])
        counts=np.array([(groups==g).sum()for g in u])
        draws=np.random.default_rng(537).integers(len(u),size=(20000,len(u)))
        low,high=np.percentile(100*delta[draws].sum(1)/counts[draws].sum(1),[2.5,97.5])
        proxy.append(dict(kind=kind,n=len(v),original=int(a.sum()),tuned=int(b.sum()),fixed=int((b&~a).sum()),lost=int((a&~b).sum()),lo=round(low,2),hi=round(high,2),alignment=round(np.mean([r['alignment']for r in v]),5)))
    save('proxy',proxy)
    print('verified',len(results),'matched inputs',proxy)
'''+s[s.index("if __name__=='__main__':"):]
s=s[:s.index("    slices={'published'")]+"""    slices={'published':list(keys)}
"""+s[s.index("    slices['paired events']"):]
s=s.replace("    save('comparisons',stats)","""    ablated=lines('components.jsonl')
    assert len(ablated)==len(keys)==128
    for row in ablated:
        z=results[row['id'],'adapter']
        for k in ['prompt','hashes','ntokens','visual']:assert z[k]==row[k]
        for feature in ['vision','projection']:
            z[feature]=row[feature]
            assert z[feature]=='ABC'[int(np.argmax(row[feature+'_logits']))]
    for m in ['vision','projection']:
        stats.append(compare(list(keys),('adapter','original'),('adapter',m),m+' only','published'))
    save('comparisons',stats)""")
s=s.replace("    for r in controls:results","    assert all(r['original_logits']==r['tuned_logits'] for r in controls)\n    for r in controls:results")
s=s.replace('answer=y,**outputs,wrong_all','answer=y,**outputs,vision_only=results[k,"adapter"].get("vision",""),projection_only=results[k,"adapter"].get("projection",""),wrong_all')
save('score.py',s)
s=old('audit.py').split("for k in ['train'")[0].replace("x['kind']","x['task']").replace("'ABC'.index(r[key])","r[key]").replace("'answer'","'target'").replace('same_letter','same_position')
save('audit.py',s)
save('verify.js',old('verify.js').replace('154','156').replace('462','468'))
save('viewer.py',old('viewer.py'))
s=old('viewer.tpl').replace('Paired video study','Visual encoder and projection').replace('Did Qwen use the same frames better after training?','Did training Qwen’s vision layers help?').replace("put('note',r.same_wrong", """if(s==='adapter'&&r.vision_only){for(let [field,title] of [['vision_only','Vision update only'],['projection_only','Projection update only']]){let div=document.createElement('p');div.textContent=title+' · '+r[field]+(r[field]===r.answer?' ✓':' ✗');id('res').append(div)}}
 put('note',r.same_wrong""")
save('viewer.tpl',s)
save('verify.js',Path('verify.js').read_text().replace("id('res').children.length,2","id('res').children.length,(a==='adapter'&&list[i].vision_only)?4:2"))
s=old('bundle.py').replace('work/reader','work/visual').replace('../Reader-study.zip','../Vision-study.zip').replace('Reader/','Vision/').replace("'local.py'","'assemble.py','layout.py','analysis_setup.py','init.py','local.py'")
save('bundle.py',s)
