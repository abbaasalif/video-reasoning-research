from pathlib import Path
def get(k):return Path(k+'.md').read_text(encoding='utf-8-sig')
def put(k,s):Path(k+'.md').write_text(s,encoding='utf8')
put('main',get('main').replace('See below | See below','3/14 | 2/14'))
put('method',get('method').replace('The supervised signal','The training signal').replace('two sheets of eight frames','two sheets of eight frames totaling 520 visual tokens'))
put('Findings','\n\n'.join(get(k).strip() for k in ['main','validation','conclusion','method'])+'\n')
put('README',get('README').replace('next eight','next nine').replace('python sensitivity.py\npython viewer.py','python sensitivity.py\npython uncertainty.py\npython viewer.py'))
p=Path('bundle.py')
p.write_text(p.read_text(encoding='utf-8-sig').replace("'validation.md']","'validation.md','method.md','finalize.py']"),encoding='utf8')
