from trial import *
import requests, concurrent.futures as cf
root="https://huggingface.co/datasets/nyu-visionx/vstat/resolve/"
meta=Path('../../work/vstat')
if not Path('questions.json').exists():
    d=json.loads((meta/'vstat_qa_clean.json').read_text('utf8'))['data']
    agents=[r['video_path'] for r in json.loads((meta/'agentic_test_qa_list.json').read_text('utf8'))]
    rows=[dict(x,id=k+'-'+x['video_id'][:4],agent=x['video_path'] in agents) for k in ['dice','shell_game_rotate','tilt_v2','shell_game'] for x in d[k]]
    Path('questions.json').write_text(json.dumps(rows,indent=2))
rows=json.loads(Path('questions.json').read_text())
def fetch(x):
    f=Path('videos',x['id']+'.mp4')
    if f.exists():return
    for i in range(4):
        try:
            r=requests.get(root+'main/'+x['video_path'],timeout=70)
            if r.ok and b'ftyp' in r.content[:30]:f.write_bytes(r.content);return
        except requests.RequestException:pass
        time.sleep(2**i)
    print('Missing',x['id'],flush=True)
with cf.ThreadPoolExecutor(6) as pool:
    list(pool.map(fetch,sorted(rows,key=lambda x:x['video_id'])))
print(len(list(Path('videos').glob('*.mp4'))))
