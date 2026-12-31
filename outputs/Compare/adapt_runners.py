from pathlib import Path
src=Path('../Shell')
def get(name):return (src/name).read_text(encoding='utf-8-sig')
def put(name,s):Path(name).write_text(s,encoding='utf8')
def indent(s):return ''.join('    '+x if x.strip() else x for x in s.splitlines(True))
s=get('open_vl.py')
s=s[:s.index('    done=')]+'''    from policy import rounds
    for jobs in rounds(path):
        if not jobs:continue
'''+indent(s[s.index('    bs=int'):s.index("    print('Finished'")])+s[s.index("    print('Finished'"):]
put('open_vl.py',s)
s=get('gguf.py')
s=s[:s.index('        alljobs')]+'''        from policy import rounds
        tag='qwen4';path=Path('runs/qwen4.jsonl')
        for jobs in rounds(path):
            order=[(tag,path,r) for r in jobs]
'''+indent(s[s.index('        failed='):s.index('    finally:')])+s[s.index('    finally:'):]
put('gguf.py',s)
s=get('boot.py').replace('shell-input.zip','compare-input.zip').replace('proc=subprocess.Popen',"""Path('runs').mkdir(exist_ok=True)
proc=subprocess.Popen""").replace("        gpu=subprocess", """        for f in Path('decisions').glob('*.json'):z.write(f)
        gpu=subprocess""")
put('boot.py',s)
s=get('pro.py').replace("run('run8.py')","run('run8.py','qwen3','smol','qwen25','qwen35','muse')")
put('pro.py',s)
s=get('run8.py').replace('from open_vl import models','from open_vl import models')
put('run8.py',s)
