from hosted import *
guide=' Keep it under 8 lines. Think of black as the neutral element of an associative OpenCV pixel operation. Avoid inferring any split coordinates.'
if __name__=='__main__':
    for msg in [coding,coding+guide]:
        answer,model,usage=ask('gpt',msg,[])
        with open('programs.jsonl','a') as f:f.write(json.dumps(dict(model=model,prompt=msg,output=answer,usage=usage))+'\n')
        print(answer)
