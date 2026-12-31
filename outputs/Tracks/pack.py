from tracker import *
Path('learn.json').write_bytes(Path('../Joint/learn.json').read_bytes())
with zipfile.ZipFile(learn)as old,zipfile.ZipFile(base/'learn.zip','w')as z:
    for n in old.namelist():z.writestr(n,old.read(n))
    z.write('paths.npz')
print('Ready',len(old.namelist()))
