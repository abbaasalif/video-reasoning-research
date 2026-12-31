from pathlib import Path
import os,re,hashlib,sys,json,time,datetime,random
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def append(p,row):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='ascii') as f:f.write(json.dumps(row)+'\n')
def records(p):return [json.loads(x) for x in p.read_text('utf8').splitlines() if x] if p.is_file() else []


