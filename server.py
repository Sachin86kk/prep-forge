"""PrepForge hosted web server; execution delegated to an explicitly configured Judge0 sandbox."""
import base64, http.server, json, os, pathlib, threading, urllib.request, urllib.parse, urllib.error, time, re
ROOT=pathlib.Path(__file__).resolve().parent
HTML=(ROOT/'index.html').read_text()
DEC=json.JSONDecoder()
PROBLEMS={p['id']:p for p in DEC.raw_decode(HTML.split('const PROBLEMS = ',1)[1])[0]}
BASE=os.getenv('JUDGE0_URL','').rstrip('/')
TOKEN=os.getenv('JUDGE0_TOKEN','')
RAPID_HOST='judge0-ce.p.rapidapi.com'
RAPID_KEY=os.getenv('RAPIDAPI_KEY','')
ACCESS=os.getenv('RUNNER_ACCESS_CODE','')
ALLOW_PERSONAL=os.getenv('ALLOW_PERSONAL_COMPILER_KEY','true').lower()=='true'
LANGS={'java':62,'cpp':54,'python':71}
LOCK=threading.BoundedSemaphore(1)
def decode(value):
    return base64.b64decode(value or '').decode('utf-8','replace')
class CompilerError(Exception):
    pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None
OPENER=urllib.request.build_opener(NoRedirect())
def judge_request(base,path,headers,payload=None):
    req=urllib.request.Request(base+path,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
    try:
        with OPENER.open(req,timeout=20) as res:
            return json.loads(res.read(512000))
    except urllib.error.HTTPError as e:
        if e.code in (401,403):raise CompilerError('Compiler API rejected the credentials or subscription. Check your Judge0 CE API access.') from None
        if e.code==429:raise CompilerError('Compiler API quota or rate limit reached. Check your plan before retrying.') from None
        if e.code==422:raise CompilerError('Compiler rejected the language or execution settings.') from None
        raise CompilerError('Compiler service returned HTTP '+str(e.code)) from None
def execute(language,code,tests,personal_key=''):
    rapid=personal_key or RAPID_KEY
    base='https://'+RAPID_HOST if rapid else BASE
    headers={'Content-Type':'application/json','Accept':'application/json'}
    if rapid:headers.update({'X-RapidAPI-Key':rapid,'X-RapidAPI-Host':RAPID_HOST})
    elif TOKEN:headers['X-Auth-Token']=TOKEN
    results=[]
    deadline=time.monotonic()+80
    for t in tests:
        enc=lambda s:base64.b64encode(s.encode()).decode()
        payload={'language_id':LANGS[language],'source_code':enc(code),'stdin':enc(t['input']+'\n'),'cpu_time_limit':3,'wall_time_limit':8,'memory_limit':256000,'enable_network':False}
        if time.monotonic()>=deadline:raise CompilerError('Compiler time limit reached.')
        data=judge_request(base,'/submissions?base64_encoded=true&wait=false',headers,payload)
        token=data.get('token','')
        if not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',token):raise CompilerError('Compiler did not return a valid submission token.')
        case_deadline=min(deadline,time.monotonic()+25)
        while True:
            if time.monotonic()>=case_deadline:raise CompilerError('Compiler queue timed out. Try a single test case.')
            time.sleep(1.5)
            data=judge_request(base,'/submissions/'+token+'?base64_encoded=true&fields=status,stdout,stderr,compile_output,message,time,memory',headers)
            status=data.get('status',{}).get('id')
            if status not in (1,2):break
        if not isinstance(status,int):raise CompilerError('Compiler returned an incomplete execution result.')
        out=decode(data.get('stdout'))[:16000]
        if status==6:return {'compileError':decode(data.get('compile_output'))[:16000] or 'Compilation failed.'}
        err=None if status==3 else (decode(data.get('stderr'))[:16000] or data.get('status',{}).get('description','Execution failed'))
        expected=t['output']
        results.append({'output':out,'error':err,'expected':expected,'passed':err is None and (expected is None or out.split()==expected.split()),'time':data.get('time'),'memory':data.get('memory')})
    return {'results':results}
class Handler(http.server.BaseHTTPRequestHandler):
    def send(self,status,obj):
        raw=json.dumps(obj).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        p=urllib.parse.urlsplit(self.path).path
        if p=='/health':return self.send(200,{'ok':True})
        if p=='/api/health':return self.send(200,{'ready':bool((BASE or RAPID_KEY) and ACCESS),'personalKeyAllowed':ALLOW_PERSONAL,'mode':'shared' if (BASE or RAPID_KEY) and ACCESS else 'personal' if ALLOW_PERSONAL else 'unconfigured'})
        if p in ('/catalog.js','/v2.js','/v2.css','/v3.js','/v3.css','/python-worker.js','/guides.js','/v4.js','/design-hld.js','/design-lld.js','/design-concepts.js','/design.js','/design.css','/lld-solutions-a.js','/lld-solutions-b.js','/hld-deep-a.js','/hld-deep-b.js','/design-plus.js'):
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
        import hmac
        personal=self.headers.get('X-Runner-Key','')
        if personal:
            if not ALLOW_PERSONAL:return self.send(403,{'error':'Personal compiler keys disabled.'})
            if not re.fullmatch(r'[A-Za-z0-9._-]{16,256}',personal):return self.send(400,{'error':'Invalid API key format.'})
        else:
            if not (BASE or RAPID_KEY):return self.send(503,{'error':'Connect a personal Judge0 CE API key or configure the shared compiler.'})
            if not ACCESS or not hmac.compare_digest(self.headers.get('X-Runner-Access',''),ACCESS):return self.send(403,{'error':'Compiler access code required.'})
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 1<=n<=160000:return self.send(413,{'error':'Request too large'})
            d=json.loads(self.rfile.read(n));language=d.get('language');code=d.get('code');stdin=d.get('input','');pid=d.get('problemId')
            if language not in LANGS or not isinstance(code,str) or len(code.encode())>100000 or not isinstance(stdin,str) or len(stdin.encode())>20000:raise ValueError()
            if pid is not None and (type(pid) is not int or pid not in PROBLEMS):raise ValueError()
        except (ValueError,TypeError,AttributeError):return self.send(400,{'error':'Invalid request'})
        if not LOCK.acquire(False):return self.send(429,{'error':'Compiler busy'})
        try:self.send(200,execute(language,code,PROBLEMS[pid]['tests'] if pid is not None else [{'input':stdin,'output':None}],personal))
        except CompilerError as e:self.send(502,{'error':str(e)})
        except (OSError,ValueError,KeyError,TypeError):self.send(502,{'error':'Remote compiler unavailable or misconfigured'})
        finally:LOCK.release()
if __name__=='__main__':
    http.server.ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler).serve_forever()
