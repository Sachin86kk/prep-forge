"""Offline HTTP integration checks; never contacts a real compiler or uses a real API key."""
import json, os, threading, http.client, unittest, secrets
os.environ["COMPILER_COOKIE_SECRET"]=secrets.token_urlsafe(48)
os.environ["APP_ORIGIN"]="https://example.test"
os.environ["ALLOW_PERSONAL_COMPILER_KEY"]="true"
os.environ.pop("RAPIDAPI_KEY",None)
os.environ.pop("JUDGE0_URL",None)
os.environ.pop("RUNNER_ACCESS_CODE",None)
import server
from unittest.mock import patch
class CompilerTest(unittest.TestCase):
    def setUp(self):
        self.http=server.http.server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
        self.thread=threading.Thread(target=self.http.serve_forever,daemon=True)
        self.thread.start()
    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join(2)
    def req(self,method,path,body=None,cookie=None,origin="https://example.test"):
        conn=http.client.HTTPConnection("127.0.0.1",self.http.server_port,timeout=5)
        headers={"Origin":origin,"X-PrepForge-Request":"1","Content-Type":"application/json"}
        if cookie:headers["Cookie"]=cookie
        try:
            conn.request(method,path,json.dumps(body).encode() if body is not None else None,headers=headers)
            res=conn.getresponse()
            return res.status,json.loads(res.read()),res.getheader("Set-Cookie")
        finally:conn.close()
    def test_remember_run_submit_disconnect(self):
        key="test_key_not_a_real_credential"
        status,body,cookie=self.req("POST","/api/compiler/connect",{"key":key})
        self.assertEqual(status,200)
        self.assertTrue(body["personalConnected"])
        self.assertNotIn(key,cookie)
        self.assertNotIn(key,json.dumps(body))
        for attribute in ("HttpOnly","Secure","SameSite=Strict","Path=/api","Max-Age=2592000"):
            self.assertIn(attribute,cookie)
        cookie=cookie.split(";",1)[0]
        self.assertTrue(self.req("GET","/api/health",cookie=cookie)[1]["personalConnected"])
        calls=[]
        def fake_execute(lang,code,tests,personal):
            calls.append((lang,tests,personal))
            return {"results":[{"output":t["output"] or "42","passed":True} for t in tests]}
        pid=next(iter(server.PROBLEMS))
        with patch.object(server,"execute",fake_execute):
            run={"language":"java","code":"class Main {}","problemId":None,"input":"21"}
            self.assertEqual(self.req("POST","/api/run",run,cookie)[0],200)
            run["problemId"]=pid
            self.assertEqual(self.req("POST","/api/run",run,cookie)[0],200)
            self.assertEqual(self.req("POST","/api/run",run,cookie,origin="https://evil.test")[0],403)
        self.assertEqual(len(calls),2)
        self.assertEqual(calls[0][2],key)
        self.assertEqual(calls[1][1],server.PROBLEMS[pid]["tests"])
        status,body,cleared=self.req("POST","/api/compiler/disconnect",{},cookie)
        self.assertEqual(status,200)
        self.assertIn("Max-Age=0",cleared)
        self.assertFalse(self.req("GET","/api/health")[1]["personalConnected"])
        self.assertEqual(self.req("POST","/api/run",run)[0],503)
    def test_invalid_tampered_cross_origin_and_expired(self):
        self.assertEqual(self.req("POST","/api/compiler/connect",{"key":"bad"})[0],400)
        self.assertEqual(self.req("POST","/api/compiler/connect",{"key":"test_key_not_real_12345"},origin="https://evil.test")[0],403)
        self.assertEqual(self.req("POST","/api/compiler/disconnect",{},origin="https://evil.test")[0],403)
        self.assertFalse(self.req("GET","/api/health",cookie=server.COOKIE_NAME+"=tampered")[1]["personalConnected"])
        import time
        expired=server.COOKIE_CIPHER.encrypt_at_time(b"test_key_not_real_12345",int(time.time())-server.COOKIE_TTL-100)
        self.assertFalse(self.req("GET","/api/health",cookie=server.COOKIE_NAME+"="+expired.decode())[1]["personalConnected"])
if __name__=="__main__":unittest.main(verbosity=2)
