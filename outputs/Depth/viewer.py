from score import *
def render():
    choices={k:names[k] for k in names if Path('runs',k+'.jsonl').exists() and any(x['tag']==k and x['complete']=='1' for x in read('completion'))}
    labs={x['id']:x for f in ['labels','stress_labels'] for x in data(f)}
    logs={r['key']:[r['base'],r['edit']] for r in data('logs')}
    logs.update({r['key']:[r['log']] for r in data('stress_logs')})
    prompts={r['id']:r['prompt'] for f in ['requests','stress_jobs'] for r in data(f)}
    predictions={tag:{r['id']:[r['choice'],r['prediction'],int(r['hit']),r['status'],r['stop'],r['long_pred'],int(r['retried'])] for r in items} for tag,items in group(read('all_trials'),'tag').items()}
    assert all(set(x)==set(prompts) for x in predictions.values())
    content=dict(labels=labs,logs=logs,models=choices,res=predictions,core=core,extras=extras,stress=['tie','near','union','live','blocks'],prompts=prompts)
    Path('Study.html').write_text(Path('template.html').read_text(encoding='utf-8-sig').replace('__DATA__',json.dumps(content,separators=(',',':')).replace('</','<\\/')),encoding='utf8')
if __name__=='__main__':render()
