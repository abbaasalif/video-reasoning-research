"""Range access to CC BY 4.0 Perception Test, using only preselected members."""
from source_check import *
import io,struct,zlib,hashlib,time,concurrent.futures as cf,sys
def request(url,byte_range):
    for j in range(5):
        try:
            with requests.get(url,headers={'Range':'bytes='+byte_range,'Accept-Encoding':'identity'},stream=True,timeout=110)as r:
                if r.status_code!=206:raise ValueError((r.status_code,byte_range))
                head=r.headers['Content-Range'].split(' ')[-1]
                start,rest=head.split('-');end,n=rest.split('/')
                b=r.content
                assert len(b)==int(end)-int(start)+1
                if not byte_range.startswith('-'):assert int(start)==int(byte_range.split('-')[0])
                return b,int(n)
        except Exception:
            if j==4:raise
            time.sleep(2**j)
def directory(url):
    tail,n=request(url,'-256')
    i=tail.rfind(b'PK\x05\x06')
    assert i>=0
    count,size,offset=struct.unpack_from('<HII',tail,i+10)
    if offset==4294967295:
        assert tail[i-20:i-16]==b'PK\x06\x07'
        z=tail.rfind(b'PK\x06\x06')
        count,size,offset=struct.unpack_from('<QQQ',tail,z+32)
    cd,_=request(url,str(offset)+'-'+str(offset+size-1))
    items={};i=0
    for _ in range(count):
        assert cd[i:i+4]==b'PK\x01\x02'
        info=struct.unpack_from('<4s6H3I5H2I',cd,i)
        ln,le,lc=info[10:13];name=cd[i+46:i+46+ln].decode()
        pos=info[-1];cs,us=info[8:10]
        if pos==4294967295:
            extra=cd[i+46+ln:i+46+ln+le]
            while extra:
                k,l=struct.unpack_from('<HH',extra)
                if k==1:
                    pos=struct.unpack_from('<Q',extra,4+8*((us==4294967295)+(cs==4294967295)))[0];break
                extra=extra[4+l:]
        items[name]=[pos,cs,us,info[4],info[7]]
        i+=46+ln+le+lc
    return items
def grab(rec):
    key,(pos,size,us,mode,crc)=rec
    p=Path('videos',key+'.mp4')
    if p.exists()and zlib.crc32(p.read_bytes())==crc:return
    x,_=request(video,f'{pos}-{pos+size+1023}')
    assert x[:4]==b'PK\x03\x04'
    start=30+sum(struct.unpack_from('<HH',x,26))
    payload=x[start:start+size]
    if mode==12:payload=__import__('bz2').decompress(payload)
    if mode==8:payload=zlib.decompress(payload,-15)
    assert len(payload)==us and zlib.crc32(payload)==crc and b'ftyp'in payload[:32]
    p.write_bytes(payload);print(key,len(payload),flush=True)
if __name__=='__main__':
    if '--annotations'in sys.argv:
        p=work/'valid_annotations.zip'
        if not p.exists():
            r=requests.get(base+'zip_data/valid_annotations.zip',timeout=200);r.raise_for_status();p.write_bytes(r.content)
        print(zipfile.ZipFile(p).namelist()[:12]);sys.exit()
    path=work/'directory.json'
    if not path.exists():path.write_text(json.dumps(directory(video)))
    index=json.loads(path.read_text());print(len(index),list(index)[:3])
    cases=json.loads(Path('labels.json').read_text())
    files={k:next(z for f,z in index.items()if Path(f).stem==l['source'] and f.endswith('.mp4'))for k,l in cases.items()}
    print('bytes',sum(r[1] for r in files.values()))
    Path('videos').mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(5)as e:list(e.map(grab,files.items()))


