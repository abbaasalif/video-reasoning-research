from score import *
payload=dict(rows=read('viewer.json'),names=names,group={t:'hosted' if t in tags[:6] else 'open' for t in tags},clips={})
for k,t in tracks.items():
    s=t['seed']['index'];w=160 if 'rotate' in k else 384
    ps=[t['forward'],t['reverse'],[z[s]for z in t['stitched']]]
    payload['clips'][k]=dict(**diagnostic(k),offset=t['offset'],fps=cases[k]['info']['fps'],paths=[[round(p[0]/w,4) for p in path]for path in ps],disputed=[[a,b]for a,b,d,*_ in t['segments'] if d])
payload['examples']=[
 ['astra','shell_game-0007','A useful correction','R07 · Neither single sweep reached the correct endpoint. The revised track chose Left after three disputed segments were replaced.'],
 ['neon','shell_game-0008','Tracking a sleeve','R08 · Look at F732 in the memory sheet. The top marker is on a sleeve. The path ends Right. The reference is Center.'],
 ['claude','shell_game-0009','False agreement','R09 · Forward, reverse and revised paths all say Right. The target ends Left. Agreement between trackers cannot prove identity.'],
 ['gpt','shell_game-0010','A harmful correction','R10 · Forward alone reached Right. Two disputed segments were replaced and the revised path ended Left.'],
 ['qwen4','shell_game_rotate-0046','A lost ARC track','S46 · Both motion sweeps end Right. ARC-SORT lost its initial ID before the end. Compare the model answers across conditions.']]
html=Path('template.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(payload).replace('<',r'\u003c'))
Path('Study.html').write_text(html,encoding='utf8')
