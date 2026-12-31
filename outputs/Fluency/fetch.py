"""Download the 176 selected archive members from Google DeepMind. No whole-archive request."""
from panel import VURL,sha,load,work,table,N
from pathlib import Path
import requests,struct,bz2,zlib,time,concurrent.futures as cf
def take(item):
    code,r=item
    dest=work/'videos'/(code+'.mp4')
    pos,size,raw_size,mode,crc=r['member']
    def verify(b):
        return len(b)==raw_size and zlib.crc32(b)==crc and b'ftyp'in b[:32]
    if dest.is_file():
        b=dest.read_bytes();assert verify(b)
    else:
        for j in range(6):
            try:
                stop=pos+size+511
                with requests.get(VURL,headers={'Range':f'bytes={pos}-{stop}','Accept-Encoding':'identity'},stream=True,timeout=(20,120))as res:
                    assert res.status_code==206 and res.headers['Content-Range']==f'bytes {pos}-{stop}/75375143328',(res.status_code,res.headers.get('Content-Range'))
                    data=res.content
                assert len(data)==size+512 and data[:4]==b'PK\x03\x04'
                a,h=struct.unpack_from('<HH',data,26)
                assert data[30:30+a].decode()=='videos/'+r['source']+'.mp4'
                start=30+a+h
                assert start<512
                b=data[start:start+size]
                if mode==12:b=bz2.decompress(b)
                if mode==8:b=zlib.decompress(b,-15)
                assert verify(b)
                dest.write_bytes(b)
                break
            except Exception as exc:
                print('Retry',code,j+1,type(exc).__name__,flush=True)
                if j>=5:raise
                time.sleep(2**j)
    return dict(id=code,source=r['source'],bytes=len(b),crc32=crc,sha256=sha(b))
if __name__=='__main__':
    data=load('selected.json')
    assert len(data)==N and sum(r['bytes']for r in data.values())==load('census.json')['expected_bytes']<6000000000
    assert sha(Path('selected.json').read_bytes())==load('census.json')['hashes']['selected.json']
    (work/'videos').mkdir(exist_ok=True)
    rows=[]
    with cf.ThreadPoolExecutor(5)as pool:
        for r in pool.map(take,data.items()):
            rows.append(r)
            if len(rows)%8==0:print(len(rows),'of',N,'checked',flush=True)
    assert len({r['sha256']for r in rows})==N
    table('downloads.csv',rows)
