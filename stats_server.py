from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import os, json, re, time
from datetime import datetime, timezone, timedelta
import psycopg
ORIGIN="https://minhphuong9a000-cell.github.io"
def connect():
    return psycopg.connect(os.environ["DATABASE_URL"],connect_timeout=30)
def init():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, first_seen DOUBLE PRECISION NOT NULL,last_seen DOUBLE PRECISION NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS daily(id TEXT, day DATE, PRIMARY KEY(id,day))")
        c.execute("CREATE TABLE IF NOT EXISTS completions(id TEXT PRIMARY KEY, stamp DOUBLE PRECISION NOT NULL)")
        c.execute("CREATE INDEX IF NOT EXISTS sessions_last_seen ON sessions(last_seen)")
        c.execute("CREATE INDEX IF NOT EXISTS daily_day ON daily(day)")
class Handler(BaseHTTPRequestHandler):
    def respond(self,status,data):
        body=json.dumps(data).encode()
        self.send_response(status)
        if self.headers.get("Origin")==ORIGIN:
            self.send_header("Access-Control-Allow-Origin",ORIGIN)
        self.send_header("Vary","Origin")
        self.send_header("Access-Control-Allow-Methods","POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers","Content-Type")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
    def do_OPTIONS(self):
        if self.path!="/api/stats" or self.headers.get("Origin")!=ORIGIN:
            self.respond(403,{"error":"Forbidden"});return
        self.respond(200,{"ok":True})
    def do_GET(self):
        if self.path in ("/","/health"):
            try:
                with connect() as c:c.execute("SELECT 1")
                self.respond(200,{"status":"ok"})
            except Exception:self.respond(503,{"status":"unavailable"})
        else:self.respond(404,{"error":"Not found"})
    def do_POST(self):
        if self.path!="/api/stats":
            self.respond(404,{"error":"Not found"});return
        if self.headers.get("Origin")!=ORIGIN:
            self.respond(403,{"error":"Forbidden"});return
        try:
            length=int(self.headers.get("Content-Length",0))
            if not 0<length<1000:raise ValueError()
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict) or set(data)!={"event","session","attempt"}:raise ValueError()
            sid,event,aid=data["session"],data["event"],data["attempt"]
            if not isinstance(sid,str) or not re.fullmatch(r"[a-zA-Z0-9-]{8,100}",sid):raise ValueError()
            if event not in ("visit","heartbeat","complete"):raise ValueError()
            if event=="complete" and (not isinstance(aid,str) or not re.fullmatch(r"[a-zA-Z0-9-]{6,100}",aid)):raise ValueError()
        except (ValueError,TypeError,KeyError):
            self.respond(400,{"error":"Invalid event"});return
        now=time.time()
        day=datetime.now(timezone(timedelta(hours=7))).date()
        try:
            with connect() as c:
                c.execute("INSERT INTO sessions VALUES(%s,%s,%s) ON CONFLICT(id) DO UPDATE SET last_seen=GREATEST(sessions.last_seen,excluded.last_seen)",(sid,now,now))
                c.execute("INSERT INTO daily VALUES(%s,%s) ON CONFLICT DO NOTHING",(sid,day))
                if event=="complete":c.execute("INSERT INTO completions VALUES(%s,%s) ON CONFLICT DO NOTHING",(aid,now))
                result={"online":c.execute("SELECT count(*) FROM sessions WHERE last_seen>=%s",(now-300,)).fetchone()[0],"today":c.execute("SELECT count(*) FROM daily WHERE day=%s",(day,)).fetchone()[0],"total":c.execute("SELECT count(*) FROM sessions").fetchone()[0],"completed":c.execute("SELECT count(*) FROM completions").fetchone()[0]}
            self.respond(200,result)
        except Exception as exc:
            print(f"Statistics request failed: {type(exc).__name__}",flush=True)
            self.respond(503,{"error":"Statistics unavailable"})
if __name__=="__main__":
    init()
    ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler).serve_forever()
