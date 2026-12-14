#!/usr/bin/env python3
"""Local-only Writer backend. Project data never enters the code checkout."""
import hashlib, json, os, re, secrets, sqlite3, subprocess, tempfile, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
BASE = Path(os.environ.get("WRITER_HOME", str(Path.home() / "Library/Application Support/I am a Writer")))
DATA = BASE / "Data"
RELEASES = BASE / "Releases"
PORT = int(os.environ.get("WRITER_PORT", "8000"))
REMOTE = "https://github.com/statego2/I-am-a-Writer.git"
MAX = 16 * 1024 * 1024
TOKEN = secrets.token_urlsafe(32)
LOCK = threading.RLock()
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
ASSETS = ("index.html", "legacy.html", "studio-v2.js")

def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content); stream.flush(); os.fsync(stream.fileno())
        os.replace(temp, path)
        fd = os.open(path.parent, os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def connect():
    db = sqlite3.connect(DATA / "project.sqlite3", timeout=10)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=FULL")
    return db

def init():
    DATA.mkdir(parents=True, exist_ok=True, mode=0o700)
    RELEASES.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.execute("CREATE TABLE IF NOT EXISTS revisions (id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')), reason TEXT NOT NULL, body TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS active (slot INTEGER PRIMARY KEY CHECK(slot=1), revision INTEGER NOT NULL REFERENCES revisions(id))")

def validate(p):
    if not isinstance(p, dict) or p.get("version") != 3: raise ValueError("Expected project schema 3")
    for k in ("title", "vision"):
        if not isinstance(p.get(k), str): raise ValueError("Invalid " + k)
    for k, fields in {"world":("id","title","text"), "scenes":("id","title","beat","prose","chapter"), "chapters":("id","title"), "conversation":("role","text")}.items():
        rows = p.get(k)
        if not isinstance(rows,list): raise ValueError("Invalid " + k)
        if any(not isinstance(x,dict) or any(not isinstance(x.get(f),str) for f in fields) for x in rows): raise ValueError("Invalid entry in " + k)
        if k != "conversation" and len({x["id"] for x in rows}) != len(rows): raise ValueError("Duplicate ID")
    chapters = {c["id"] for c in p["chapters"]}
    if any(s["chapter"] and s["chapter"] not in chapters for s in p["scenes"]): raise ValueError("Unknown chapter")
    return p

def current(db):
    row = db.execute("SELECT r.id,r.body FROM active a JOIN revisions r ON r.id=a.revision WHERE a.slot=1").fetchone()
    return (row[0],json.loads(row[1])) if row else (0,None)

class Conflict(Exception): pass

def store(project, expected, reason="autosave"):
    validate(project)
    body = json.dumps(project, ensure_ascii=False, separators=(",",":"))
    if len(body.encode()) > MAX: raise ValueError("Project too large")
    with LOCK, connect() as db:
        db.execute("BEGIN IMMEDIATE")
        rev, old = current(db)
        if rev != expected: raise Conflict("Disk project changed. Export your browser copy before reloading.")
        if old == project: return rev
        new = db.execute("INSERT INTO revisions(reason,body) VALUES(?,?)",(reason,body)).lastrowid
        db.execute("INSERT INTO active(slot,revision) VALUES(1,?) ON CONFLICT(slot) DO UPDATE SET revision=excluded.revision",(new,))
        return new

def backup(label):
    with LOCK, connect() as db:
        rev,p = current(db)
        if p is None: return None
        name = f"{time.time_ns()}-{rev}-{label}.json"
        atomic(DATA / "Backups" / name, json.dumps(p,ensure_ascii=False,indent=2).encode())
        return name

def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args],stderr=subprocess.STDOUT,timeout=45)

def active_release():
    try:
        sha=(RELEASES/"active").read_text().strip()
        if re.fullmatch(r"[a-f0-9]{40,64}",sha) and (RELEASES/sha/"index.html").is_file(): return sha
    except OSError: pass
    return None

def install_release(sha):
    if not re.fullmatch(r"[a-f0-9]{40,64}",sha): raise ValueError("Invalid commit")
    target=RELEASES/sha
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=RELEASES) as tmp:
            stage=Path(tmp)/"stage"; stage.mkdir()
            for asset in ASSETS:
                content=git("show",f"{sha}:{asset}")
                if not content or len(content)>MAX: raise ValueError("Invalid release asset")
                (stage/asset).write_bytes(content)
            html=(stage/"index.html").read_bytes()
            if b"WRITER_DISK_API_V1" not in html or b"</html>" not in html: raise ValueError("Release is incompatible with local storage")
            os.replace(stage,target)
    atomic(RELEASES/"active",sha.encode())

