"""Native OpenAI function selection. One operation on the uploaded arrays, unmodified follow-up prompt."""
from agent_trial import *
def native(task):
    row,arm=task
    frames=inputs(row,'video')
    desc={'FUSE':'Use cv2.max over all frames and return one restored image.','GRID':'Tile all frames into a 2x2 image.','COMPONENTS':'Use cv2.max to restore the image then count separate red and blue objects via connected components. Returns red,blue counts.','SUM':'Count red and blue connected components in each frame then sum the counts.'}
    msg=prompt(row['kind'],'video').split('Reply')[0]+'Use available tools if helpful. For a final answer give just the eight letters or the red,blue number pair.'
    parts=[dict(type='input_image',image_url='data:image/png;base64,'+base64.b64encode(cv.imencode('.png',x)[1]).decode(),detail='high') for x in frames]
    body=dict(model='gpt-5.4-mini-2026-03-17',reasoning={'effort':'none'},max_output_tokens=128,input=[dict(role='user',content=parts+[dict(type='input_text',text=msg)])],tool_choice=arm,parallel_tool_calls=False,tools=[dict(type='function',name=k,description=v,parameters={'type':'object','properties':{},'required':[],'additionalProperties':False},strict=True) for k,v in desc.items()])
    if arm in ('text_equal','api_equal'):
        msg=prompt(row['kind'],'video').split('Reply')[0]+'You can answer directly or call one tool. '+ ' '.join(k+' - '+v for k,v in desc.items())+' To request a tool, call it or return its exact name alone. For a final answer give just the eight letters or the red,blue number pair.'
        parts.append(dict(type='input_text',text=msg))
        body['input'][0]['content']=parts
        body['tool_choice']='auto'
        if arm=='text_equal':
            for k in ['tool_choice','parallel_tool_calls','tools']:del body[k]
    reply=requests.post('https://api.openai.com/v1/responses',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},json=body,timeout=75)
    reply.raise_for_status()
    d=reply.json()
    act=next(i for i in d['output'] if i['type'] in ['message','function_call'])
    tool=act.get('name','direct')
    via='function' if tool!='direct' else 'direct'
    if arm in ('text_equal','api_equal') and tool=='direct' and norm(act['content'][0]['text']) in desc:
        tool=norm(act['content'][0]['text'])
        via='text'
    rec=dict(id=row['id'],arm=arm,model=d['model'],prompt=msg,tool=tool,usage=[d['usage']])
    if tool=='direct':rec['output']=act['content'][0]['text']
    else:
        im=[];result=''
        if tool=='FUSE':im=[fuse(frames)]
        if tool=='GRID':im=[grid(frames)]
        if tool=='COMPONENTS':result=count(fuse(frames))
        if tool=='SUM':result=','.join(map(str,np.sum([list(map(int,count(x).split(','))) for x in frames],axis=0)))
        follow=prompt(row['kind'],'grid' if tool=='GRID' else 'whole') if im else 'OpenCV returned red,blue counts '+result+'. '+prompt(row['kind'],'whole')[11:]
        rec['tool_result']=result or hashlib.sha256(im[0].tobytes()).hexdigest()
        rec['followup']=follow
        rec['output'],_,u=ask('gpt',follow,im)
        rec['usage'].append(u)
    rec['via']=via
    return rec
if __name__=='__main__':
    path=Path('functions.jsonl')
    done={(x['id'],x['arm']) for x in map(json.loads,path.read_text().splitlines())} if path.exists() else set()
    todo=[(r,a) for r in items() for a in ['auto','required','text_equal','api_equal'] if (r['id'],a) not in done]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for d in pool.map(native,todo):
            with path.open('a') as f:f.write(json.dumps(d)+'\n')
            print(d['id'],d['arm'],d['tool'],d['output'][:25],flush=True)
