import http.server, os, re, sys, urllib.parse

ROOT = os.environ.get("VIDEOVAULT_ROOT", "/VideoVault")
PORT = int(os.environ.get("VIDEOVAULT_PORT", "8090"))
CHUNK = 512 * 1024

PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>VIDE VAULT</title><style>
*{margin:0;padding:0;box-sizing:border-box;border-radius:0;-webkit-tap-highlight-color:transparent}
:root{--ink:#000;--paper:#FFFBEB;--yel:#FFD600;--pnk:#FF4D8D;--blu:#3A5BD9;--lime:#B8FF2E;--org:#FF6B35;--grd:rgba(0,0,0,.07)}
body{background:var(--paper);color:var(--ink);min-height:100vh;
 font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
 background-image:linear-gradient(var(--grd) 2px,transparent 2px),linear-gradient(90deg,var(--grd) 2px,transparent 2px);
 background-size:38px 38px;background-attachment:fixed}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
header{background:var(--yel);border-bottom:5px solid var(--ink);padding:16px 22px;
 display:flex;align-items:center;gap:14px;flex-wrap:wrap;position:relative;z-index:3}
h1{font-size:26px;font-weight:900;letter-spacing:-1px;text-transform:uppercase;line-height:1;
 text-shadow:3px 3px 0 var(--ink);color:var(--paper)}
h1 span{color:#fff}
.chip{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;
 background:#fff;border:3px solid var(--ink);padding:6px 11px;box-shadow:4px 4px 0 var(--ink)}
.chip.alt{background:var(--ink);color:var(--lime)}
#wrap{max-width:1360px;margin:0 auto;padding:26px 22px 60px}
.stage{background:#000;border:5px solid var(--ink);box-shadow:12px 12px 0 var(--blu);position:relative}
video{width:100%;display:block;background:#000;aspect-ratio:16/9;outline:none}
.tag{position:absolute;top:-5px;left:-5px;z-index:4;background:var(--pnk);color:var(--ink);
 border:4px solid var(--ink);padding:6px 14px;font-size:12px;font-weight:900;
 text-transform:uppercase;letter-spacing:1px;box-shadow:5px 5px 0 var(--ink);
 transform:rotate(-3deg)}
#stat{margin-top:16px;background:#fff;border:4px solid var(--ink);box-shadow:6px 6px 0 var(--ink);
 padding:12px 16px;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;
 font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;word-break:break-word}
#hint{margin-top:12px;display:inline-block;background:var(--lime);border:3px solid var(--ink);
 padding:7px 12px;font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;
 box-shadow:4px 4px 0 var(--ink)}
h2{margin:34px 0 16px;font-size:15px;font-weight:900;text-transform:uppercase;letter-spacing:1.4px;
 display:inline-block;background:var(--ink);color:var(--yel);padding:8px 14px;box-shadow:5px 5px 0 var(--pnk)}
#list{display:flex;flex-direction:column;gap:14px}
.item{display:flex;align-items:center;gap:16px;padding:0;background:#fff;
 border:4px solid var(--ink);box-shadow:7px 7px 0 var(--ink);cursor:pointer;
 transition:transform .09s steps(2),box-shadow .09s steps(2),background .09s}
.item:hover,.item:focus{transform:translate(-4px,-4px);box-shadow:11px 11px 0 var(--ink);outline:none;background:var(--paper)}
.item:active{transform:translate(4px,4px);box-shadow:2px 2px 0 var(--ink)}
.item.on,.item.on:focus{background:var(--yel)}
.idx{flex:0 0 auto;width:56px;height:56px;display:grid;place-items:center;
 border-right:4px solid var(--ink);font-size:19px;font-weight:900;
 font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.bd{flex:1 1 auto;min-width:0;padding:12px 4px}
.nm{font-size:15px;font-weight:900;text-transform:uppercase;letter-spacing:-.2px;
 overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sz{margin-top:6px;font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;
 display:inline-block;border:2px solid var(--ink);padding:3px 8px;background:var(--paper)}
.go{flex:0 0 auto;margin-right:14px;background:var(--ink);color:#fff;border:3px solid var(--ink);
 padding:9px 15px;font-size:12px;font-weight:900;text-transform:uppercase;letter-spacing:.8px;
 box-shadow:4px 4px 0 var(--blu)}
.go.open{background:var(--pnk);color:var(--ink);box-shadow:4px 4px 0 var(--ink)}
.empty{padding:26px;background:#fff;border:4px dashed var(--ink);font-weight:900;text-transform:uppercase}
footer{margin-top:40px;border-top:5px solid var(--ink);padding-top:14px;font-size:11px;
 font-weight:800;text-transform:uppercase;letter-spacing:1px;display:flex;gap:10px;flex-wrap:wrap}
::-webkit-scrollbar{width:16px}
::-webkit-scrollbar-track{background:var(--paper);border-left:3px solid var(--ink)}
::-webkit-scrollbar-thumb{background:var(--ink);border:3px solid var(--paper)}
.popup-wrap{display:grid;grid-template-rows:0fr;transition:grid-template-rows .55s cubic-bezier(.16,1,.3,1)}
.popup-wrap.open{grid-template-rows:1fr}
.popup-inner{overflow:hidden;min-height:0}
.popup{background:#fff;border:4px solid var(--ink);border-top:0;box-shadow:7px 7px 0 var(--ink);
 margin-bottom:14px;padding:0}
.popup-head{display:flex;align-items:center;gap:12px;flex-wrap:wrap;
 background:var(--blu);color:#fff;border-bottom:4px solid var(--ink);padding:10px 14px}
.ptitle{font-size:13px;font-weight:900;text-transform:uppercase;letter-spacing:.8px;
 overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1 1 auto;min-width:0}
.ptime{font-size:12px;font-weight:800;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
 background:#fff;color:var(--ink);border:3px solid var(--ink);padding:4px 9px;box-shadow:4px 4px 0 var(--ink)}
.closebtn{background:var(--pnk);color:var(--ink);border:3px solid var(--ink);padding:7px 13px;
 font-size:11px;font-weight:900;text-transform:uppercase;letter-spacing:1px;cursor:pointer;
 box-shadow:4px 4px 0 var(--ink)}
.closebtn:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
.video-box{background:#000;border-bottom:4px solid var(--ink)}
.skiprow{display:flex;gap:9px;flex-wrap:wrap;padding:12px 14px;background:var(--paper)}
.skiprow button{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
 background:#fff;border:3px solid var(--ink);padding:8px 12px;font-size:12px;font-weight:800;
 cursor:pointer;box-shadow:4px 4px 0 var(--ink)}
.skiprow button:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
.skiprow button.fs{background:var(--lime)}
</style></head><body>
<header>
<h1>VIDEO<span>VAULT</span></h1>
<span class="chip" id="cnt">LOADING</span>
<span class="chip alt">RAILWAY · RANGE-ENABLED</span>
</header>
<div id="wrap">
<div class="stage">
<div class="tag">NOW PLAYING</div>
<video id="v" controls playsinline preload="metadata"></video>
</div>
<div id="stat">—</div>
<div id="hint">Klik item = ganti video · BUKA = buka panel video · TUTUP = tutup panel · ↑/↓ pilih · Enter = main · Esc = tutup</div>
<h2>Playlist</h2>
<div id="list"></div>
<footer><span class="chip">NEO-BRUTALISM</span><span class="chip" id="tot">—</span><span class="chip">HTTP RANGE · 206</span></footer>
</div>
<script>
const v=document.getElementById('v'),list=document.getElementById('list'),
      st=document.getElementById('stat'),cnt=document.getElementById('cnt'),
      tot=document.getElementById('tot');
const PAL=['#FFD600','#FF4D8D','#3A5BD9','#B8FF2E','#FF6B35'];
let cur=null,items=[],pops=[],openIdx=-1,files=[];
function fmt(b){const u=['B','KB','MB','GB'];let i=0;while(b>=1024&&i<3){b/=1024;i++}return b.toFixed(i?1:0)+' '+u[i]}
function hms(s){s=Math.floor(s||0);const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;
  return (h?h+':':'')+String(m).padStart(h?2:1,'0')+':'+String(x).padStart(2,'0')}
function play(f,el){
  items.forEach(i=>i.classList.remove('on'));
  if(el)el.classList.add('on');
  cur=f; v.src=f.url; v.load();
  v.play().catch(()=>{});
  if(screen.orientation&&screen.orientation.lock){screen.orientation.lock('landscape').catch(()=>{})}
}
v.addEventListener('loadedmetadata',()=>{st.textContent=cur?cur.name+'  ·  '+hms(v.duration)+'  ·  '+fmt(cur.size):''});
v.addEventListener('error',()=>{if(cur)st.textContent='ERROR '+cur.name+' (code '+v.error.code+')'});
v.addEventListener('dblclick',()=>{if(v.requestFullscreen)v.requestFullscreen().catch(()=>{})});
function pvid(n){return document.getElementById('pv'+n)}
function ptime(n){return document.getElementById('pt'+n)}
window.openPopup=function(n){
  const f=files[n],pw=pops[n],vid=pvid(n);
  if(!f||!pw||!vid)return;
  for(let i=0;i<pops.length;i++){
    if(i!==n&&pops[i]&&pops[i].classList.contains('open'))closePopup(i);
  }
  if(pw.classList.contains('open')){closePopup(n);return}
  pw.classList.add('open');
  const g=items[n].querySelector('.go');
  g.classList.add('open');g.textContent='✕ TUTUP';
  if(!vid.getAttribute('src')){vid.src=f.url;vid.setAttribute('preload','auto')}
  openIdx=n;
  st.textContent='POPUP '+f.name+' — TERBUKA';
  setTimeout(function(){
    try{vid.play().catch(function(){})}catch(e){}
    pw.scrollIntoView({behavior:'smooth',block:'center'});
  },540);
};
window.closePopup=function(n){
  const pw=pops[n],vid=pvid(n);
  if(!pw)return;
  pw.classList.remove('open');
  if(vid){try{vid.pause();vid.removeAttribute('src');vid.load()}catch(e){}}
  if(items[n]){
    const g=items[n].querySelector('.go');
    g.classList.remove('open');g.textContent='▶ BUKA';
  }
  if(openIdx===n)openIdx=-1;
  st.textContent='POPUP DITUTUP';
};
window.skipTo=function(n,d){
  const vid=pvid(n);if(!vid)return;
  let t=(vid.currentTime||0)+d;
  if(t<0)t=0;
  if(vid.duration&&isFinite(vid.duration)&&t>vid.duration)t=vid.duration;
  vid.currentTime=t;
  if(ptime(n))ptime(n).textContent=hms(t)+' / '+hms(vid.duration);
};
window.toggleFullscreen=function(n){
  const vid=pvid(n);if(!vid)return;
  if(vid.requestFullscreen)vid.requestFullscreen().catch(()=>{});
  else if(vid.webkitEnterFullscreen)vid.webkitEnterFullscreen();
};
document.addEventListener('keydown',e=>{
  const i=items.indexOf(document.activeElement);
  if(e.key==='Escape'){
    if(openIdx>=0){e.preventDefault();closePopup(openIdx);return}
  }
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){
    if(!items.length)return;e.preventDefault();
    const n=(i<0?0:i+(e.key==='ArrowDown'?1:-1)+items.length)%items.length;
    items[n].focus();items[n].scrollIntoView({block:'center'});
  }else if((e.key==='Enter'||e.key===' ')&&i>=0&&document.activeElement!==v){
    e.preventDefault();items[i].click();
  }else if(document.activeElement===v&&(e.key==='ArrowRight'||e.key==='ArrowLeft')){
    e.preventDefault();v.currentTime=Math.max(0,v.currentTime+(e.key==='ArrowRight'?30:-30));
  }
});
fetch('/api/list').then(r=>r.json()).then(d=>{
  files=d.files;
  cnt.textContent=d.files.length+' FILE';
  const tb=d.files.reduce(function(a,f){return a+f.size},0);
  tot.textContent=fmt(tb)+' TOTAL';
  if(!d.files.length){list.innerHTML='<div class="item empty">VIDE VAULT KOSONG</div>';return}
  d.files.forEach((f,i)=>{
    const c=PAL[i%PAL.length];
    const e=document.createElement('div');e.className='item';e.tabIndex=0;
    e.innerHTML='<div class="idx" style="background:'+c+'">'+String(i+1).padStart(2,'0')+'</div>'+
      '<div class="bd"><div class="nm">'+f.name+'</div><div class="sz">'+fmt(f.size)+'</div></div>'+
      '<div class="go">▶ BUKA</div>';
    e.onclick=function(){play(f,e);if(openIdx>=0)closePopup(openIdx)};
    const go=e.querySelector('.go');
    go.onclick=function(ev){
      ev.stopPropagation();
      if(pops[i].classList.contains('open'))closePopup(i);else openPopup(i);
    };
    list.appendChild(e);items.push(e);

    const wrap=document.createElement('div');wrap.className='popup-wrap';
    wrap.innerHTML='<div class="popup-inner"><div class="popup">'+
      '<div class="popup-head"><span class="ptitle">▶ '+f.name+'</span>'+
      '<span class="ptime" id="pt'+i+'">0:00 / 0:00</span>'+
      '<button class="closebtn" onclick="closePopup('+i+')" aria-label="Tutup video">✕ TUTUP</button></div>'+
      '<div class="video-box"><video id="pv'+i+'" controls playsinline preload="none"></video></div>'+
      '<div class="skiprow">'+
      '<button onclick="skipTo('+i+',-600)">« 10 MENIT</button>'+
      '<button onclick="skipTo('+i+',-60)">« 1 MENIT</button>'+
      '<button onclick="skipTo('+i+',-10)">« 10 DETIK</button>'+
      '<button onclick="skipTo('+i+',10)">10 DETIK »</button>'+
      '<button onclick="skipTo('+i+',60)">1 MENIT »</button>'+
      '<button onclick="skipTo('+i+',600)">10 MENIT »</button>'+
      '<button class="fs" onclick="toggleFullscreen('+i+')">⛶ FULLSCREEN</button>'+
      '</div></div></div>';
    list.appendChild(wrap);pops.push(wrap);
    const vid=wrap.querySelector('video');
    vid.addEventListener('loadedmetadata',function(){
      const t=ptime(i);if(t)t.textContent='0:00 / '+hms(vid.duration);
    });
    vid.addEventListener('timeupdate',function(){
      const t=ptime(i);if(t)t.textContent=hms(vid.currentTime)+' / '+hms(vid.duration);
    });
    vid.addEventListener('dblclick',function(){toggleFullscreen(i)});
    vid.addEventListener('error',function(){
      const t=ptime(i);if(t)t.textContent='ERROR '+f.name;
    });
  });
  if(d.files.length)play(d.files[0],items[0]);
}).catch(()=>{cnt.textContent='GAGAL LOAD'});
</script></body></html>
"""


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "VideoVault/1.0"

    def log_message(self, fmt, *a):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % a))

    def do_HEAD(self):
        self._go(True)

    def do_GET(self):
        self._go(False)

    def _reject(self):
        """Method selain GET/HEAD -> 405 (bukan 501 default BaseHTTPRequestHandler)."""
        self.send_response(405)
        self.send_header("Allow", "GET, HEAD")
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _reject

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
