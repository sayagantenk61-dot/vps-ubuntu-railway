import http.server, os, re, sys, urllib.parse

ROOT = "/VideoVault"
PORT = 8090
CHUNK = 512 * 1024

PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>VideoVault</title><style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0a0a0c;color:#e8e8ea;font-family:system-ui,-apple-system,sans-serif;overflow-x:hidden}
header{padding:18px 22px;border-bottom:1px solid #1e1e24;display:flex;align-items:center;gap:14px}
h1{font-size:19px;font-weight:600;letter-spacing:.4px}
.badge{font-size:11px;background:#18181f;border:1px solid #2a2a34;color:#8b8b9a;padding:3px 9px;border-radius:20px}
#wrap{max-width:1400px;margin:0 auto;padding:22px}
video{width:100%;background:#000;border-radius:12px;display:block;outline:none}
#hint{margin-top:10px;font-size:12px;color:#6a6a78}
#list{margin-top:26px;display:flex;flex-direction:column;gap:9px}
.item{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;
  background:#121218;border:1px solid #1e1e26;border-radius:11px;cursor:pointer;
  transition:background .15s,border-color .15s,transform .1s}
.item:hover,.item:focus{background:#191922;border-color:#3a5bd9;outline:none;transform:translateX(3px)}
.item.on{background:#141b33;border-color:#3a5bd9}
.nm{font-size:14px;font-weight:500}
.sz{font-size:12px;color:#7a7a88;font-variant-numeric:tabular-nums}
#stat{margin-top:12px;font-size:12px;color:#5f5f6d;font-variant-numeric:tabular-nums}
</style></head><body>
<header><h1>VideoVault</h1><span class="badge" id="cnt">loading</span>
<span class="badge">Railway · Range-enabled</span></header>
<div id="wrap">
<video id="v" controls playsinline preload="metadata"></video>
<div id="stat">—</div>
<div id="hint">Klik file di bawah untuk ganti video. Double-click video = fullscreen.</div>
<div id="list"></div>
</div>
<script>
const v=document.getElementById('v'),list=document.getElementById('list'),
      st=document.getElementById('stat'),cnt=document.getElementById('cnt');
let cur=null;
function fmt(b){const u=['B','KB','MB','GB'];let i=0;while(b>=1024&&i<3){b/=1024;i++}return b.toFixed(i?1:0)+' '+u[i]}
function hms(s){s=Math.floor(s||0);const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;
  return (h?h+':':'')+String(m).padStart(h?2:1,'0')+':'+String(x).padStart(2,'0')}
function play(f,el){
  document.querySelectorAll('.item').forEach(i=>i.classList.remove('on'));
  if(el)el.classList.add('on');
  cur=f; v.src=f.url; v.load();
  v.play().catch(()=>{});
  if(screen.orientation&&screen.orientation.lock){screen.orientation.lock('landscape').catch(()=>{})}
}
v.addEventListener('loadedmetadata',()=>{st.textContent=cur?cur.name+' · '+hms(v.duration)+' · '+fmt(cur.size):''});
v.addEventListener('error',()=>{if(cur)st.textContent='ERROR loading '+cur.name+' (HTTP '+v.error?.code+')'});
v.addEventListener('dblclick',()=>{if(v.requestFullscreen)v.requestFullscreen().catch(()=>{})});
fetch('/api/list').then(r=>r.json()).then(d=>{
  cnt.textContent=d.files.length+' file';
  if(!d.files.length){list.innerHTML='<div class="item">VideoVault kosong</div>';return}
  d.files.forEach((f,i)=>{
    const e=document.createElement('div');e.className='item';e.tabIndex=0;
    e.innerHTML='<span class="nm">'+f.name+'</span><span class="sz">'+fmt(f.size)+'</span>';
    e.onclick=()=>play(f,e);
    e.onkeydown=ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();play(f,e)}};
    list.appendChild(e);
    if(i===0)play(f,e);
  });
}).catch(e=>{cnt.textContent='gagal load list'});
</script></body></html>"""


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "VideoVault/1.0"

    def log_message(self, fmt, *a):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % a))

    def do_HEAD(self):
        self._go(True)

    def do_GET(self):
        self._go(False)

    def _json(self, obj, code=200, head=False):
        b = obj.encode() if isinstance(obj, str) else obj
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        if not head:
            self.wfile.write(b)

    def _go(self, head):
        p = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)

        if p == "/api/list":
            files = []
            for n in sorted(os.listdir(ROOT)):
                fp = os.path.join(ROOT, n)
                if os.path.isfile(fp) and n.lower().endswith((".mp4", ".webm", ".mkv", ".m4v")):
                    files.append({"name": n, "size": os.path.getsize(fp),
                                  "url": "/video/" + urllib.parse.quote(n)})
            return self._json('{"files":' + __import__("json").dumps(files) + '}', head=head)

        if p in ("/", "/index.html", "/player"):
            b = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            if not head:
                self.wfile.write(b)
            return

        if p.startswith("/video/"):
            name = os.path.basename(p[len("/video/"):])
        else:
            name = os.path.basename(p)

        fp = os.path.join(ROOT, name)
        if not name or not os.path.isfile(fp):
            return self._json('{"error":"not found"}', 404, head)

        size = os.path.getsize(fp)
        ext = name.rsplit(".", 1)[-1].lower()
        ctype = {"mp4": "video/mp4", "m4v": "video/mp4", "webm": "video/webm",
                 "mkv": "video/x-matroska"}.get(ext, "application/octet-stream")

        start, end, partial = 0, size - 1, False
        rng = self.headers.get("Range")
        if rng:
            m = re.match(r"bytes=(\d*)-(\d*)\s*$", rng.strip())
            if m:
                s, e = m.group(1), m.group(2)
                if s:
                    start = int(s)
                    if e:
                        end = min(int(e), size - 1)
                elif e:  # suffix range: bytes=-N
                    start = max(0, size - int(e))
                if start >= size or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", "bytes */%d" % size)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                partial = True

        length = end - start + 1
        self.send_response(206 if partial else 200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        self.send_header("Content-Disposition", 'inline; filename="%s"' % name)
        self.send_header("Cache-Control", "public, max-age=86400")
        self.send_header("Access-Control-Allow-Origin", "*")
        if partial:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        self.end_headers()

        if head:
            return
        try:
            with open(fp, "rb") as f:
                f.seek(start)
                rem = length
                while rem > 0:
                    b = f.read(min(CHUNK, rem))
                    if not b:
                        break
                    self.wfile.write(b)
                    rem -= len(b)
        except (BrokenPipeError, ConnectionResetError):
            pass


class S(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    os.makedirs(ROOT, exist_ok=True)
    sys.stderr.write("VideoVault serving %s on 0.0.0.0:%d\n" % (ROOT, PORT))
    S(("0.0.0.0", PORT), H).serve_forever()
