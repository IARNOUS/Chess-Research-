import hashlib,sys,tempfile,threading,subprocess
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from range_archive import probe,download,verify,indices,name,write
data=bytes(range(251))*103
class Server(BaseHTTPRequestHandler):
    tag='"v1"'
    short=False
    ignore=False
    def do_GET(self):
        import re
        a,b=map(int,re.fullmatch(r"bytes=(\d+)-(\d+)",self.headers["Range"]).groups())
        if self.ignore or (self.headers.get("If-Range") and self.headers["If-Range"]!=self.tag):
            self.send_response(200);self.end_headers();return
        self.send_response(206);self.send_header("Content-Range",f"bytes {a}-{b}/{len(data)}")
        self.send_header("ETag",self.tag);self.end_headers()
        self.wfile.write(data[a:b+1] if not self.short else data[a:b])
    def log_message(self,*a):pass
def fails(f):
    try:f()
    except (ValueError,OSError):return
    raise AssertionError("Expected rejection")
with ThreadingHTTPServer(("127.0.0.1",0),Server) as s,tempfile.TemporaryDirectory() as td:
    thread=threading.Thread(target=s.serve_forever,daemon=True);thread.start()
    try:
        root=Path(td);url=f"http://127.0.0.1:{s.server_port}/archive"
        p=probe(url,4096);write(root/"plan.json",p)
        d=root/name(p,0);download(p,0,d);download(p,0,d)
        # Simulate interrupted second request and ensure no completed manifest.
        Server.short=True;d1=root/name(p,1);fails(lambda:download(p,1,d1))
        assert not (d1/"chunk.json").exists()
        Server.short=False
        Server.tag='"v2"';fails(lambda:download(p,1,d1));Server.tag='"v1"'
        Server.ignore=True;fails(lambda:download(p,1,d1));Server.ignore=False
        for i in indices(p):download(p,i,root/name(p,i))
        got=subprocess.check_output([sys.executable,"src/range_archive.py","stream","--plan",str(root/"plan.json"),"--root",td])
        assert got==data
        f=d/"chunk.zstpart";f.write_bytes(b"x"+f.read_bytes()[1:]);fails(lambda:verify(p,0,d))
    finally:s.shutdown()
print("Interrupted range recovery, validator and range enforcement, exact reconstruction, corruption rejection passed")