def update(expected):
    with LOCK:
        with connect() as db:
            rev,_=current(db)
        if rev!=expected: raise Conflict("Save/reload the current project before updating")
        git("fetch","--no-tags","--depth=1",REMOTE,"refs/heads/main")
        sha=git("rev-parse","FETCH_HEAD").decode().strip()
        if sha==active_release(): return {"version":sha,"changed":False}
        backup("before-update")
        previous=active_release()
        if previous: atomic(RELEASES/"previous",previous.encode())
        install_release(sha)
        return {"version":sha,"changed":True}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt,*args):
        # Do not log request content or project text.
        pass
    def reply(self,status,body,ctype="application/json; charset=utf-8"):
        if isinstance(body,dict): body=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(status);self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer")
        self.end_headers();self.wfile.write(body)
    def allowed(self):
        return self.headers.get("Host") in HOSTS
    def do_GET(self):
        if not self.allowed(): return self.reply(403,{"error":"Invalid host"})
        path=urlsplit(self.path).path
        try:
            if path=="/api/project":
                with LOCK,connect() as db: rev,p=current(db)
                return self.reply(200,{"revision":rev,"project":p,"token":TOKEN,"version":active_release() or "local","path":str(DATA)})
            if path=="/api/history":
                with LOCK,connect() as db: rows=db.execute("SELECT id,created,reason FROM revisions ORDER BY id DESC LIMIT 100").fetchall()
                return self.reply(200,{"items":[{"id":i,"created":t,"reason":r} for i,t,r in rows]})
            if path in ("/","/index.html","/legacy.html","/studio-v2.js"):
                asset="index.html" if path=="/" else path[1:]
                sha=active_release()
                root=RELEASES/sha if sha else ROOT
                return self.reply(200,(root/asset).read_bytes(),"text/javascript; charset=utf-8" if asset.endswith(".js") else "text/html; charset=utf-8")
            return self.reply(404,{"error":"Not found"})
        except Exception as exc: return self.reply(500,{"error":str(exc)})
    def do_POST(self):
        if not self.allowed() or self.headers.get("Origin")!="http://"+self.headers.get("Host","") or self.headers.get("X-Writer-Token")!=TOKEN:
            return self.reply(403,{"error":"Invalid local request"})
        try:
            if self.headers.get("Content-Type","").split(";")[0]!="application/json": raise ValueError("Expected JSON")
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=MAX+4096: raise ValueError("Invalid request size")
            body=json.loads(self.rfile.read(n))
            if not isinstance(body,dict) or type(body.get("expected")) is not int: raise ValueError("Expected revision")
            expected=body["expected"]
            path=urlsplit(self.path).path
            if path=="/api/save":
                rev=store(body["project"],expected)
                warning=None
                try:
                    with LOCK:
                        folder=DATA/"Backups"
                        if not folder.exists() or not any(p.name.endswith("-auto.json") and time.time()-p.stat().st_mtime<3600 for p in folder.glob("*.json")):
                            backup("auto")
                except OSError as exc: warning="Automatic JSON backup failed: "+str(exc)
                return self.reply(200,{"revision":rev,"warning":warning})
            if path=="/api/backup":
                with LOCK,connect() as db:
                    if current(db)[0]!=expected: raise Conflict("Stale revision")
                    return self.reply(200,{"backup":backup("manual")})
            if path=="/api/restore":
                with LOCK,connect() as db:
                    if current(db)[0]!=expected: raise Conflict("Stale revision")
                    row=db.execute("SELECT body FROM revisions WHERE id=?",(body["id"],)).fetchone()
                    if not row: raise ValueError("Revision not found")
                    backup("before-restore")
                    project=json.loads(row[0]); rev=store(project,expected,"restore")
                    return self.reply(200,{"project":project,"revision":rev})
            if path=="/api/update": return self.reply(200,update(expected))
            if path=="/api/rollback":
                with LOCK,connect() as db:
                    if current(db)[0]!=expected: raise Conflict("Stale revision")
                    sha=(RELEASES/"previous").read_text().strip()
                    if not re.fullmatch(r"[a-f0-9]{40,64}",sha) or not (RELEASES/sha/"index.html").is_file(): raise ValueError("No previous release")
                    backup("before-rollback")
                    old=active_release(); atomic(RELEASES/"active",sha.encode())
                    if old: atomic(RELEASES/"previous",old.encode())
                    return self.reply(200,{"version":sha})
            return self.reply(404,{"error":"Not found"})
        except Conflict as exc: return self.reply(409,{"error":str(exc)})
        except (ValueError,KeyError,TypeError) as exc: return self.reply(400,{"error":str(exc)})
        except Exception as exc: return self.reply(500,{"error":str(exc)})

if __name__=="__main__":
    os.umask(0o077)
    init()
    if not active_release():
        install_release(git("rev-parse","HEAD").decode().strip())
    print(f"Writer Studio at http://localhost:{PORT}",flush=True)
    ThreadingHTTPServer(("127.0.0.1",PORT),Handler).serve_forever()
