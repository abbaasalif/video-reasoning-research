"""Loopback visual workbench. No inference endpoint or API keys required."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from vision import *
from trial import records
import argparse,webbrowser,sys,os
ASSETS=ROOT.parent/'VSTAT'/'videos'
DEMOS=['shell_game_rotate-0047','shell_game-0001','dice-0001','tilt_v2-0007']
def app(videos,store,port):
    paths={p.stem:p for p in videos if p.is_file()}
    check(paths and all(re.fullmatch(r'[a-zA-Z0-9_. -]+',n) for n in paths),'Choose a local file with a simple name')
    films={};workspaces={};mutex=threading.RLock()
    def getfilm(k):
        with mutex:
            if k not in films:films[k]=Film(paths[k])
            return films[k]
    def work(k,s):
        with mutex:
            if (k,s) not in workspaces:workspaces[k,s]=Workspace(getfilm(k),store,s)
            return workspaces[k,s]
    def release():
        for w in workspaces.values():w.close()
        for f in films.values():f.close()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,b,mime='application/json',status=200):
            self.send_response(status)
            self.send_header('Content-Type',mime)
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header('Content-Length',str(len(b)))
            self.end_headers();self.wfile.write(b)
        def json(self,v,status=200):self.send(compact(v).encode(),'application/json',status)
        def serve(self,post):
            host='127.0.0.1:'+str(self.server.server_port)
            if self.headers.get('Host')!=host or self.headers.get('Origin','http://'+host)!='http://'+host or self.headers.get('Sec-Fetch-Site')=='cross-site':
                return self.json({'error':'Local requests only'},403)
            u=urlsplit(self.path);q={k:v[0] for k,v in parse_qs(u.query).items()}
            if not post:
                if u.path in ('/','/ui.js','/ui.css'):
                    name,mime={'/':('index.html','text/html'),'/ui.js':('ui.js','text/javascript'),'/ui.css':('ui.css','text/css')}[u.path]
                    return self.send((ROOT/name).read_bytes(),mime+';charset=utf-8')
                if u.path=='/clips':return self.json(list(paths))
            k=q.get('clip');s=q.get('session','desk')
            if k not in paths:return self.json({'error':'Select a clip'},404)
            film=getfilm(k);folder=store/film.hash
            sessions=['desk']+[p.name for p in sorted(folder.glob('*')) if p.is_dir() and (p/'case.json').exists()]
            check(s in sessions,'Unknown session')
            if not post and u.path=='/frame':
                im=film.at(int(q['f']))
                return self.send(jpeg(fit(im,1080,690)),'image/jpeg')
            w=work(k,s)
            with w.lock:
                if post:
                    check(s=='desk','Agent runs are preserved read-only')
                    check(u.path=='/act' and self.headers.get('Content-Type')=='application/json','Expected JSON action')
                    size=integer(int(self.headers.get('Content-Length',0)),1,16000)
                    payload=json.loads(self.rfile.read(size))
                    out,_=w.act(payload);return self.json(out)
                if u.path=='/state':
                    return self.json(dict(info=film.info,cards=w.all(),calls=w.audit(),sessions=sessions,steps=records(w.dir/'agent.jsonl')))
                if u.path=='/crop':
                    r=w.rev(int(q['rev']))
                    return self.send(jpeg(fit(film.patch(r['frame'],r['box']),180,130)),'image/jpeg')
                if u.path=='/image':return self.send(w.image(int(q['id'])),'image/jpeg')
                if u.path=='/history':return self.json(w.history(int(q['card'])))
                return self.json({'error':'Unknown route'},404)
        def handle_action(self,post):
            try:self.serve(post)
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
            except (KeyError,ValueError,TypeError,IndexError,cv.error,AttributeError,OverflowError) as e:self.json(dict(error=str(e)[:240]),400)
        def do_GET(self):self.handle_action(False)
        def do_POST(self):self.handle_action(True)
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.release_resources=release
    return server
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('videos',nargs='*',type=Path)
    a.add_argument('--port',type=int,default=8766);a.add_argument('--open',action='store_true')
    args=a.parse_args()
    server=app(args.videos or [ASSETS/(k+'.mp4') for k in DEMOS],ROOT/'sessions',args.port)
    url='http://127.0.0.1:%s/'%server.server_port
    print(url,flush=True)
    if args.open:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();server.release_resources()

