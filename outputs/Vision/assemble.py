from pathlib import Path
old=Path('../Reader/reader.py').read_text()
new=old[:old.index('class LowRank')].replace('rank-8 query/value LoRA','visual feature fine-tuning')+Path('fitpart.txt').read_text()+'\n'+old[old.index('abc=['):old.index('metadata=dict(model')]+old[old.index("if Path('requests.json').exists():"):]
Path('reader.py').write_text(new)
p=Path('transfer.py');x=p.read_text().replace("if sys.argv[1] in ['train','testin']:upload()", """if sys.argv[1]=='weights':
    h=json.loads(Path('hardware.json').read_bytes())['weights']
    data=b''
    for i in range(12):
        k='weight%d.bin'%i
        c.download('/content/'+k,str(base/k));data+=(base/k).read_bytes()
        if hashlib.sha256(data).hexdigest()==h:break
    assert hashlib.sha256(data).hexdigest()==h
    Path('visual.safetensors').write_bytes(data);print('verified',len(data))
elif sys.argv[1] in ['train','testin']:upload()""")
p.write_text(x)
