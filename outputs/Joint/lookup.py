import requests
for k in ('lmms-lab/TempCompass','lyx97/TempCompass','OpenGVLab/MVBench','lmms-lab/egoschema'):
 try:
    r=requests.get('https://huggingface.co/api/datasets/'+k,timeout=12)
    print(k,r.status_code,[x['rfilename']for x in r.json()['siblings']][:18])
 except Exception as e: print(str(e)[:150])
