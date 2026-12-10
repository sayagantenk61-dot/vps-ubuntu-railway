import http.server, os, re, sys, urllib.parse

ROOT = os.environ.get("VIDEOVAULT_ROOT", "/VideoVault")
PORT = int(os.environ.get("VIDEOVAULT_PORT", "8090"))
CHUNK = 512 * 1024

PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>VIDE VAULT</title>
<!-- NEO-BRUTALISM v4: COVER GRID — klik cover -> video keluar di popup -->
<style>
*{margin:0;padding:0;box-sizing:border-box;border-radius:0;-webkit-tap-highlight-color:transparent}
:root{--ink:#000;--paper:#FFFBEB;--yel:#FFD600;--pnk:#FF4D8D;--blu:#3A5BD9;--lime:#B8FF2E;--org:#FF6B35;--grd:rgba(0,0,0,.07)}
body{background:var(--paper);color:var(--ink);min-height:100vh;
 font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
 background-image:linear-gradient(var(--grd) 2px,transparent 2px),linear-gradient(90deg,var(--grd) 2px,transparent 2px);
 background-size:38px 38px;background-attachment:fixed}
header{background:var(--yel);border-bottom:5px solid var(--ink);padding:16px 22px;
 display:flex;align-items:center;gap:14px;flex-wrap:wrap;position:relative;z-index:3}
h1{font-size:26px;font-weight:900;letter-spacing:-1px;text-transform:uppercase;line-height:1;
 text-shadow:3px 3px 0 var(--ink);color:var(--paper)}
h1 span{color:#fff}
.chip{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;
 background:#fff;border:3px solid var(--ink);padding:6px 11px;box-shadow:4px 4px 0 var(--ink)}
.chip.alt{background:var(--ink);color:var(--lime)}
#wrap{max-width:1360px;margin:0 auto;padding:26px 22px 60px}
h2{margin:0 0 18px;font-size:15px;font-weight:900;text-transform:uppercase;letter-spacing:1.4px;
 display:inline-block;background:var(--ink);color:var(--yel);padding:8px 14px;box-shadow:5px 5px 0 var(--pnk)}
/* ============ COVER GRID ============ */
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:26px;align-items:start}
.cardv{display:flex;flex-direction:column;background:#fff;border:5px solid var(--ink);
 box-shadow:9px 9px 0 var(--ink);cursor:pointer;padding:0;text-align:left;
 transition:transform .09s steps(2),box-shadow .09s steps(2);
 font-family:inherit;color:var(--ink)}
.cardv:hover,.cardv:focus-visible{transform:translate(-5px,-5px);box-shadow:14px 14px 0 var(--ink);outline:none}
.cardv:focus-visible{outline:4px dashed var(--pnk);outline-offset:4px}
.cardv:active{transform:translate(4px,4px);box-shadow:2px 2px 0 var(--ink)}
.cwrap{position:relative;border-bottom:5px solid var(--ink);background:var(--blu);aspect-ratio:16/9;overflow:hidden}
.cwrap img{width:100%;height:100%;object-fit:cover;display:block}
.playov{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
 background:rgba(0,0,0,.22);opacity:1;transition:opacity .09s steps(2)}
.playov b{font-size:34px;background:var(--yel);border:4px solid var(--ink);
 box-shadow:5px 5px 0 var(--ink);padding:8px 16px;color:var(--ink);
 transform:rotate(-3deg);font-weight:900;text-transform:uppercase;letter-spacing:1px}
.cardv:hover .playov,.cardv:focus-visible .playov{opacity:1}
.ctag{position:absolute;top:-5px;left:-5px;z-index:2;background:var(--pnk);color:var(--ink);
 border:4px solid var(--ink);padding:4px 10px;font-size:10px;font-weight:900;
 text-transform:uppercase;letter-spacing:1px;box-shadow:4px 4px 0 var(--ink);transform:rotate(-3deg)}
.cbar{display:flex;flex-direction:column;gap:6px;padding:12px 14px}
.cname{font-size:14px;font-weight:900;text-transform:uppercase;letter-spacing:.5px;line-height:1.25;
 word-break:break-word}
.cmeta{display:flex;gap:8px;flex-wrap:wrap}
.badge{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;
 background:var(--lime);border:3px solid var(--ink);padding:3px 8px}
.badge.b2{background:#fff}
/* ============ POPUP VIDEO ============ */
#popupzone{display:grid;grid-template-rows:0fr;transition:grid-template-rows .22s steps(3)}
#popupzone.open{grid-template-rows:1fr}
#popupinner{overflow:hidden}
#popupbox{margin-top:24px;background:#fff;border:5px solid var(--ink);box-shadow:12px 12px 0 var(--blu)}
.phead{display:flex;align-items:center;gap:12px;flex-wrap:wrap;background:var(--yel);
 border-bottom:5px solid var(--ink);padding:12px 16px}
#ptitle{font-size:14px;font-weight:900;text-transform:uppercase;letter-spacing:.6px;flex:1;min-width:200px}
.closebtn{font-family:inherit;font-size:13px;font-weight:900;text-transform:uppercase;letter-spacing:.8px;
 background:var(--pnk);border:4px solid var(--ink);box-shadow:5px 5px 0 var(--ink);
 padding:9px 16px;cursor:pointer;transition:transform .09s steps(2),box-shadow .09s steps(2)}
.closebtn:hover,.closebtn:focus-visible{transform:translate(-3px,-3px);box-shadow:8px 8px 0 var(--ink);outline:none}
.closebtn:focus-visible{outline:4px dashed var(--blu);outline-offset:3px}
.fsbtn{font-family:inherit;font-size:13px;font-weight:900;text-transform:uppercase;letter-spacing:.8px;
 background:var(--lime);border:4px solid var(--ink);box-shadow:5px 5px 0 var(--ink);
 padding:9px 16px;cursor:pointer;transition:transform .09s steps(2),box-shadow .09s steps(2)}
.fsbtn:hover,.fsbtn:focus-visible{transform:translate(-3px,-3px);box-shadow:8px 8px 0 var(--ink);outline:none}
.fsbtn:focus-visible{outline:4px dashed var(--blu);outline-offset:3px}
.fsbtn:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
.skiprow{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.skip{font:inherit;font-weight:900;text-transform:uppercase;font-size:12px;letter-spacing:.5px;
 background:var(--yel);color:var(--ink);border:4px solid var(--ink);padding:10px 12px;cursor:pointer;
 box-shadow:5px 5px 0 var(--ink)}
.skip:hover,.skip:focus-visible{transform:translate(-2px,-2px);box-shadow:7px 7px 0 var(--ink);outline:none}
.skip:focus-visible{outline:3px dashed var(--blu);outline-offset:3px}
.skip:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
.closebtn:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
video{width:100%;display:block;background:#000;aspect-ratio:16/9;outline:none}
#pstat{margin-top:16px;background:#fff;border:4px solid var(--ink);box-shadow:6px 6px 0 var(--ink);
 padding:12px 16px;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;
 font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;word-break:break-word}
#hint{margin-top:12px;display:inline-block;background:var(--lime);border:3px solid var(--ink);
 padding:7px 12px;font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;
 box-shadow:4px 4px 0 var(--ink)}
@media (max-width:560px){#grid{grid-template-columns:1fr 1fr;gap:14px}}
@media (max-width:380px){#grid{grid-template-columns:1fr}}
</style></head>
<body>
<header>
 <h1>VIDE <span>VAULT</span></h1>
 <div class="chip" id="cnt">MEMUAT…</div>
 <div class="chip alt">NEO BRUTALISM</div>
</header>
<div id="wrap">
 <h2>▶ KLIK COVER UNTUK PUTAR</h2>
 <div id="grid"></div>
 <div id="popupzone"><div id="popupinner">
  <div id="popupbox">
   <div class="phead">
    <div id="ptitle">—</div>
    <button class="fsbtn" id="pfs" aria-label="Layar penuh">⛶ FULLSCREEN</button>
    <button class="closebtn" id="pclose" aria-label="Tutup video">✕ TUTUP</button>
   </div>
   <video id="pv" controls preload="metadata" playsinline webkit-playsinline x5-playsinline></video>
   <div class="skiprow">
    <button class="skip" data-d="-600">« 10 MENIT</button>
    <button class="skip" data-d="-60">« 1 MENIT</button>
    <button class="skip" data-d="-10">« 10 DETIK</button>
    <button class="skip" data-d="10">10 DETIK »</button>
    <button class="skip" data-d="60">1 MENIT »</button>
    <button class="skip" data-d="600">10 MENIT »</button>
   </div>
  </div>
 </div></div>
 <div id="pstat">SIAP.</div>
 <div id="hint">TV: ATAS/BAWAH PILIH COVER · OK/ENTER PUTAR · ◀/▶ SEEK · ESC TUTUP · F FULLSCREEN</div>
</div>
<script>
var PLACEHOLDER="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(
 '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360">'+
 '<rect width="640" height="360" fill="#FFD600"/>'+
 '<rect x="10" y="10" width="620" height="340" fill="none" stroke="#000" stroke-width="12"/>'+
 '<text x="320" y="185" font-family="sans-serif" font-size="64" font-weight="900" text-anchor="middle" fill="#000">▶</text>'+
 '<text x="320" y="255" font-family="sans-serif" font-size="26" font-weight="800" text-anchor="middle" fill="#000">NO COVER</text></svg>');

var grid=document.getElementById('grid'),
 pz=document.getElementById('popupzone'),
 ptitle=document.getElementById('ptitle'),
 pstat=document.getElementById('pstat'),
 vid=document.getElementById('pv'),
 cnt=document.getElementById('cnt'),
 pclose=document.getElementById('pclose'),
 pfs=document.getElementById('pfs'),
 cards=[],files=[],cur=-1;

function fmtGB(n){return (n/1e9).toFixed(2)+' GB'}

function lockLandscape(){
 if(screen.orientation&&screen.orientation.lock){
  try{screen.orientation.lock('landscape').catch(function(){})}catch(e){}
 }
}
function goFullscreen(){
 var el=vid.requestFullscreen?vid.requestFullscreen():(vid.webkitEnterFullscreen?vid.webkitEnterFullscreen():null);
 if(el&&el.catch)el.catch(function(){});
}
function openPopup(n){
 if(cur>=0&&cur!==n){vid.pause();vid.removeAttribute('src');vid.load()}
 cur=n;
 var f=files[n];
 ptitle.textContent='▶ '+f.name;
 vid.poster=f.cover||PLACEHOLDER;
 if(vid.getAttribute('src')!==f.url){vid.src=f.url}
 pz.classList.add('open');
 pstat.textContent='POPUP '+f.name+' — TERBUKA';
 lockLandscape();
 try{var pr=vid.play();if(pr&&pr.catch)pr.catch(function(){})}catch(e){}
 // NOTE: sengaja TIDAK auto-fullscreen di sini — user mau pilih sendiri (F / dblclick / tombol)
 setTimeout(function(){try{vid.focus()}catch(e){}
  pz.scrollIntoView({behavior:'smooth',block:'center'})},80);
}
function closePopup(){
 pz.classList.remove('open');
 if(document.fullscreenElement){try{document.exitFullscreen()}catch(e){}}
 if(cur>=0){try{vid.pause();vid.removeAttribute('src');vid.load()}catch(e){}
  var c=cards[cur];cur=-1;
  if(c)setTimeout(function(){try{c.focus()}catch(e){}},60)}
 pstat.textContent='POPUP DITUTUP — buffer dilepas';
}
pclose.onclick=closePopup;
pfs.onclick=function(){
 if(document.fullscreenElement){try{document.exitFullscreen()}catch(e){}}
 else{goFullscreen()}
};

fetch('/api/list').then(function(r){return r.json()}).then(function(d){
 files=d.files||[];
 cnt.textContent=files.length+' VIDEO';
 files.forEach(function(f,i){
  var b=document.createElement('button');
  b.className='cardv';b.type='button';b.tabIndex=0;
  b.setAttribute('aria-label','Putar '+f.name);
  b.innerHTML='<span class="cwrap"><span class="ctag">▶ KLIK UNTUK PUTAR</span>'+
   '<img src="'+(f.cover||PLACEHOLDER)+'" alt="Cover '+f.name+'" loading="lazy">'+
   '<span class="playov"><b>▶ PUTAR</b></span></span>'+
   '<span class="cbar"><span class="cname">'+f.name+'</span>'+
   '<span class="cmeta"><span class="badge">'+fmtGB(f.size)+'</span>'+
   '<span class="badge b2">'+(f.name.indexOf('720')>=0?'720P':'VIDEO')+'</span></span></span>';
  b.onclick=function(){openPopup(i)};
  b.onkeydown=function(e){
   if(e.key==='Enter'||e.key===' '){e.preventDefault();openPopup(i)}};
  grid.appendChild(b);cards.push(b);
 });
 pstat.textContent='SIAP — '+files.length+' VIDEO';
}).catch(function(){cnt.textContent='GAGAL LOAD'});

function seekBy(d){
 if(cur<0)return;
 var t=(vid.currentTime||0)+d,mx=(vid.duration||0)-0.5;
 if(t<0)t=0; if(mx>0&&t>mx)t=mx;
 try{vid.currentTime=t}catch(e){}
 pstat.textContent='SEEK '+(d>0?'+':'')+d+'s → '+t.toFixed(1)+'s';
}
Array.prototype.forEach.call(document.querySelectorAll('.skip'),function(b){
 b.onclick=function(){seekBy(parseInt(b.getAttribute('data-d'),10)||0)};
});
vid.addEventListener('dblclick',goFullscreen);

document.addEventListener('keydown',function(e){
 if(e.key==='Escape'&&pz.classList.contains('open')){closePopup();return}
 if(document.activeElement===vid){
  if(e.key==='f'||e.key==='F'){
   if(document.fullscreenElement){document.exitFullscreen()}else{goFullscreen()}
  }else if(e.key==='m'||e.key==='M'){vid.muted=!vid.muted;
   pstat.textContent='MUTE: '+(vid.muted?'ON':'OFF')}
  else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
   e.preventDefault();seekBy(e.key==='ArrowRight'?30:-30)}
  return
 }
 // navigasi D-pad antar cover (grid)
 var i=cards.indexOf(document.activeElement);
 if(i<0&&document.activeElement&&document.activeElement.closest)
   {var c=document.activeElement.closest('.cardv');if(c)i=cards.indexOf(c)}
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){
  if(!cards.length)return;
  e.preventDefault();
  var cols=gridCols(),n=i<0?0:i;
  if(e.shiftKey||cols<=1){n=(n+(e.key==='ArrowDown'?1:-1)+cards.length)%cards.length}
  else{n=n+(e.key==='ArrowDown'?cols:-cols); if(n<0)n=0; if(n>=cards.length)n=cards.length-1}
  cards[n].focus();
 }else if((e.key==='ArrowRight'||e.key==='ArrowLeft')&&i>=0&&!pz.classList.contains('open')){
  e.preventDefault();
  var n2=i+(e.key==='ArrowRight'?1:-1);
  if(n2>=0&&n2<cards.length)cards[n2].focus();
 }
});
function gridCols(){
 try{var cs=getComputedStyle(grid);var tr=cs.gridTemplateColumns.split(' ').filter(Boolean).length;
  return tr||1}catch(e){return 1}
}
vid.addEventListener('timeupdate',function(){
 if(!pz.classList.contains('open'))return;
 var t=vid.currentTime||0,d=vid.duration||0;
 pstat.textContent='PUTAR: '+t.toFixed(1)+'s / '+d.toFixed(1)+'s ('+Math.round(t/(d||1)*100||0)+'%)';
});
</script></body></html>
"""


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "VideoVault/1.1"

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
            covers = {}
            cdir = os.path.join(ROOT, "covers")
            if os.path.isdir(cdir):
                for c in os.listdir(cdir):
                    stem, dot, ext = c.rpartition(".")
                    if dot and ext.lower() in ("jpg", "jpeg", "png", "webp"):
                        covers[stem.lower()] = "/cover/" + urllib.parse.quote(c)

            def find_cover(name):
                """Exact stem dulu, lalu stem tanpa suffix resolusi (_720p/-1080p/dll)."""
                stem = name.rsplit(".", 1)[0].lower()
                if stem in covers:
                    return covers[stem]
                base = re.sub(r"[_-](?:sd|hd|480p?|720p?|1080p?|2160p?|4k)$", "", stem)
                return covers.get(base)

            files = []
            for n in sorted(os.listdir(ROOT)):
                fp = os.path.join(ROOT, n)
                if os.path.isfile(fp) and n.lower().endswith((".mp4", ".webm", ".mkv", ".m4v")):
                    files.append({"name": n, "size": os.path.getsize(fp),
                                  "url": "/video/" + urllib.parse.quote(n),
                                  "cover": find_cover(n)})
            return self._json('{"files":' + __import__("json").dumps(files) + '}', head=head)

        if p.startswith("/cover/"):
            cname = os.path.basename(p[len("/cover/"):])
            cfp = os.path.join(ROOT, "covers", cname) if cname else ""
            if not cname or not os.path.isfile(cfp):
                return self._json('{"error":"cover not found"}', 404, head)
            b = open(cfp, "rb").read()
            ext = cname.rsplit(".", 1)[-1].lower()
            ct = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                  "webp": "image/webp"}.get(ext, "application/octet-stream")
            self.send_response(200)
            self.send_header("Content-Type", ct)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            if not head:
                self.wfile.write(b)
            return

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
