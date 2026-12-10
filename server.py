"""Optional local/hosted statistics server. No exam files or answers are accepted."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from datetime import datetime, timezone, timedelta
import sqlite3, os, json, time, re
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('STAT_DB',str(ROOT.parent/'thithu-stats.sqlite3')))
DB.parent.mkdir(parents=True,exist_ok=True)
def db():
 c=sqlite3.connect(DB,timeout=10);c.execute('CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, first REAL,last REAL)');c.execute('CREATE TABLE IF NOT EXISTS daily(id TEXT, day TEXT, PRIMARY KEY(id,day))');c.execute('CREATE TABLE IF NOT EXISTS completions(id TEXT PRIMARY KEY, stamp REAL)');return c
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(ROOT),**kw)
 def log_message(self,fmt,*args):pass
 def do_GET(self):
  if self.path.split('?')[0] not in ('/','/index.html','/vendor/pdf.min.mjs','/vendor/pdf.worker.min.mjs'):
   self.send_error(404);return
  super().do_GET()
 def do_POST(self):
  if self.path!='/api/stats':self.send_error(404);return
  try:
   length=int(self.headers.get('Content-Length',0));assert 0<length<1500
   data=json.loads(self.rfile.read(length));assert isinstance(data,dict) and set(data)<= {'event','session','attempt'}
   sid=data['session'];event=data['event'];assert re.fullmatch(r'[a-zA-Z0-9-]{8,100}',sid);assert event in ('visit','heartbeat','complete')
   now=time.time();day=datetime.now(timezone(timedelta(hours=7))).date().isoformat()
   with db() as c:
    c.execute('INSERT INTO sessions VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET last=excluded.last',(sid,now,now));c.execute('INSERT OR IGNORE INTO daily VALUES(?,?)',(sid,day))
    if event=='complete':
     aid=data.get('attempt','');assert re.fullmatch(r'[a-zA-Z0-9-]{6,100}',aid);c.execute('INSERT OR IGNORE INTO completions VALUES(?,?)',(aid,now))
    result={'online':c.execute('SELECT COUNT(*) FROM sessions WHERE last>=?',(now-300,)).fetchone()[0],'today':c.execute('SELECT COUNT(*) FROM daily WHERE day=?',(day,)).fetchone()[0],'total':c.execute('SELECT COUNT(*) FROM sessions').fetchone()[0],'completed':c.execute('SELECT COUNT(*) FROM completions').fetchone()[0]}
   body=json.dumps(result).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
  except Exception:self.send_error(400,'Invalid statistics event')
if __name__=='__main__':
 host=os.environ.get('HOST','127.0.0.1');port=int(os.environ.get('PORT','8000'));print(f'ThiThu: http://{host}:{port}',flush=True);ThreadingHTTPServer((host,port),Handler).serve_forever()
