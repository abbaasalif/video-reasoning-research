"""Build an offline viewer with zero network requests."""
from score import *
def render():
    data=dict(rows=load('viewer.json'),models=models,families=family_names,methods=arms,labels=dict(zip(arms,['Question only','Direct','Adaptive','Uniform 36','Python','Tools','Memory','Evolved'])),clips={k:{**r,'n':case[k]['n'],'fps':case[k]['fps']}for k,r in labels.items()},tools=catalog)
    Path('data.js').write_text('const data='+json.dumps(data).replace('<',r'\u003c')+';',encoding='utf8')
    Path('Study.html').write_text(Path('template.html').read_text(encoding='utf-8-sig'),encoding='utf8')
if __name__=='__main__':render()
