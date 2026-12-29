import json, os, signal, sqlite3, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
DB_PATH=os.environ.get("DB_PATH","/data/playlists.db"); PORT=int(os.environ.get("PORT","8080")); VERSION=os.environ.get("APP_VERSION","2.0.0")
DRAINING=threading.Event()
def connect():
 d=sqlite3.connect(DB_PATH,timeout=15); d.row_factory=sqlite3.Row; return d
def migrate():
 os.makedirs(os.path.dirname(DB_PATH) or ".",exist_ok=True)
 d=connect()
 try:
  d.execute("PRAGMA journal_mode=WAL")
  d.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY,title TEXT NOT NULL,dur TEXT,duration_s INTEGER,language TEXT NOT NULL DEFAULT 'unknown')")
  cols={r["name"] for r in d.execute("PRAGMA table_info(items)")}
  for col,decl in [("dur","TEXT"),("duration_s","INTEGER"),("language","TEXT NOT NULL DEFAULT 'unknown'")]:
   if col not in cols: d.execute(f"ALTER TABLE items ADD COLUMN {col} {decl}")
  d.commit()
 finally: d.close()
def seconds(dur):
 m,s=dur.split(":"); return int(m)*60+int(s)
def show(row):
 sec=row["duration_s"] or 0; dur=row["dur"] or f"{sec//60}:{sec%60:02d}"
 return {"id":row["id"],"title":row["title"],"dur":dur,"duration_s":row["duration_s"],"language":row["language"]}
class Handler(BaseHTTPRequestHandler):
 protocol_version="HTTP/1.1"
 def reply(self,code,obj):
  b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
 def do_GET(self):
  if self.path=="/health/live": return self.reply(200,{"live":True})
  if self.path=="/health/ready":
   if DRAINING.is_set(): return self.reply(503,{"ready":False})
   try:
    d=connect(); d.execute("SELECT 1"); d.close(); return self.reply(200,{"ready":True,"version":VERSION})
   except sqlite3.Error: return self.reply(503,{"ready":False})
  if self.path.startswith("/items/"):
   d=connect()
   try: row=d.execute("SELECT * FROM items WHERE id=?",(self.path.rsplit("/",1)[-1],)).fetchone()
   finally: d.close()
   return self.reply(200,show(row)) if row else self.reply(404,{"error":"not found"})
  return self.reply(404,{"error":"not found"})
 def do_POST(self):
  if DRAINING.is_set(): return self.reply(503,{"error":"draining"})
  try:
   body=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0")))); sec=int(body["duration_s"]) if "duration_s" in body else seconds(body["dur"]); dur=body.get("dur") or f"{sec//60}:{sec%60:02d}"
   d=connect()
   try:
    cur=d.execute("INSERT INTO items(title,dur,duration_s,language) VALUES(?,?,?,?)",(body["title"],dur,sec,body.get("language","unknown"))); d.commit(); item_id=cur.lastrowid
   finally: d.close()
   return self.reply(201,{"id":item_id,"version":VERSION})
  except (ValueError,KeyError,TypeError,json.JSONDecodeError) as e: return self.reply(400,{"error":"invalid request","detail":str(e)})
 def log_message(self,fmt,*args): print(json.dumps({"event":"http","message":fmt%args}),flush=True)
class Server(ThreadingHTTPServer):
 daemon_threads=True; allow_reuse_address=True
def main():
 migrate(); server=Server(("0.0.0.0",PORT),Handler)
 def stop(sig,frame):
  DRAINING.set(); threading.Thread(target=server.shutdown,daemon=True).start()
 signal.signal(signal.SIGTERM,stop); signal.signal(signal.SIGINT,stop)
 print(json.dumps({"event":"started","version":VERSION,"port":PORT}),flush=True); server.serve_forever(poll_interval=.2); server.server_close()
if __name__=="__main__": main()
