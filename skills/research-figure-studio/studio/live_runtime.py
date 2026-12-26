"""Loopback only. No path is a file service. The session secret never enters exported files."""
import argparse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import secrets
import sys

# Redirected Windows stdout can use a legacy codepage even for Unicode project names.
if __name__=="__main__" and sys.platform=="win32" and hasattr(sys.stdout,"reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
import json
import time
import threading
import webbrowser
import zlib
import base64
from codex_bridge import CodexBridge,ClaudeBridge,RequestError

class LocalStudio(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=False
    def __init__(self,documents,port=0,bridge=None):
        super().__init__(("127.0.0.1",port),StudioHandler)
        self.address="127.0.0.1:"+str(self.server_port)
        self.origin="http://"+self.address
        self.secret=secrets.token_hex(24)
        self.base="/"+self.secret+"/"
        self.views=documents
        self.bridge=bridge or CodexBridge()
        self.claude=ClaudeBridge()
        self.last_seen=time.monotonic()
        self.closed=False
        self.inflight=threading.BoundedSemaphore(12)
    def process_request(self,request,client):
        if not self.inflight.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:super().process_request(request,client)
        except BaseException:
            self.inflight.release()
            raise
    def process_request_thread(self, request, client):
        try:super().process_request_thread(request,client)
        finally:self.inflight.release()
    def handle_error(self,request,client_address):
        # Do not log manuscript content, user prompts or the private URL.
        pass

class StudioHandler(BaseHTTPRequestHandler):
    server_version="ResearchFigure"
    sys_version=""
    def setup(self):
        super().setup()
        self.connection.settimeout(12)

    def log_message(self,*unused):
        pass

    def reply(self,code,content,html=False):
        body=content if html else json.dumps(content,ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type",("text/html" if html else "application/json")+"; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data: blob:; font-src data: blob:; connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; frame-ancestors 'none'")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Cache-Control","no-store")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.send_header("Permissions-Policy","microphone=(), camera=(), geolocation=()")
        self.end_headers()
        try:self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):pass

    def check(self,post=False):
        s=self.server
        if self.headers.get_all("Host")!=[s.address] or not self.path.startswith(s.base):
            return False
        if post:
            if self.headers.get_all("Origin")!=[s.origin]:return False
            if self.headers.get("Sec-Fetch-Site","same-origin")!="same-origin":return False
            if self.headers.get("Transfer-Encoding"):return False
            if self.headers.get_content_type()!="application/json":return False
            if self.headers.get_all("X-Figure-Session")!=[s.secret]:return False
        return True

    def do_GET(self):
        if not self.check():return self.reply(404,{"error":"本次编辑地址无效。"})
        s=self.server
        for i,(_,doc) in enumerate(s.views):
            if self.path==s.base+str(i+1):
                s.last_seen=time.monotonic()
                return self.reply(200,doc,True)
        return self.reply(404,{"error":"没有这个画布。"})

    def do_POST(self):
        if not self.check(True):return self.reply(403,{"error":"无效的编辑会话。"})
        s=self.server
        method=self.path[len(s.base):]
        if method not in ("status","edit","cancel","exit","ping"):
            return self.reply(404,{"error":"未知操作。"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if length<=0 or length>98304:return self.reply(413,{"error":"选区信息过大，请缩小范围。"})
            req=json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(req,dict):raise ValueError()
            s.last_seen=time.monotonic()
            if method=="ping":return self.reply(200,{"online":True})
            provider=req.get("provider","codex")
            if provider not in ("codex","claude"):raise RequestError("未知的本机助手。")
            bridge=s.claude if provider=="claude" else s.bridge
            if method=="status":
                result=bridge.status(bool(req.get("refresh")))
                return self.reply(200,{**result,"projects":[p[0] for p in s.views]})
            if method=="exit":
                s.bridge.cancel()
                s.claude.cancel()
                self.reply(200,{"closed":True})
                s.closed=True
                return
            if method=="cancel":
                token=req.get("job","")
                return self.reply(200,{"cancelled":bool(isinstance(token,str) and token and bridge.cancel(token))})
            result=bridge.run(req)
            return self.reply(200,result)
        except RequestError as exc:return self.reply(422,{"error":str(exc)})
        except (ValueError,UnicodeError,TypeError,AttributeError,RecursionError):
            return self.reply(400,{"error":"请求内容不符合图元格式。"})
        except OSError:return self.reply(503,{"error":"本机助手 暂时不可用。"})
        except Exception:return self.reply(500,{"error":"本次修改未执行，画布保持原样。"})

def serve(documents,args):
    server=LocalStudio(documents,args.port)
    server.timeout=.5
    url=server.origin+server.base+"1"
    print("框架图编辑器已启动。只监听本机，关闭此窗口或按 Ctrl+C 可停止服务。",flush=True)
    print(url,flush=True)
    if not args.no_open:
        webbrowser.open(url,new=2)
    try:
        while not server.closed:
            server.handle_request()
            if args.idle>0 and time.monotonic()-server.last_seen>args.idle:break
    except KeyboardInterrupt:
        pass
    finally:
        server.bridge.cancel()
        server.claude.cancel()
        server.server_close()
        print("本次本地编辑服务已关闭。",flush=True)

def server_options(parser):
    parser.add_argument("--port",type=int,default=0,help="Loopback port, 0 for a free port")
    parser.add_argument("--no-open",action="store_true",help="Do not open a browser")
    parser.add_argument("--idle",type=int,default=7200,help="Stop after this many seconds without a connected page")

def launch_embedded(data):
    parser=argparse.ArgumentParser(description="本地科研框架图编辑器")
    server_options(parser)
    args=parser.parse_args()
    packed=json.loads(zlib.decompress(base64.b64decode(data)))
    frame=packed["frame"]
    docs=[(name,frame.replace("__STUDIO_PAYLOAD__",payload).encode("utf8")) for name,payload in packed["projects"]]
    serve(docs,args)
