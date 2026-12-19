"""PrepForge hosted web server; execution delegated to an explicitly configured Judge0 sandbox."""
import base64, http.server, json, os, pathlib, threading, urllib.request, urllib.parse, urllib.error
ROOT=pathlib.Path(__file__).resolve().parent
HTML=(ROOT/'index.html').read_text()
DEC=json.JSONDecoder()
PROBLEMS={p['id']:p for p in DEC.raw_decode(HTML.split('const PROBLEMS = ',1)[1])[0]}
BASE=os.getenv('JUDGE0_URL','').rstrip('/')
TOKEN=os.getenv('JUDGE0_TOKEN','')
LANGS={'java':62,'cpp':54,'python':71}
LOCK=threading.BoundedSemaphore(1)
def decode(value):
    return base64.b64decode(value or '').decode('utf-8','replace')
def execute(language,code,tests):
    results=[]
    for t in tests:
        enc=lambda s:base64.b64encode(s.encode()).decode()
        payload={'language_id':LANGS[language],'source_code':enc(code),'stdin':enc(t['input']+'\n'),'cpu_time_limit':3,'wall_time_limit':8,'memory_limit':256000,'enable_network':False}
        headers={'Content-Type':'application/json','Accept':'application/json'}
        if TOKEN:headers['X-Auth-Token']=TOKEN
        req=urllib.request.Request(BASE+'/submissions?base64_encoded=true&wait=true',data=json.dumps(payload).encode(),headers=headers)
        with urllib.request.urlopen(req,timeout=25) as res:
            data=json.load(res)
        status=data.get('status',{}).get('id');out=decode(data.get('stdout'))[:16000]
        if status==6:return {'compileError':decode(data.get('compile_output'))[:16000]}
        err=None if status==3 else (decode(data.get('stderr'))[:16000] or data.get('status',{}).get('description','Execution failed'))
        expected=t['output']
        results.append({'output':out,'error':err,'expected':expected,'passed':err is None and (expected is None or out.split()==expected.split())})
    return {'results':results}
class Handler(http.server.BaseHTTPRequestHandler):
    def send(self,status,obj):
        raw=json.dumps(obj).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        p=urllib.parse.urlsplit(self.path).path
        if p=='/health':return self.send(200,{'ok':True})
        if p=='/api/health':return self.send(200,{'ready':bool(BASE and os.getenv('RUNNER_ACCESS_CODE')),'mode':'remote' if BASE else 'unconfigured'})
        if p in ('/catalog.js','/v2.js','/v2.css','/v3.js','/v3.css','/python-worker.js','/guides.js','/v4.js'):
            raw=(ROOT/p[1:]).read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','text/css; charset=utf-8' if p.endswith('.css') else 'application/javascript; charset=utf-8')
            self.send_header('Content-Length',str(len(raw)))
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cache-Control','no-cache')
            self.end_headers()
            self.wfile.write(raw)
            return
        if p not in ('/','/index.html'):return self.send(404,{'error':'Not found'})
        raw=HTML.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(raw)));self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(raw)
    def do_POST(self):
        if self.path!='/api/run':return self.send(404,{'error':'Not found'})
        if not BASE:return self.send(503,{'error':'Hosted compiler is not configured.'})
        # Remote execution is opt-in and requires a private access code; never execute user source in this service.
        import hmac
        access=os.getenv('RUNNER_ACCESS_CODE','')
        if not access or not hmac.compare_digest(self.headers.get('X-Runner-Access',''),access):return self.send(403,{'error':'Compiler access code required.'})
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 1<=n<=160000:return self.send(413,{'error':'Request too large'})
            d=json.loads(self.rfile.read(n));language=d.get('language');code=d.get('code');stdin=d.get('input','');pid=d.get('problemId')
            if language not in LANGS or not isinstance(code,str) or len(code.encode())>100000 or not isinstance(stdin,str) or len(stdin.encode())>20000:raise ValueError()
            if pid is not None and (type(pid) is not int or pid not in PROBLEMS):raise ValueError()
        except (ValueError,TypeError,AttributeError):return self.send(400,{'error':'Invalid request'})
        if not LOCK.acquire(False):return self.send(429,{'error':'Compiler busy'})
        try:self.send(200,execute(language,code,PROBLEMS[pid]['tests'] if pid is not None else [{'input':stdin,'output':None}]))
        except (OSError,ValueError,KeyError):self.send(502,{'error':'Remote compiler unavailable or misconfigured'})
        finally:LOCK.release()
if __name__=='__main__':
    http.server.ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler).serve_forever()
